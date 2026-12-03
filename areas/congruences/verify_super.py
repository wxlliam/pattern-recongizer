"""Far-range verification of the supercongruence candidates from data/far_super_*.json (primes 5..PMAX).
Prints, for each (sequence, form, target), the largest k <= 4 such that the congruence holds mod p^k for ALL
primes 5 <= p <= PMAX, and the first prime where k+1 fails."""
import json, sys, glob, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from hunter.detect import congr
L = congr.legendre
CLAIMS = [  # (seq, form, target name, target fn(p, a1, a2))
    ("B(2,2,0,1)", "a(p)", "a(1)=5", lambda p, a1, a2: a1),
    ("B(2,2,0,1)", "a(p-1)", "1", lambda p, a1, a2: 1),
    ("B(2,2,0,1)", "a(2p)", "a(2)=73", lambda p, a1, a2: a2),
    ("B(2,2,0,1)", "a(2p-1)", "a(1)=5", lambda p, a1, a2: a1),
    ("B(0,1,0,1)", "a(p-1)", "1", lambda p, a1, a2: 1),
    ("B(0,1,0,1)", "a(2p-1)", "a(1)=3", lambda p, a1, a2: a1),
    ("B(2,1,0,-1)", "a(p)", "a(1)=-1", lambda p, a1, a2: a1),
    ("B(2,1,0,-1)", "a(2p)", "a(2)=-5", lambda p, a1, a2: a2),
    ("B(2,1,0,-1)", "a(p-1)", "1", lambda p, a1, a2: 1),
    ("B(1,2,0,-1)", "a(p)", "a(1)=-3", lambda p, a1, a2: a1),
    ("B(2,2,0,-1)", "a(p)", "a(1)=-3", lambda p, a1, a2: a1),
    ("B(2,2,0,-1)", "a(2p-1)", "a(1)=-3", lambda p, a1, a2: a1),
    ("B(3,1,0,-1)", "a(p-1)", "1", lambda p, a1, a2: 1),
    ("B(3,1,0,-1)", "a(2p-1)", "a(1)=-1", lambda p, a1, a2: a1),
    ("B(0,2,0,1)", "a(p-1)", "1", lambda p, a1, a2: 1),
    ("B(0,2,0,1)", "a(2p-1)", "a(1)=5", lambda p, a1, a2: a1),
    ("B(1,1,1,-1)", "a(p)", "a(1)=-3", lambda p, a1, a2: a1),
    ("B(1,1,1,-1)", "a(p-1)", "1", lambda p, a1, a2: 1),
    ("B(2,1,1,-1)", "a(p)", "a(1)=-3", lambda p, a1, a2: a1),
    ("B(2,1,1,-1)", "a(2p)", "a(2)", lambda p, a1, a2: a2),
    ("B(2,0,1,1)", "a(p)", "a(1)=3", lambda p, a1, a2: a1),
    ("B(2,0,1,1)", "psum1", "1", lambda p, a1, a2: 1),
    ("B(2,0,1,-1)", "psum1", "(-1|p)", lambda p, a1, a2: L(-1, p)),
    ("B(3,0,0,1)", "psum-1", "(-3|p)", lambda p, a1, a2: L(-3, p)),
    ("B(3,0,0,1)", "a(p)", "2", lambda p, a1, a2: 2),
    ("B(1,1,0,1)", "psum1", "(-1|p)", lambda p, a1, a2: L(-1, p)),
    ("B(1,1,0,1)", "a(p)", "a(1)=3", lambda p, a1, a2: a1),
    ("B(1,1,0,1)", "psum-1", "(2|p)", lambda p, a1, a2: L(2, p)),
]
res = []
for seq, form, tn, tf in CLAIMS:
    f = HERE / "data" / f"far_super_{seq}.json"
    if not f.exists():
        print("missing", seq); continue
    d = json.load(open(f))
    rows = {int(p): r for p, r in d["rows"].items()}
    P = sorted(rows)
    best, firstfail = 0, None
    for k in range(1, 5):
        bad = next((p for p in P if (rows[p][form] - tf(p, d["a1"], d["a2"])) % p ** k), None)
        if bad is not None:
            firstfail = bad; break
        best = k
    res.append({"seq": seq, "form": form, "target": tn, "k": best, "first_fail_next": firstfail, "primes": [P[0], P[-1], len(P)]})
    print(f"{seq:12s} {form:8s} == {tn:9s} mod p^{best} for all {len(P)} primes {P[0]}..{P[-1]}; mod p^{best+1} first fails at p={firstfail}")
json.dump(res, open(HERE / "data" / "verify_super.json", "w"))
