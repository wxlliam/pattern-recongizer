"""Check for S3-0010 (survivor).
Three families of words - inversion sequences, ascent sequences and set-partition words - each restricted by a different pair of small vincular patterns, have the same counts.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0010.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 12 0-11 01-2', 'A 12 0-11 10-2', 'R 12 0-21 00-1']
d = run(jobs)
for k in ['I|0-11,01-2|all', 'A|0-11,10-2|all', 'R|0-21,00-1|all']: show(k, d[k])
ok = True
ok &= same(d['I|0-11,01-2|all'], d['A|0-11,10-2|all'], 0, 0)
ok &= same(d['R|0-21,00-1|all'], d['A|0-11,10-2|all'], 0, 0)
verdict(ok, 'ype X containing no occurrence of P or Q. Claim: |I_n(0-11, 01-2)| = |A_n(0-11, 10-2)| = |R_n(0-21, 00-1)| for all n. All: 1,2,4,9,21,52,136,376,1096,3359,10790,36216 (n=1..12). (A_n(0-11,10-2) = R_n(0-11,10-2) as sets.)')
