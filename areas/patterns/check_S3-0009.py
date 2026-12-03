"""Check for S3-0009 (survivor).
Inversion sequences avoiding the vincular patterns 0-12 and 01-2 are as numerous as ascent sequences avoiding 0-21 and 10-2.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0009.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 12 0-12 01-2', 'A 12 0-21 10-2']
d = run(jobs)
for k in ['I|0-12,01-2|all', 'A|0-21,10-2|all']: show(k, d[k])
ok = True
ok &= same(d['I|0-12,01-2|all'], d['A|0-21,10-2|all'], 0, 0)
verdict(ok, 'gth-n objects of type X containing no occurrence of P or Q. Claim: |I_n(0-12, 01-2)| = |A_n(0-21, 10-2)| for all n. Both: 1,2,5,13,34,90,243,672,1906,5544,16526,50441 (n=1..12). (A_n(0-21,10-2) = R_n(0-21,10-2) as sets.)')
