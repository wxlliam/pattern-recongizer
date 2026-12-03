"""Check for S3-0003 (survivor).
Two differently defined families of integer words have the same counts: ascent sequences that never have a descent a>b preceded somewhere by a letter bigger than a, and inversion sequences avoiding two small vincular patterns.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0003.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 11 2-10', 'I 11 01-1 2-01']
d = run(jobs)
for k in ['A|2-10|all', 'I|01-1,2-01|all']: show(k, d[k])
ok = True
ok &= same(d['A|2-10|all'], d['I|01-1,2-01|all'], 0, 0)
verdict(ok, ' p_{a+1} has no dash. X(P,Q) = set of length-n objects of type X containing no occurrence of P or Q. Claim: |A_n(2-10)| = |I_n(01-1, 2-01)| for all n. Both: 1,2,5,15,52,204,893,4313,22767,130299,802982,5297165 (n=1..12).')
