"""Calibration of areas/tabular on synthetic tables.

Planted patterns must be found and labelled "Held out of sample"; null tables must give zero
survivors over many seeds; a pattern that exists only in the first 60% must be Refuted; and a run
on a "private" folder must write nothing outside its --out directory.
"""
from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from areas.tabular.ingest import build_table, load_tables          # noqa: E402
from areas.tabular.params import Params                           # noqa: E402
from areas.tabular.runner import run_tables                       # noqa: E402
from areas.tabular import labels as L                             # noqa: E402

NULL_SEEDS = 20


# ------------------------------------------------------------------ synthetic tables

def dates(n, start="2021-01-04"):
    return pd.date_range(start, periods=n, freq="D")


def weekday_sales(seed, n=700):
    r = np.random.default_rng(seed)
    d = dates(n)
    sales = 100 + 10 * r.standard_normal(n) + 35 * (d.day_of_week == 5)
    return pd.DataFrame({"date": d, "sales": sales, "visits": 50 + 8 * r.standard_normal(n),
                         "returns_count": r.poisson(3, n).astype(float)})


def lead_lag_prices(seed, n=900):
    r = np.random.default_rng(seed)
    d = dates(n)
    rx = 0.02 * r.standard_normal(n)
    ry = 0.02 * r.standard_normal(n)
    ry[1:] += 0.5 * rx[:-1]
    cols = {"date": d, "px_a": 100 * np.exp(np.cumsum(rx)), "px_b": 80 * np.exp(np.cumsum(ry))}
    for j in range(3):
        cols[f"px_other{j}"] = 50 * np.exp(np.cumsum(0.02 * r.standard_normal(n)))
    return pd.DataFrame(cols)


def segment_table(seed, n=1500):
    r = np.random.default_rng(seed)
    region = r.choice(["North", "South", "East", "West"], n)
    channel = r.choice(["web", "store", "phone"], n)
    amount = np.exp(4 + 0.5 * r.standard_normal(n)) * np.where(region == "West", 1.5, 1.0)
    return pd.DataFrame({"date": dates(n, "2021-01-01").sort_values(), "region": region, "channel": channel,
                         "amount": amount.round(2), "discount": (r.random(n) * 10).round(2)})


def broken_total(seed, n=600, nbad=14):
    r = np.random.default_rng(seed)
    sub = (r.random(n) * 900 + 20).round(2)
    tax = (sub * 0.2).round(2)
    total = (sub + tax).round(2)
    bad = r.choice(n, nbad, replace=False)
    total[bad] += (r.random(nbad) * 40 + 5).round(2)
    return pd.DataFrame({"date": dates(n), "subtotal": sub, "tax": tax, "total": total,
                         "customer_score": r.standard_normal(n)}), np.sort(bad)


def broken_balance(seed, n=700, nbad=9):
    r = np.random.default_rng(seed)
    amt = ((r.random(n) - 0.45) * 500).round(2)
    bal = (1000 + np.cumsum(amt)).round(2)
    bad = r.choice(np.arange(5, n), nbad, replace=False)
    amt_rec = amt.copy()
    amt_rec[bad] += 75.0            # the recorded amount no longer rolls the balance forward
    return pd.DataFrame({"date": dates(n), "amount": amt_rec, "balance": bal,
                         "memo_len": r.integers(3, 40, n).astype(float)}), np.sort(bad)


def duplicate_invoices(seed, n=800, ndup=10):
    r = np.random.default_rng(seed)
    ids = np.array([f"INV-{i:05d}" for i in range(1, n + 1)], dtype=object)
    src = r.choice(np.arange(0, n - 1), ndup, replace=False)
    dst = np.minimum(src + r.integers(1, 400, ndup), n - 1)
    for s, t in zip(src, dst):
        if s != t:
            ids[t] = ids[s]
    return pd.DataFrame({"invoice_id": ids, "date": dates(n), "amount": (r.random(n) * 500).round(2),
                         "units": r.integers(1, 20, n).astype(float)})


