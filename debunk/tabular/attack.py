"""Run the adversarial families through areas/tabular and count false survivors.

  .venv/bin/python -m debunk.tabular.attack --tmp <dir> [--fam a,b] [--seeds 30] [--scramble 2] [--out results.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
if os.environ.get("TAB_ROOT"):            # run another copy of areas/tabular (the original, for "before" numbers)
    sys.path.insert(0, os.environ["TAB_ROOT"])

from debunk.tabular.families import FAMILIES          # noqa: E402


def one(args):
    fam, seed, tmp, scramble = args
    from areas.tabular.ingest import load_tables
    from areas.tabular.params import Params
    from areas.tabular.runner import run_tables
    gen, allowed = FAMILIES[fam]
    d = Path(tmp) / fam / str(seed)
    d.mkdir(parents=True, exist_ok=True)
    for name, df in gen(seed).items():
        df.to_csv(d / name, index=False)
    t0 = time.time()
    try:
        P = Params(scramble_k=scramble)
        tabs = load_tables(d, P)
        if not tabs:
            return dict(fam=fam, seed=seed, error="no tables", secs=0)
        rr = run_tables(tabs, P)
    except Exception as e:  # a crash on a user's file is a failure
        return dict(fam=fam, seed=seed, error=f"{type(e).__name__}: {e}", tb=traceback.format_exc()[-1500:],
                    secs=time.time() - t0)
    import areas.tabular as _at
    assert os.environ.get("TAB_ROOT", str(ROOT)) in _at.__file__, _at.__file__
    surv = [c for c in rr.main.records if c.status == "survivor"]
    pats = [c for c in surv if c.kind == "pattern"]
    false = [c for c in pats if not allowed(c)]
    probs = [c for c in surv if c.kind == "data_problem"]
    return dict(fam=fam, seed=seed, secs=round(time.time() - t0, 1), tried=rr.main.counts["tried"],
                tables=[t.name for t in tabs], notes=[n for t in tabs for n in t.notes],
                n_pattern=len(pats), n_false=len(false),
                false=[(c.family, c.columns, c.statement[:220], c.surplus_bits) for c in false],
                real=[(c.family, c.columns, c.statement[:160]) for c in pats if allowed(c)],
                problems=[(c.family, c.columns, c.statement[:160], c.n_violations) for c in probs],
                explained=[(c.family, c.columns, c.obviousness_detail[:120]) for c in rr.main.records if c.status == "explained"][:30],
                scramble=sum(len(x) for x in rr.scramble_survivors), valid=rr.valid)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tmp", required=True)
    ap.add_argument("--fam", default=",".join(FAMILIES))
    ap.add_argument("--seeds", type=int, default=30)
    ap.add_argument("--seed0", type=int, default=0)
    ap.add_argument("--scramble", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    jobs = [(f, s, a.tmp, a.scramble) for f in a.fam.split(",") for s in range(a.seed0, a.seed0 + a.seeds)]
    res = []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for r in ex.map(one, jobs):
            res.append(r)
    Path(a.out).write_text(json.dumps(res, indent=1, default=str))
    by = {}
    for r in res:
        b = by.setdefault(r["fam"], dict(runs=0, runs_false=0, false=0, crash=0, invalid=0, secs=0.0))
        b["runs"] += 1
        b["secs"] += r.get("secs", 0)
        if "error" in r:
            b["crash"] += 1
            continue
        b["runs_false"] += r["n_false"] > 0
        b["false"] += r["n_false"]
        b["invalid"] += not r["valid"]
    for f, b in by.items():
        print(f"{f:10s} runs {b['runs']:3d}  runs with a false survivor {b['runs_false']:3d}  false survivors {b['false']:4d}  "
              f"crashes {b['crash']}  invalid-control {b['invalid']}  mean {b['secs'] / b['runs']:.1f}s")


if __name__ == "__main__":
    main()
