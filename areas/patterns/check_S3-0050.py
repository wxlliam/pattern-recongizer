"""Check for S3-0050 (survivor).
Inversion sequences avoiding the vincular patterns 1-32 and 21-1 are counted by the vertices of the multiplihedra (painted binary trees), with generating function x c(x) c(x c(x)) for c the Catalan series.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0050.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 11 0-21 10-0']
d = run(jobs)
for k in ['I|0-21,10-0|all']: show(k, d[k])
ok = True
REF = [0, 1, 2, 6, 21, 80, 322, 1348, 5814, 25674, 115566, 528528, 2449746, 11485068, 54377288, 259663576, 1249249981, 6049846848, 29469261934, 144293491564, 709806846980, 3506278661820, 17385618278700, 86500622296800, 431718990188850, 2160826237261692]  # OEIS A121988, snapshot terms
ok &= all(x == y for x, y in zip(d['I|0-21,10-0|all'][0:], REF[1:])) and len(d['I|0-21,10-0|all']) > 5
verdict(ok, '_n(0-21, 10-0)| = A121988(n) (Number of vertices of the n-th multiplihedron.; g.f. x*c(x)*c(x*c(x)), c(x) = (1-sqrt(1-4x))/(2x)) for all n >= 1: 1,2,6,21,80,322,1348,5814,25674,115566,528528,2449746,11485068 for n=1..13.')