def noise_table(seed, n=2000, num=30, cat=5):
    r = np.random.default_rng(seed)
    d = {"date": dates(n, "2019-01-01")}
    for j in range(num):
        d[f"x{j}"] = r.standard_normal(n) if j % 3 else np.exp(r.standard_normal(n))
    for j in range(cat):
        d[f"c{j}"] = r.choice(list("ABCDE"), n)
    return pd.DataFrame(d)


def random_walks(seed, n=1500, k=10):
    r = np.random.default_rng(seed)
    d = {"date": dates(n, "2018-01-01")}
    for j in range(k):
        d[f"px{j}"] = 100 * np.exp(np.cumsum(0.01 * r.standard_normal(n) + 0.0003))
    return pd.DataFrame(d)


def early_only(seed, n=1500):
    """Strong group effect in the first 60% of rows, absent afterwards."""
    r = np.random.default_rng(seed)
    grp = r.choice(["A", "B", "C"], n)
    y = r.standard_normal(n)
    first = np.arange(n) < int(0.6 * n)
    y = y + 1.2 * ((grp == "B") & first)
    return pd.DataFrame({"date": dates(n), "grp": grp, "y": y, "z": r.standard_normal(n)})


# ------------------------------------------------------------------ helpers

def hunt(df, name="t", **kw):
    P = Params(scramble_k=kw.pop("scramble_k", 0), **kw)
    tab = build_table(name, df, P)
    return run_tables([tab], P), tab


def survivors(rr, family=None):
    return [c for c in rr.main.records if c.status == "survivor" and (family is None or c.family == family)]


# ------------------------------------------------------------------ planted patterns

def test_weekday_effect_found():
    rr, _ = hunt(weekday_sales(1))
    s = [c for c in survivors(rr, "calendar") if "sales" in c.columns]
    assert s, [c.statement for c in rr.main.records]
    assert any("Saturday" in c.statement or "Sat" in c.statement for c in s)
    assert all(c.truth == L.HELD and c.obviousness == L.NOT_EXPLAINED for c in s)
    assert "rows" in s[0].truth_detail and "period" in s[0].truth_detail


def test_lead_lag_found_and_not_a_claim_of_profit():
    rr, _ = hunt(lead_lag_prices(2))
    s = [c for c in survivors(rr, "lead-lag") if c.columns == ["px_a", "px_b"]]
    assert s, [c.statement for c in rr.main.records if c.family == "lead-lag"]
    assert s[0].truth == L.HELD
    assert "not a claim of profit" in s[0].statement
    assert "net of a cost" in s[0].statement


def test_lead_lag_dropped_when_cost_exceeds_effect():
    rr, _ = hunt(lead_lag_prices(2), cost=0.05)
    dropped = [c for c in rr.main.records if c.status == "dropped" and c.columns == ["px_a", "px_b"]]
    assert dropped and "cost" in dropped[0].drop_reason
    assert not [c for c in survivors(rr, "lead-lag") if c.columns == ["px_a", "px_b"]]


def test_segment_difference_found():
    rr, _ = hunt(segment_table(3))
    s = [c for c in survivors(rr, "segment") if "West" in c.statement and "amount" in c.statement]
    assert s, [c.statement for c in rr.main.records]
    assert s[0].truth == L.HELD


def test_broken_total_found_with_row_references(tmp_path):
    df, bad = broken_total(4)
    P = Params(scramble_k=0)
    tab = build_table("inv", df, P)
    assert any(r["target"] == "total" for r in tab.rel_candidates)
    rr = run_tables([tab], P)
    s = [c for c in survivors(rr, "total = sum of parts") if c.columns[0] == "total"]
    assert s and s[0].truth == L.HELD and s[0].kind == "data_problem"
    ev = rr.main.evidence[s[0].id]
    assert sorted(ev["violations"]["rows"]) == [int(b) + 1 for b in bad]


