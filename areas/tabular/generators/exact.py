"""Exact rules that should always hold.  Violations are data problems, reported with row references.

Each rule is computed once on the whole table as a per-row `ok` flag over the rows it applies to.
The discovery and holdout slices then just count matches in their own rows, so the rule is
"found" on discovery and must still hold (>= rule_rate) on the holdout.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import binom

from ..hypotheses import GenOut, Hyp, Result
from ..stats import lag1

MAX_REF_ROWS = 300
SKIP_CLEAN = {"duplicate identifiers", "duplicate rows", "dates out of order", "sign convention"}


class Rule(Hyp):
    kind = "rule"

    def __init__(self, family: str, columns: tuple, text: str, ok: np.ndarray, applicable: np.ndarray,
                 bits_per_row: float, invariant: bool = False, formal: str = "", wrong: list | None = None,
                 explain_cols: tuple = (), rate: float | None = None):
        self.family = family
        self.rate = rate          # share of rows needed for the rule to hold (None: params.rule_rate)
        self.columns = columns
        self.text = text
        self.ok = ok
        self.app = applicable
        self.bpr = max(bits_per_row, 0.1)
        self.invariant = invariant
        self._formal = formal
        self._wrong = wrong or []
        self.n_viol = int((applicable & ~ok).sum())
        self.clean = self.n_viol == 0
        self.explain_cols = explain_cols

    def key(self):
        return (self.family, self.columns, self.text)

    def targets(self):
        return []

    def formal(self):
        return self._formal

    def how_wrong(self):
        return self._wrong + ["Exact checks cannot say which side of a mismatch is wrong, only that the two disagree.",
                              "The tolerance (a cent for money-like columns) may hide or create small mismatches."]

    def _count(self, sd):
        a = self.app[sd.lo:sd.hi]
        o = self.ok[sd.lo:sd.hi]
        n = int(a.sum())
        k = int((a & o).sum())
        rate = k / n if n else 0.0
        return Result(rate, max(2.0 ** (-k * self.bpr), 1e-300), n, dict(n_ok=k, n_bad=n - k, rate=rate))

    def discover(self, sd, P):
        return self._count(sd)

    def replicate(self, sd_h, sd_d, rd, P):
        return self._count(sd_h)

    def held(self, rd, P):
        return rd is not None and rd.n >= P.min_rule_rows and rd.effect >= (self.rate or P.rule_rate)

    def replicates(self, rd, rh, P):
        if rh.n < P.min_rule_rows:
            return False, f"only {rh.n} rows in the holdout can test the rule", False
        need = self.rate or P.rule_rate
        if rh.effect < need:
            return False, f"rule matches {rh.effect:.1%} of holdout rows (needs {need:.0%})", True
        return True, "", True

    def statement(self, rd, rh=None, P=None):
        s = f"{self.text}: {rd.detail['rate']:.1%} of discovery rows follow the rule"
        if rh is not None:
            s += f", {rh.detail['rate']:.1%} of holdout rows"
        return s + f". {self.n_viol} row(s) break it."

    def violation_rows(self, table):
        idx = np.flatnonzero(self.app & ~self.ok)
        return idx, table.df["__row"].to_numpy()[idx]

    def evidence(self, sd_d, sd_h, rd, rh, P, table=None):
        t = sd_d.t
        idx, rows = self.violation_rows(t)
        cols = list(dict.fromkeys(self.explain_cols or self.columns))[:6]
        ex = []
        for i in idx[:12]:
            ex.append({"row": int(t.df["__row"].iloc[i]),
                       "values": {c: _fmt(t.df[c].iloc[i]) for c in cols if c in t.df.columns}})
        def panel(sd, res):
            return {"bars": [dict(label="follow rule", value=float(res.effect), lo=0, hi=0, n=res.n)] if res else [],
                    "period": sd.period()}
        return {"type": "bars", "unit": "share of rows following the rule", "fixed01": True,
                "discovery": panel(sd_d, rd), "holdout": panel(sd_h, rh),
                "violations": {"count": int(len(idx)), "rows": [int(r) for r in rows[:MAX_REF_ROWS]], "examples": ex}}


def _lag1(a):
    return lag1(a[np.isfinite(a)])


def _fmt(v):
    try:
        if hasattr(v, "date"):
            return str(v.date())
        if isinstance(v, (float, np.floating)):
            return f"{v:.6g}"
    except Exception:
        pass
    return str(v)


def _bits_for_total(T):
    v = T[np.isfinite(T)]
    sd = float(np.std(v)) if len(v) > 1 else 1.0
    tol = 0.0051
    return math.log2(max(sd / tol, 2.0))


def _sumrule(table, r) -> Rule:
    df = table.df
    T = df[r["target"]].to_numpy(float)
    if r["op"] == "sum":
        S = sum(df[c].to_numpy(float) for c in r["parts"])
        sym = " + ".join(r["parts"])
        fam = "total = sum of parts"
        text = f"{r['target']} equals {sym}"
    elif r["op"] == "product":
        S = df[r["parts"][0]].to_numpy(float) * df[r["parts"][1]].to_numpy(float)
        sym = " x ".join(r["parts"])
        fam = "total = product of parts"
        text = f"{r['target']} equals {sym}"
    else:
        with np.errstate(divide="ignore", invalid="ignore"):
            S = df[r["parts"][0]].to_numpy(float) / df[r["parts"][1]].to_numpy(float)
        sym = " / ".join(r["parts"])
        fam = "share = ratio of columns"
        text = f"{r['target']} equals {sym}"
    app = ((T != 0) | (S != 0)) & np.isfinite(T) & np.isfinite(S)
    ok = np.abs(S - T) <= r["tol"]
    return Rule(fam, (r["target"],) + tuple(r["parts"]), text, ok, app, _bits_for_total(T),
                formal=f"|{r['target']} - ({sym})| <= {r['tol']:.4g} on rows where either side is non-zero",
                wrong=["A column that matches a sum on most rows may be a different quantity that coincides (for example a tax-inclusive price)."],
                explain_cols=(r["target"],) + tuple(r["parts"]))


def _balance_rules(table, P):
    """Running balance: B[t] - B[t-1] == A[t].  Rows are in time order (file order if there is no time column)."""
    df = table.df
    cols = [c for c, p in table.prof.items() if p.kind == "numeric"][:40]
    out, tried = [], 0
    arr = {c: df[c].to_numpy(float) for c in cols}
    n = table.n
    for b in cols:
        B = arr[b]
        dB = np.diff(B)
        for a in cols:
            if a == b:
                continue
            tried += 1
            A = arr[a][1:]
            tol = 0.0051
            ok = np.abs(dB - A) <= tol
            nz = (np.abs(A) > 0) & np.isfinite(dB) & np.isfinite(A)
            if nz.sum() < 20 or ok[nz].mean() < 0.9:
                continue
            okf = np.concatenate([[True], ok])
            app = np.concatenate([[False], nz])
            out.append(Rule("running balance", (b, a), f"{b} rolls forward: each row's {b} equals the previous {b} plus {a}",
                            okf, app, _bits_for_total(B), formal=f"{b}[t] - {b}[t-1] = {a}[t] within {tol}",
                            wrong=["If the file is not in true posting order the roll-forward check misfires on same-day rows."],
                            explain_cols=(b, a)))
    return out, tried


def _unique_rules(table, P):
    out, tried = [], 0
    df = table.df
    for c, p in table.prof.items():
        if p.kind != "identifier":
            continue
        tried += 1
        s = df[c]
        dup = s.duplicated(keep=False) & s.notna()
        ok = (~dup).to_numpy()
        app = s.notna().to_numpy()
        out.append(Rule("duplicate identifiers", (c,), f"each {c} should appear once", ok, app, 1.0, invariant=True,
                        formal=f"{c} values are unique; rows sharing a value are violations",
                        wrong=["A repeated identifier can be legitimate (one invoice with several lines)."]))
    cols = table.user_cols()
    tried += 1
    dup = df[cols].astype(str).duplicated(keep=False).to_numpy()
    out.append(Rule("duplicate rows", tuple(cols[:3]), "no two rows should be identical in every column", ~dup,
                    np.ones(len(df), bool), 1.0, formal="rows identical across all columns are violations",
                    wrong=["Identical rows can be genuine repeat transactions (two coffees the same day)."],
                    explain_cols=tuple(cols[:6])))
    return out, tried


def _date_order(table, P):
    if table.time_col is None:
        return [], 0
    ooo = table.df["__ooo"].to_numpy()
    r = Rule("dates out of order", (table.time_col,), f"rows should be in date order by {table.time_col}", ~ooo,
             np.ones(len(ooo), bool), 1.0, invariant=True,
             formal=f"{table.time_col}[t] >= max of earlier rows in the file (after reversing a newest-first file)",
             wrong=["Out-of-order dates can come from sorting in the export, not from the source system."],
             explain_cols=(table.time_col,))
    return [r], 1


def _sign_rules(table, P):
    out, tried = [], 0
    df = table.df
    # sign conventions apply to flows (amounts, quantities); a wandering level such as an account
    # balance or a cumulative total legitimately crosses zero for long stretches
    cols = [c for c, p in table.prof.items() if p.kind == "numeric" and abs(_lag1(df[c].to_numpy(float))) < 0.9]
    colrule = {}
    for c in cols:
        x = df[c].to_numpy(float)
        fin = np.isfinite(x)
        if fin.sum() < P.min_rule_rows:
            continue
        for name, ok, word in (("non-negative", x >= 0, "never negative"), ("non-positive", x <= 0, "never positive")):
            tried += 1
            rate = ok[fin].mean()
            if rate >= P.sign_rate:
                colrule[(c, name)] = True
                if rate == 1.0:
                    continue
                out.append(Rule("sign convention", (c,), f"{c} should be {word}", ok, fin, 1.0, invariant=True, rate=P.sign_rate,
                                formal=f"{c} {'>=' if name == 'non-negative' else '<='} 0",
                                wrong=["Credits, refunds and corrections legitimately flip the sign."]))
    groups = [(c, lvl) for c in table.cat_cols() if not table.prof[c].small_int
              for lvl, cnt in df[c].value_counts().items() if cnt >= 2 * P.min_group]
    n_group_tests = max(2 * len(cols) * len(groups), 1)
    for c, lvl in groups:
        m = (df[c] == lvl).to_numpy()
        for v in cols:
            x = df[v].to_numpy(float)
            fin = np.isfinite(x) & m
            fin_all = np.isfinite(x)
            for name, ok, word in (("non-negative", x >= 0, "positive"), ("non-positive", x <= 0, "negative")):
                tried += 1
                if (v, name) in colrule or fin.sum() < 2 * P.min_group:
                    continue
                if ok[fin].mean() >= P.sign_rate:
                    # the group must be clearly cleaner than the column as a whole; if 3% of all amounts are
                    # refunds, a merchant with 1 refund in 300 rows is just a lucky draw, not a convention
                    q = 1.0 - float(ok[fin_all].mean())
                    nb = int((fin & ~ok).sum())
                    if binom.cdf(nb, int(fin.sum()), q) > P.disc_p / n_group_tests:
                        continue
                    out.append(Rule("sign convention", (c, v), f"when {c} is {lvl!r}, {v} should be {word}", ok, fin, 1.0,
                                    rate=P.sign_rate,
                                    formal=(f"{v} {'>=' if name == 'non-negative' else '<='} 0 where {c} = {lvl!r}; the group's "
                                            "other-sign count must be improbably low given the column's overall rate "
                                            "(binomial, p below disc_p / number of group tests)"),
                                    wrong=["A transaction type label may be applied loosely; the amount's sign may be the truth."],
                                    explain_cols=(c, v)))
    return out, tried


def generate(table, P) -> GenOut:
    hyps, tried = [], 0
    for r in table.rel_candidates:
        hyps.append(_sumrule(table, r))
    tried += table.rel_tried
    for fn in (_balance_rules, _unique_rules, _sign_rules):
        h, t = fn(table, P)
        hyps += h
        tried += t
    h, t = _date_order(table, P)
    hyps += h
    tried += t
    kept = [h for h in hyps if not (h.clean and h.family in SKIP_CLEAN)]
    # combinations that did not become hypotheses still count as tried
    return GenOut(kept, extra_tried=max(tried - len(kept), 0))
