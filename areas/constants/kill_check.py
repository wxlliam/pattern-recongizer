"""Kill check for the 'large partial quotients of 2e/3' recurrence flag (zoo constant mob_e(2,0,0,3)).
Usage: python areas/constants/kill_check.py"""
import sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
def row(f):
    for l in open(HERE / "data" / f):
        r = json.loads(l)
        if r.get("name") == "mob_e(2,0,0,3)":
            return r
for f in ("zoo_2000.jsonl", "zoo_6000.jsonl"):
    cf = row(f)["exp"]["cf"]
    print(f, "certified partial quotients:", len(cf))
    for thr in (10, 13, 50, 100):
        big = [(i, a) for i, a in enumerate(cf) if a > thr]
        bad = [(big[j + 1][0], big[j + 1][1], big[j - 1][1]) for j in range(1, len(big) - 1) if big[j + 1][1] != big[j - 1][1] + 18]
        print(f"   terms > {thr}: {len(big)}; a(n+1) = a(n-1) + 18 fails at", (bad[0] if bad else None), "(index, value, value two back);", len(bad), "failures")
    srt = sorted(cf); print("   median", srt[len(srt) // 2], "max", srt[-1])
