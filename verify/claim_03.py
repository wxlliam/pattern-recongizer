"""Claim 3: "flip the cell that sees B to its right" on a ring: the census of the state
diagram depends only on the length of B and on how B overlaps itself.
                                                   .venv/bin/python verify/claim_03.py [RMAX NMAX]

Ring of n cells, cells 0..n-1, each 0 or 1.  For a binary word B = b_1..b_r (n > r) one step
flips cell i exactly when cells i+1, ..., i+r (indices mod n) read b_1, ..., b_r.
A state is stored as an integer whose bit i is cell i.
Overlap set of B: all k in 1..r-1 such that the last r-k letters of B equal its first r-k letters.
For every word of length r <= RMAX and every ring r < n <= NMAX the script computes
  leaves (states with no predecessor), recurrent states (states on cycles),
  the list of cycle lengths, and the longest run-in (largest number of steps before a cycle is reached)
and checks that words with the same length and overlap set give identical results.
Writes evidence/claim_03.json.
"""
import json
import sys
from pathlib import Path

import numpy as np


def step_table(B: str, n: int) -> np.ndarray:
    x = np.arange(1 << n, dtype=np.uint32)
    # for every cell i, the indicator that cells i+1..i+r read B
    flips = np.zeros(1 << n, dtype=np.uint32)
    for i in range(n):
        ok = np.ones(1 << n, dtype=bool)
        for k, ch in enumerate(B, start=1):
            bit = (x >> ((i + k) % n)) & 1
            ok &= bit == int(ch)
        flips |= ok.astype(np.uint32) << i
    return x ^ flips


def census(f: np.ndarray) -> dict:
    size = len(f)
    indeg = np.bincount(f, minlength=size)
    leaves = int((indeg == 0).sum())
    alive = np.ones(size, dtype=bool)                  # states in the image of f^t
    transient = 0
    while True:
        nxt = np.zeros(size, dtype=bool)
        nxt[f[alive]] = True
        if nxt.sum() == alive.sum():
            break
        alive = nxt
        transient += 1
    cyc = {}
    seen = np.zeros(size, dtype=bool)
    fl = f.tolist()
    for s in np.nonzero(alive)[0].tolist():
        if not seen[s]:
            length, t = 0, s
            while not seen[t]:
                seen[t] = True
                t = fl[t]
                length += 1
            cyc[length] = cyc.get(length, 0) + 1
    hist = np.bincount(indeg)
    return {"leaves": leaves, "recurrent": int(alive.sum()), "run_in": transient,
            "cycles": [[l, c] for l, c in sorted(cyc.items())],
            "indegree": [[d, int(c)] for d, c in enumerate(hist.tolist()) if c]}


def overlaps(B: str) -> list[int]:
    r = len(B)
    return [k for k in range(1, r) if B[k:] == B[:r - k]]


def main(RMAX: int = 7, NMAX: int = 16) -> None:
    classes, disagreements, graphs = [], 0, 0
    for r in range(2, RMAX + 1):
        groups = {}
        for w in range(1 << r):
            B = format(w, f"0{r}b")
            groups.setdefault(tuple(overlaps(B)), []).append(B)
        for ov, words in sorted(groups.items()):
            rings = []
            for n in range(r + 1, NMAX + 1):
                sigs = []
                for B in words:
                    c = census(step_table(B, n))
                    c.pop("indegree")
                    sigs.append(c)
                    graphs += 1
                same = all(s == sigs[0] for s in sigs)
                disagreements += not same
                rings.append({"n": n, **sigs[0]})
            classes.append({"r": r, "overlaps": list(ov), "words": words, "rings": rings})
        print(f"claim 3: r = {r}: {len(groups)} overlap classes, rings up to {NMAX}, disagreements so far {disagreements}", flush=True)
    ex = {}
    for B in ("100", "110"):
        f = step_table(B, 6)
        ex[B] = {"map": f.tolist(), **census(f)}
    data = {"RMAX": RMAX, "NMAX": NMAX, "graphs": graphs, "disagreements": disagreements, "classes": classes, "example_n6": ex}
    out = Path(__file__).resolve().parent.parent / "evidence" / "claim_03.json"
    out.write_text(json.dumps({"claim": 3, "data": data}, sort_keys=True) + "\n")
    multi = sum(1 for c in classes if len(c["words"]) > 2)
    print(f"claim 3: {graphs} state diagrams, {len(classes)} classes ({multi} with more than one word up to complement), {disagreements} disagreements")
    if disagreements:
        raise SystemExit("MISMATCH")


if __name__ == "__main__":
    a = [int(v) for v in sys.argv[1:]]
    main(*a) if a else main()
