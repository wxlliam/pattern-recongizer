"""Check for S3-0043 (survivor).
Cayley permutations avoiding the vincular patterns 13-2 and 31-2 are counted by walks in the three-dimensional octant with a fixed set of steps.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0043.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['C 11 02-1 20-1']
d = run(jobs)
for k in ['C|02-1,20-1|all']: show(k, d[k])
ok = True
REF = [1, 3, 11, 45, 195, 875, 4019, 18769, 88737, 423485, 2035845, 9844041, 47823225, 233223195, 1141000497, 5597006081, 27517037763, 135543341549, 668754328733, 3304220895803, 16345726019499, 80947574798049, 401245717273397, 1990558979593701, 9882254070061675, 49092760257782911, 244021679144664917]  # OEIS A151128, snapshot terms
ok &= all(x == y for x, y in zip(d['C|02-1,20-1|all'][0:], REF[0:])) and len(d['C|02-1,20-1|all']) > 5
from checklib import brute_cayley
B = brute_cayley(7, ['02-1', '20-1']); show('independent brute force n<=7', B)
ok &= B == d['C|02-1,20-1|all'][:7]
verdict(ok, ' first octant of Z^3) starting at (0,0,0) and consisting of n steps taken from {(-1, -1, 1), (0, 0, 1), (0, 1, 0), (1, 1, -1), (1, 1, 0)}.): 1,3,11,45,195,875,4019,18769,88737,423485,2035845,9844041,47823225 for n=1..13.')
