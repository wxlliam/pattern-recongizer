"""Check for S3-0063 (weak): Three families of permutations avoiding two patterns of length four contain exactly as many even as odd permutations at every size, although no swap of two neighbouring positions or values maps the family to itself: Av(1243,1342), Av(1234,1432) and Av(1432,3412).
Run from the repo root: .venv/bin/python areas/patterns/wave2/check_S3-0063.py
"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w2lib import *
d = run(["12 0 1-2-4-3 1-3-4-2", "12 0 1-2-3-4 1-4-3-2", "12 0 1-4-3-2 3-4-1-2"])
ok = True
for p in ("1-2-4-3,1-3-4-2", "1-2-3-4,1-4-3-2", "1-4-3-2,3-4-1-2"):
    a, e = d[p + "|all"], d[p + "|even"]; print(p, "size", a); print("   even - odd", [2 * x - y for x, y in zip(e, a)])
    ok &= all(2 * x == y for x, y in zip(e[1:], a[1:]))
print("PASS" if ok else "FAIL")