def test_broken_running_balance_found():
    df, bad = broken_balance(5)
    rr, _ = hunt(df)
    s = [c for c in survivors(rr, "running balance") if c.columns == ["balance", "amount"]]
    assert s and s[0].truth == L.HELD
    rows = set(rr.main.evidence[s[0].id]["violations"]["rows"])
    assert {int(b) + 1 for b in bad} <= rows


def test_duplicate_invoice_ids_found():
    rr, _ = hunt(duplicate_invoices(6))
    s = survivors(rr, "duplicate identifiers")
    assert s and s[0].truth == L.HELD and s[0].columns == ["invoice_id"]
    assert s[0].n_violations >= 10


def test_derived_column_is_explained_not_reported():
    r = np.random.default_rng(7)
    n = 700
    a = 100 + 10 * r.standard_normal(n) + 30 * (dates(n).day_of_week == 5)
    b = 50 + 5 * r.standard_normal(n)
    df = pd.DataFrame({"date": dates(n), "a": a.round(2), "b": b.round(2)})
    df["total"] = (df.a + df.b).round(2)
    rr, tab = hunt(df)
    assert any(x["target"] == "total" for x in tab.relations)
    surv = {c.columns[0] for c in survivors(rr, "calendar")}
    assert "a" in surv and "total" not in surv
    ex = [c for c in rr.main.records if c.status == "explained" and c.columns[0] == "total"]
    assert ex and ex[0].obviousness == L.EXPLAINED and "derived" in ex[0].obviousness_detail


def test_trend_is_explained_not_reported():
    r = np.random.default_rng(8)
    n = 900
    y = np.linspace(0, 10, n) + r.standard_normal(n)
    df = pd.DataFrame({"date": dates(n), "revenue": y, "noise": r.standard_normal(n)})
    rr, _ = hunt(df)
    assert not [c for c in survivors(rr) if c.kind == "pattern" and "revenue" in c.columns]
    assert any(c.status == "explained" and "trend" in c.obviousness_detail for c in rr.main.records)


# ------------------------------------------------------------------ nulls

def _null_run(args):
    kind, seed = args
    fn = {"noise": noise_table, "walks": random_walks}[kind]
    rr, _ = hunt(fn(seed))
    return kind, seed, [(c.family, c.statement) for c in survivors(rr)]


def test_null_tables_have_zero_survivors():
    jobs = [(k, s) for k in ("noise", "walks") for s in range(NULL_SEEDS)]
    with ProcessPoolExecutor(max_workers=min(4, os.cpu_count() or 1)) as ex:
        res = list(ex.map(_null_run, jobs))
    found = [r for r in res if r[2]]
    assert not found, found


def test_early_only_pattern_is_refuted():
    refuted_total = 0
    for seed in range(5):
        rr, _ = hunt(early_only(seed))
        assert not survivors(rr), [c.statement for c in survivors(rr)]
        ref = [c for c in rr.main.records if c.status == "refuted" and "grp" in c.columns and c.family == "segment"]
        refuted_total += len(ref)
        assert all(c.truth == L.REFUTED for c in ref)
    assert refuted_total >= 5


def test_shuffled_control_valid_on_planted_and_flags_when_forced(tmp_path):
    P = Params(scramble_k=3)
    tab = build_table("w", weekday_sales(1), P)
    rr = run_tables([tab], P)
    assert rr.valid and survivors(rr)
    assert sum(len(x) for x in rr.scramble_survivors) == 0
    # a deliberately broken method (no threshold, no effect floor, loose screen) must be caught
    bad = Params(scramble_k=3, threshold_bits=-1e9, min_effect=0.0, disc_p=0.5, min_group=5)
    rr2 = run_tables([build_table("w", weekday_sales(1), bad)], bad)
    assert not rr2.valid and sum(len(x) for x in rr2.scramble_survivors) > 0
    from areas.tabular.ledger import write_all
    from areas.tabular.report import write_report
    write_all(tmp_path / "o", rr2)
    assert "RUN INVALID" in write_report(tmp_path / "o", rr2).read_text()


