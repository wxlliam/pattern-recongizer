"""Check for S3-0052 (survivor).
Inversion sequences avoiding the vincular patterns 1-22 and 1-23 have a generating function satisfying the functional equation A(x) = 1 + x A(x + x^2).
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0052.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 11 0-11 0-12']
d = run(jobs)
for k in ['I|0-11,0-12|all']: show(k, d[k])
ok = True
REF = [1, 1, 1, 2, 4, 11, 33, 114, 438, 1845, 8458, 41823, 221539, 1250269, 7481758, 47278652, 314374316, 2192798077, 16000160519, 121831654450, 965946444587, 7958739329386, 68023023892680, 602115897105136, 5511499584735858]  # OEIS A127782, snapshot terms
ok &= all(x == y for x, y in zip(d['I|0-11,0-12|all'][0:], REF[2:])) and len(d['I|0-11,0-12|all']) > 5
verdict(ok, 'taining no occurrence of P or Q. Claim: |I_n(0-11, 0-12)| = A127782(n+1) for all n >= 1, where A127782 is defined by its g.f. A(x) = 1 + x*A(x+x^2): 1,2,4,11,33,114,438,1845,8458,41823,221539,1250269,7481758 for n=1..13.')
