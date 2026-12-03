"""Check for S3-0077 (survivor): Permutations that avoid the vincular pattern 1-23 together with their inverse are as numerous as permutations that avoid 1-32 together with their inverse.
Run from the repo root: .venv/bin/python areas/patterns/wave2/check_S3-0077.py
"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w2lib import *
d = run(["11 11 1-23", "11 11 1-32"])
a, b = d["1-23|inv"], d["1-32|inv"]
print("sigma, sigma^-1 avoid 1-23:", a); print("sigma, sigma^-1 avoid 1-32:", b)
ok = a == b
import itertools
def inv(w):
    o = [0] * len(w)
    for i, x in enumerate(w): o[x] = i
    return tuple(o)
for n in range(1, 8):
    c = [sum(1 for w in brute_class(n, [p]) if not contains(inv(w), parse(p))) for p in ("1-23", "1-32")]
    ok &= c[0] == c[1] == a[n - 1]
print("PASS" if ok else "FAIL")
