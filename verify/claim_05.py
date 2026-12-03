"""Claim 5 (lemma): permutations with no decreasing triple and no consecutive
low-high-middle have exactly one fixed point on average.
                                                   .venv/bin/python verify/claim_05.py [N]

A permutation s of 1..n (one-line notation) is in the class when
  (i)  there are no positions i < j < k with s(i) > s(j) > s(k), and
  (ii) there is no position i with s(i) < s(i+2) < s(i+1).
The script lists the class for n = 1..N by depth-first search over prefixes and counts
fixed points (positions i with s(i) = i).  For comparison it does the same with (ii)
replaced by each of the other consecutive orders of three entries.
Writes evidence/claim_05.json.
"""
import json
import sys
from pathlib import Path

# the six possible relative orders of three consecutive entries x, y, z
ORDERS = {"123": lambda x, y, z: x < y < z, "132": lambda x, y, z: x < z < y, "213": lambda x, y, z: y < x < z,
          "231": lambda x, y, z: z < x < y, "312": lambda x, y, z: y < z < x}


def enumerate_class(n: int, forbidden):
    """Yield (number of members, total fixed points, histogram of fixed points, fixed points by position)."""
    used = [False] * (n + 1)
    s = []
    count = 0
    hist = [0] * (n + 1)
    bypos = [0] * n

    def rec(mx: int, low: int, fixed: int):
        # mx = largest entry so far; low = largest entry that has a larger entry before it
        nonlocal count
        pos = len(s)
        if pos == n:
            count += 1
            hist[fixed] += 1
            for i, v in enumerate(s):
                if v == i + 1:
                    bypos[i] += 1
            return
        for v in range(1, n + 1):
            if used[v] or v < low:                    # v < low would complete a decreasing triple
                continue
            if pos >= 2 and forbidden(s[-2], s[-1], v):
                continue
            used[v] = True
            s.append(v)
            rec(max(mx, v), max(low, v) if v < mx else low, fixed + (v == pos + 1))
            s.pop()
            used[v] = False

    rec(0, 0, 0)
    return count, sum(k * h for k, h in enumerate(hist)), hist, bypos


def main(N: int = 14) -> None:
    main_class = {"count": [], "fixed": [], "hist": [], "by_position": []}
    for n in range(1, N + 1):
        c, f, h, b = enumerate_class(n, ORDERS["132"])
        main_class["count"].append(c)
        main_class["fixed"].append(f)
        main_class["hist"].append(h)
        main_class["by_position"].append(b)
    NS = min(N, 12)
    siblings = {}
    for name, test in ORDERS.items():
        cs, fs = [], []
        for n in range(1, NS + 1):
            c, f, _, _ = enumerate_class(n, test)
            cs.append(c)
            fs.append(f)
        siblings[name] = {"count": cs, "fixed": fs}
    only321 = {"count": [], "fixed": []}
    for n in range(1, NS + 1):
        c, f, _, _ = enumerate_class(n, lambda x, y, z: False)
        only321["count"].append(c)
        only321["fixed"].append(f)
    mism = sum(1 for c, f in zip(main_class["count"], main_class["fixed"]) if c != f)
    data = {"N": N, "N_siblings": NS, "class": main_class, "siblings": siblings, "no_decreasing_triple_only": only321, "mismatches": mism}
    out = Path(__file__).resolve().parent.parent / "evidence" / "claim_05.json"
    out.write_text(json.dumps({"claim": 5, "data": data}, sort_keys=True) + "\n")
    print(f"claim 5: n = 1..{N}: class sizes {main_class['count']}")
    print(f"         total fixed points {main_class['fixed']}; {mism} mismatches")
    for k, v in siblings.items():
        print(f"         with consecutive {k} instead: fixed/count at n = {NS}: {v['fixed'][-1]}/{v['count'][-1]}")
    if mism:
        raise SystemExit("MISMATCH")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 14)
