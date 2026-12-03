"""Check for S3-0006 (survivor).
Set partitions written as restricted growth words with no three consecutive strictly decreasing letters are as numerous as inversion sequences that avoid the pattern 011 and also have no three consecutive strictly decreasing letters.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0006.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['R 12 210', 'I 11 0-1-1 210']
d = run(jobs)
for k in ['I|0-1-1,210|all', 'R|210|all']: show(k, d[k])
ok = True
ok &= same(d['I|0-1-1,210|all'], d['R|210|all'], 0, 0)
verdict(ok, 'ontaining no occurrence of P or Q. Claim: |R_n(210)| = |I_n(0-1-1, 210)| for all n, with 210 the consecutive pattern on both sides and 0-1-1 classical. Both: 1,2,5,15,51,192,789,3504,16689,84717,455985,2591109 (n=1..12).')
