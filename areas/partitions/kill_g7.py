"""Holdout (kill) test for gap-matrix product hits: recompute to N and compare with the product. Usage: kill_g7.py N"""
import sys, json
from g7 import count_gap
from hunter.detect import series
N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
hits = json.load(open("out/g7_interacting.json"))
res = []
for h in hits:
    if h["m"] == 4 and len(sys.argv) < 3:
        continue
    A = count_gap(h["D"], h["m"], N, h["s"], B=192)
    P = h["modulus"]
    pred = series.product_from_exponents([h["exponents"][i % P] for i in range(N)], N)
    bad = next((n for n in range(N + 1) if A[n] != pred[n]), None)
    res.append({**h, "tested_to": N, "fails_at": bad})
    if bad is not None:
        print("KILLED", h["name"], "at", bad)
print(len(res), "hits re-tested to n =", N, "; failures:", sum(1 for r in res if r["fails_at"] is not None))
json.dump(res, open(f"out/g7_kill_{'all' if len(sys.argv) > 2 else 'm123'}.json", "w"))
