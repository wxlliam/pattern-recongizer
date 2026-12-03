"""Check for S3-0005 (survivor).
Inversion sequences with no 'rise later followed by something bigger' pattern 0-12 and no consecutive 010 are as numerous as permutations avoiding the vincular pattern 1-23 and the consecutive pattern 231.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0005.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 11 0-12 010', 'P 11 1-23 231']
d = run(jobs)
for k in ['I|0-12,010|all', 'P|1-23,231|all']: show(k, d[k])
ok = True
ok &= same(d['I|0-12,010|all'], d['P|1-23,231|all'], 0, 0)
verdict(ok, 'ern of S. Cycle structure refers to sigma as a map i -> sigma(i). Claim: |I_n(0-12, 010)| = |Av_n(1-23, 231)| for all n (231 consecutive, 010 consecutive). Both: 1,2,4,9,25,83,307,1242,5516,26659,138345,765867 (n=1..12).')
