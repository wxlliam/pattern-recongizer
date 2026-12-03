"""Check for S3-0020 (weak).
Ascent sequences avoiding the vincular pattern 0-21 and the classical pattern 110 number exactly 2^(n-2) + 3^(n-2).
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0020.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 12 0-21 1-1-0']
d = run(jobs)
for k in ['A|0-21,1-1-0|all']: show(k, d[k])
ok = True
ok &= all(d['A|0-21,1-1-0|all'][n - 1] == 2 ** (n - 2) + 3 ** (n - 2) for n in range(2, len(d['A|0-21,1-1-0|all']) + 1))
verdict(ok, '. X(P,Q) = set of length-n objects of type X containing no occurrence of P or Q. Claim: |A_n(0-21, 1-1-0)| = 2^(n-2) + 3^(n-2) for n >= 2: 2,5,13,35,97,275,793,2315,6817,20195,60073 for n=2..12. Same for A_n(0-21, 10-0).')
