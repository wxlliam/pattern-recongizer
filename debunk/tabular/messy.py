"""Messy real-world export shapes: does ingestion crash or silently misread?

  .venv/bin/python -m debunk.tabular.messy <tmpdir>
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def make(d: Path):
    r = np.random.default_rng(0)
    n = 300
    dates = pd.date_range("2023-01-01", periods=n)
    amt = np.exp(r.normal(4, 1, n))
    base = pd.DataFrame({"Date": dates.strftime("%d/%m/%Y"), "Description": r.choice(["A", "B", "C"], n), "Amount": amt.round(2)})
    cases = {}
    # European: ; separator, decimal comma, thousands dot
    e = base.copy()
    e["Amount"] = [f"{x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") for x in amt * 20]
    cases["euro.csv"] = e.to_csv(sep=";", index=False)
    # bank preamble lines above the header
    cases["preamble.csv"] = "Account statement for ****1234\nGenerated 2024-01-05\n\n" + base.to_csv(index=False)
    # BOM + trailing totals line
    cases["bom.csv"] = "﻿" + base.to_csv(index=False) + ",,TOTAL,99999\n"
    # a readme in the folder
    cases["README.txt"] = "These are my exports.\nPlease, do not share them; thanks.\nLine three, with, commas\n"
    # DR/CR suffixes and currency signs
    c = base.copy()
    c["Amount"] = [f"£{x:.2f} {'DR' if i % 3 else 'CR'}" for i, x in enumerate(amt)]
    cases["drcr.csv"] = c.to_csv(index=False)
    # JSON records and nested
    cases["recs.json"] = json.dumps({"transactions": base.to_dict("records"), "meta": {"x": 1}})
    # all-text, under 30 rows, empty
    cases["small.csv"] = base.head(10).to_csv(index=False)
    cases["empty.csv"] = ""
    cases["header_only.csv"] = "a,b,c\n"
    # two date columns, one mostly empty; excel serial dates
    x = base.copy()
    x["Settled"] = np.where(r.random(n) < 0.7, "", x["Date"])
    x["serial"] = (dates - pd.Timestamp("1899-12-30")).days
    cases["twodates.csv"] = x.to_csv(index=False)
    for k, v in cases.items():
        (d / k).write_text(v)
    pd.DataFrame({"date": dates, "amount": amt}).to_excel(d / "book.xlsx", index=False)


def main():
    tmp = Path(sys.argv[1])
    src = tmp / "messy_in"
    src.mkdir(parents=True, exist_ok=True)
    make(src)
    sys.path.insert(0, str(ROOT))
    from areas.tabular.ingest import load_tables
    from areas.tabular.params import Params
    for f in sorted(src.iterdir()):
        try:
            tabs = load_tables(f, Params())
            for t in tabs:
                amt = [c for c in t.prof if c.lower().startswith("amount")]
                desc = {c: t.prof[c].kind for c in t.prof}
                extra = ""
                if amt:
                    v = t.df[amt[0]]
                    extra = f" amount[{t.prof[amt[0]].kind}] first={v.iloc[0] if len(v) else None} median={v.median() if t.prof[amt[0]].kind == 'numeric' else '-'}"
                print(f"{f.name:18s} OK  rows={t.n} time={t.time_col} cols={desc}{extra} notes={t.notes}")
            if not tabs:
                print(f"{f.name:18s} no table")
        except Exception as e:
            print(f"{f.name:18s} CRASH {type(e).__name__}: {str(e)[:150]}")
    cp = subprocess.run([sys.executable, "-m", "areas.tabular", "run", str(src), "--out", str(tmp / "messy_out"), "--scramble", "1"],
                        cwd=ROOT, capture_output=True, text=True)
    print("whole-folder run rc", cp.returncode, (cp.stdout + cp.stderr)[-600:])


if __name__ == "__main__":
    main()
