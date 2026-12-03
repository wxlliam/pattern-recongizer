"""Check for S3-0075 (weak): Take the identity together with the permutations that have exactly one descent and whose second increasing run starts with 1. Exactly half of them have no fixed point, a quarter have one, an eighth have two: the number of fixed points is geometrically distributed, with mean exactly 1.
Run from the repo root: .venv/bin/python areas/patterns/wave2/check_S3-0075.py
"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w2lib import *
d = run(["18 0 1-32 3-2-1"])
ok = True
for k, key in enumerate(("der", "fix1", "fix2")):
    s = d["1-32,3-2-1|" + key]; print(key, s); ok &= all(s[n - 1] == 2 ** (n - 2 - k) for n in range(k + 3, 19))
print("PASS" if ok else "FAIL")
