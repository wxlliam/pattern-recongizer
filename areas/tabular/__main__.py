"""CLI:  python -m areas.tabular run <file-or-dir> [--out data/private/run1]"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from .ingest import load_tables
from .ledger import ROOT, check_out_dir, write_all
from .params import Params
from .report import write_report
from .runner import run_tables


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="areas.tabular")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="hunt for patterns in a CSV / XLSX / JSON file or a directory of them")
    r.add_argument("path")
    r.add_argument("--out", default=str(ROOT / "data" / "private" / "run1"))
    d = Params()
    r.add_argument("--threshold-bits", type=float, default=d.threshold_bits)
    r.add_argument("--min-effect", type=float, default=d.min_effect)
    r.add_argument("--scramble", type=int, default=d.scramble_k, help="scrambled copies for the shuffled-data control")
    r.add_argument("--cost", type=float, default=d.cost, help="per-step cost charged against lead-lag effects on prices")
    r.add_argument("--seed", type=int, default=d.seed)
    r.add_argument("--holdout", type=float, default=d.holdout_frac)
    a = ap.parse_args(argv)
    P = Params(threshold_bits=a.threshold_bits, min_effect=a.min_effect, scramble_k=a.scramble, cost=a.cost,
               seed=a.seed, holdout_frac=a.holdout)
    out = check_out_dir(Path(a.out))
    t0 = time.time()
    skipped = []
    tables = load_tables(a.path, P, skipped)
    for f, why in skipped:
        print(f"skipped {f}: {why}")
    if not tables:
        print("no usable tables found (need CSV, XLSX or JSON with at least 30 rows)")
        return 2
    rr = run_tables(tables, P)
    counts = write_all(out, rr)
    import json
    (out / "skipped.json").write_text(json.dumps([{"file": f, "reason": w} for f, w in skipped], indent=1))
    write_report(out, rr)
    c = counts
    print(f"tables: {len(tables)}   hypotheses tried: {c['tried']}   held on discovery: {c['held_on_discovery']}")
    print(f"refuted on holdout: {c['refuted_on_holdout']}   in-sample only: {c['in_sample_only']}   "
          f"explained: {c['explained']}   dropped after cost: {c['dropped_after_cost']}   SURVIVED: {c['survived']}")
    print(f"shuffled-data control: {c['scramble_survivors']} survivors in {c['scramble_copies']} scrambled copies"
          + ("" if c["valid"] else "   RUN INVALID: the method found patterns in scrambled data"))
    probs = [x for x in rr.main.records if x.kind == "data_problem" and x.status == "survivor" and x.n_violations]
    print(f"data problems (held out of sample): {len(probs)}")
    print(f"report: {out / 'report.html'}   ({time.time() - t0:.1f}s)")
    return 0 if c["valid"] else 3


if __name__ == "__main__":
    sys.exit(main())
