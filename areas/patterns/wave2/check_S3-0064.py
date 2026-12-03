"""Check for S3-0064 (weak): Among the permutations avoiding 2413 the even ones outnumber the odd ones by exactly one when n is 0 or 1 mod 4, and the two are exactly balanced otherwise - for classes with up to 146 million members.
Run from the repo root: .venv/bin/python areas/patterns/wave2/check_S3-0064.py
"""
import sys, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from w2lib import *
d = run(["11 0 2-4-1-3"])
a, e = d["2-4-1-3|all"], d["2-4-1-3|even"]; im = [2 * x - y for x, y in zip(e, a)]
print("sizes", a); print("even - odd", im)
print("PASS" if all(x == (1 if n % 4 in (0, 1) else 0) for n, x in enumerate(im, 1)) else "FAIL")
