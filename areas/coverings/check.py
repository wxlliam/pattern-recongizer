"""Exact verifier for covering designs.  Shares no code with search.c / run.py.

usage: python check.py v k t designfile     -> prints "v,k,t,blocks,verdict"; exit 0 iff VALID.
Design file: one block per line, k space-separated distinct points in 1..v.
"""
import sys
from itertools import combinations


def verify(v, k, t, lines):
    blocks = []
    for ln, line in enumerate(lines, 1):
        if not line.strip():
            continue
        pts = [int(x) for x in line.split()]
        if len(pts) != k:
            return len(blocks), f"INVALID: line {ln} has {len(pts)} points, need {k}"
        if len(set(pts)) != k:
            return len(blocks), f"INVALID: line {ln} repeats a point"
        if min(pts) < 1 or max(pts) > v:
            return len(blocks), f"INVALID: line {ln} has a point outside 1..{v}"
        blocks.append(pts)
    covered = set()
    for b in blocks:
        covered.update(combinations(sorted(b), t))
    total = 1
    for i in range(t):
        total = total * (v - i) // (i + 1)
    if len(covered) != total:
        return len(blocks), f"INVALID: {total - len(covered)} of {total} {t}-subsets uncovered"
    return len(blocks), "VALID"


if __name__ == "__main__":
    v, k, t = map(int, sys.argv[1:4])
    n, verdict = verify(v, k, t, open(sys.argv[4]).read().splitlines())
    print(f"{v},{k},{t},{n},{verdict}")
    sys.exit(0 if verdict == "VALID" else 1)
