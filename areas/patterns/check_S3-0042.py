"""Check for S3-0042 (survivor).
Cayley permutations avoiding the single vincular pattern 13-2 are counted by walks in the quarter plane with a fixed set of steps that end on the vertical axis.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0042.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['C 10 02-1']
d = run(jobs)
for k in ['C|02-1|all']: show(k, d[k])
ok = True
REF = [1, 1, 3, 12, 57, 301, 1707, 10191, 63244, 404503, 2650293, 17709684, 120288313, 828352036, 5771747783, 40625485570, 288482116987, 2064429518054, 14874855533504, 107832596542894, 785986247826371, 5757192302807027, 42357833323697589, 312901369167191854, 2319946973815289676]  # OEIS A151498, snapshot terms
ok &= all(x == y for x, y in zip(d['C|02-1|all'][0:], REF[1:])) and len(d['C|02-1|all']) > 5
from checklib import brute_cayley
B = brute_cayley(7, ['02-1']); show('independent brute force n<=7', B)
ok &= B == d['C|02-1|all'][:7]
verdict(ok, 'the first quadrant of Z^2) starting at (0,0), ending on the vertical axis and consisting of 2 n steps taken from {(-1, 1), (1, -1), (1, 0)}.): 1,3,12,57,301,1707,10191,63244,404503,2650293,17709684,120288313 for n=1..12.')