# ------------------------------------------------------------------ privacy

def snapshot(paths):
    out = {}
    for p in paths:
        for f in sorted(Path(p).rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                st = f.stat()
                out[str(f)] = (st.st_size, st.st_mtime_ns)
    return out


def test_run_writes_only_inside_out_dir(tmp_path):
    private = tmp_path / "private"
    private.mkdir()
    src = private / "bank.csv"
    weekday_sales(1, 300).to_csv(src, index=False)
    out = private / "run1"
    tracked = [ROOT / d for d in ("ledger", "evidence", "paper", "data")]
    before_repo, before_tmp = snapshot(tracked), snapshot([tmp_path])
    import subprocess
    cp = subprocess.run([sys.executable, "-m", "areas.tabular", "run", str(src), "--out", str(out), "--scramble", "1"],
                        cwd=ROOT, capture_output=True, text=True)
    assert cp.returncode == 0, cp.stdout + cp.stderr
    assert (out / "report.html").exists() and (out / "ledger.jsonl").exists() and (out / "counts.json").exists()
    assert snapshot(tracked) == before_repo
    after_tmp = snapshot([tmp_path])
    new_files = set(after_tmp) - set(before_tmp)
    assert new_files and all(str(out) in f for f in new_files), new_files
    assert {k: v for k, v in before_tmp.items()} == {k: after_tmp[k] for k in before_tmp}


def test_refuses_output_into_tracked_dirs():
    import subprocess
    for bad in ("ledger/x", "evidence/x", "paper/x"):
        cp = subprocess.run([sys.executable, "-m", "areas.tabular", "run", "nonexistent.csv", "--out", str(ROOT / bad)],
                            cwd=ROOT, capture_output=True, text=True)
        assert cp.returncode != 0 and "refusing" in (cp.stdout + cp.stderr)
        assert not (ROOT / bad).exists()


# ------------------------------------------------------------------ report and labels

def test_report_is_self_contained_and_responsive(tmp_path):
    P = Params(scramble_k=1)
    df, _ = broken_total(4)
    df["day"] = dates(len(df))
    tabs = [build_table("inv", df, P), build_table("w", weekday_sales(1), P)]
    rr = run_tables(tabs, P)
    from areas.tabular.ledger import write_all
    from areas.tabular.report import write_report
    write_all(tmp_path / "o", rr)
    p = write_report(tmp_path / "o", rr)
    h = p.read_text()
    assert "<svg" in h and "prefers-color-scheme: dark" in h and "overflow-x:auto" in h
    assert "http://" not in h.replace("http://www.w3.org", "") and "https://" not in h
    assert "<script" not in h and "How this could still be wrong" in h
    assert h.index("Data problems") < h.index("Surviving patterns")


def test_labels_reject_bad_values():
    c = dict(id="T-0001", table="t", family="f", kind="pattern", statement="s", formal="f", columns=[],
             discovery_range="d", holdout_range="h", truth="Proven", truth_detail="x",
             obviousness="Known", obviousness_detail="", status="survivor")
    errs = L.TabCandidate(**c).validate()
    assert any("truth" in e for e in errs) and any("obviousness" in e for e in errs)


def test_surplus_bits_matches_hunter_arithmetic():
    from hunter.detect.match import surplus_bits as hunter_bits
    from areas.tabular.stats import surplus_bits, bits_from_p
    p, N = 2.0 ** -40, 1000
    ev = bits_from_p(p)
    # hunter: info_bits(terms) - 8*params - log2(N); feed it one "term" worth exactly ev bits
    term = int(round(2 ** ev)) - 2
    assert abs(surplus_bits(p, N, fitted_params=2) - hunter_bits([term], 2, N)) < 1e-6
