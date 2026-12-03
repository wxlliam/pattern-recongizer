"""One full run: load, generate, kill, explain, label, and the shuffled-data control."""
from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass, field

import numpy as np

from . import labels as L
from .explain import explain, related_sets, size_column
from .generators import generate_all
from .ingest import Table
from .kill import judge, split
from .params import Params


@dataclass
class Search:
    records: list = field(default_factory=list)      # TabCandidate
    evidence: dict = field(default_factory=dict)     # id -> evidence dict
    counts: dict = field(default_factory=dict)
    tried: int = 0
    per_table: dict = field(default_factory=dict)


def _ranges(sd_d, sd_h):
    return f"{sd_d.row_span()}; {sd_d.period()}", f"{sd_h.row_span()}; {sd_h.period()}"


def search(tables: list[Table], P: Params, scrambled: bool = False, with_evidence: bool = True) -> Search:
    gens = []
    N = 0
    for t in tables:
        hyps, tried, notes = generate_all(t, P, skip_invariant=scrambled)
        gens.append((t, hyps))
        N += tried
    s = Search(tried=N)
    cnt = Counter(tried=N)
    k = 0
    for t, hyps in gens:
        sd_d, sd_h = split(t)
        size_col = size_column(t) if not scrambled else None
        outs = []
        for h in hyps:
            o = judge(h, sd_d, sd_h, N, P)
            if o is not None:
                outs.append(o)
        held = [o for o in outs if o.status == "held"]
        related = related_sets(t, hyps)
        for o in held:
            e = None if scrambled else explain(o, sd_d, sd_h, N, P, t, held, size_col, related)
            if e is not None:
                o.status, o.baseline, o.reason = "explained", e[0], e[1]
        dr, hr = _ranges(sd_d, sd_h)
        for o in outs:
            k += 1
            c = _candidate(f"T-{k:04d}", t, o, sd_d, sd_h, dr, hr, N, P)
            errs = c.validate()
            if errs:
                raise ValueError("; ".join(errs))
            s.records.append(c)
            cnt["held_on_discovery"] += 1
            cnt[{"survivor": "survived", "refuted": "refuted_on_holdout", "in_sample_only": "in_sample_only",
                 "explained": "explained", "dropped": "dropped_after_cost"}[c.status]] += 1
            wants = c.status == "survivor" or (o.h.kind == "rule" and not o.h.clean
                                               and c.status in ("refuted", "in_sample_only"))
            if with_evidence and wants:
                ev = o.h.evidence(sd_d, sd_h, o.rd, o.rh, P)
                ev.update(id=c.id, statement=c.statement)
                s.evidence[c.id] = ev
                c.evidence_file = f"evidence/{c.id}.json"
        s.per_table[t.name] = len(hyps)
    for key in ("held_on_discovery", "refuted_on_holdout", "in_sample_only", "explained", "dropped_after_cost", "survived"):
        cnt.setdefault(key, 0)
    s.counts = dict(cnt)
    return s


def _candidate(cid, t, o, sd_d, sd_h, dr, hr, N, P) -> L.TabCandidate:
    h, rd, rh = o.h, o.rd, o.rh
    problem = h.kind == "rule"
    stmt = h.statement(rd, rh, P)
    if o.status == "clean":
        status, truth, tdet = "explained", L.HELD, (f"{rd.n} rows checked in discovery; holds on every row of the table")
        c = L.TabCandidate(cid, t.name, h.family, "data_problem" if problem else "pattern", stmt, h.formal(), list(h.columns),
                           dr, hr, truth, tdet + f" (period {sd_d.period()})", L.EXPLAINED,
                           "a derived column (the rule has no violations)", status, o.reason, 0.0, N,
                           rd.effect, rd.effect, 1.0, how_wrong=h.how_wrong())
        c.truth_detail = f"{rd.n} rows checked, period {t_period(t)}; holds on every row"
        return c
    eff_d, eff_h = rd.effect, (rh.effect if rh else 0.0)
    pval = rh.p if rh else 1.0
    nviol = getattr(h, "n_viol", 0)
    if o.status == "refuted":
        truth, tdet = L.REFUTED, f"failed on the holdout ({sd_h.row_span()}, period {sd_h.period()}): {o.reason}"
        status = "refuted"
    elif o.status == "in_sample_only":
        truth, tdet = L.INSAMPLE, f"held on discovery ({sd_d.row_span()}, period {sd_d.period()}); not confirmed out of sample: {o.reason}"
        status = "in_sample_only"
    else:   # held, explained, or dropped after cost
        truth = L.HELD
        n = rh.n
        unit = "steps" if h.family == "lead-lag" else "rows"
        tdet = (f"{n} {unit} tested in the holdout, period {sd_h.period()} ({sd_h.row_span()}); "
                f"{o.bits:.1f} surplus bits after counting {N} hypotheses tried")
        status = {"held": "survivor", "explained": "explained", "dropped": "dropped"}[o.status]
    if status == "explained":
        obv, odet = L.EXPLAINED, f"{o.baseline}: {o.reason}"
    elif status in ("survivor", "dropped"):
        obv, odet = L.NOT_EXPLAINED, "derived column, linear trend, seasonality and group-size baselines were tried"
    else:
        obv, odet = L.NOT_EXPLAINED, "baselines were not run: the pattern did not hold out of sample"
    drop = "" if status == "survivor" else (o.reason or "")
    return L.TabCandidate(cid, t.name, h.family, "data_problem" if problem else "pattern", stmt, h.formal(), list(h.columns),
                          dr, hr, truth, tdet, obv, odet, status, drop, round(o.bits, 2), N, round(eff_d, 4), round(eff_h, 4),
                          float(pval), n_violations=nviol, how_wrong=h.how_wrong())


def t_period(t: Table) -> str:
    if t.time_col is not None and t.n:
        s = t.df[t.time_col]
        return f"{s.iloc[0].date()} to {s.iloc[-1].date()}"
    return f"rows 1 to {t.n}"


@dataclass
class RunResult:
    main: Search
    scramble_survivors: list
    params: Params
    tables: list
    valid: bool


def run_tables(tables: list[Table], P: Params) -> RunResult:
    main = search(tables, P)
    surv = []
    rng_root = np.random.SeedSequence(P.seed + 7919)
    for i, ss in enumerate(rng_root.spawn(P.scramble_k)):
        rng = np.random.default_rng(ss)
        copies = [t.scramble(rng, P) for t in tables]
        sr = search(copies, P, scrambled=True, with_evidence=False)
        surv.append([(c.family, c.statement[:120]) for c in sr.records if c.status == "survivor"])
    valid = all(len(x) == 0 for x in surv)
    return RunResult(main, surv, P, tables, valid)
