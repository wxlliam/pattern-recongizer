"""Check for S3-0048 (survivor).
Inversion sequences avoiding the vincular pattern 13-2 and the classical pattern 2-1-2 are counted by the Baxter numbers.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0048.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 11 02-1 1-0-1']
d = run(jobs)
for k in ['I|02-1,1-0-1|all']: show(k, d[k])
ok = True
REF = [1, 1, 2, 6, 22, 92, 422, 2074, 10754, 58202, 326240, 1882960, 11140560, 67329992, 414499438, 2593341586, 16458756586, 105791986682, 687782586844, 4517543071924, 29949238543316, 200234184620736, 1349097425104912, 9154276618636016, 62522506583844272]  # OEIS A001181, snapshot terms
ok &= all(x == y for x, y in zip(d['I|02-1,1-0-1|all'][0:], REF[1:])) and len(d['I|02-1,1-0-1|all']) > 5
verdict(ok, 'nce of P or Q. Claim: |I_n(02-1, 1-0-1)| = A001181(n) (Baxter numbers, sum_k C(n+1,k-1)C(n+1,k)C(n+1,k+1)/(C(n+1,1)C(n+1,2))) for all n >= 1: 1,2,6,22,92,422,2074,10754,58202,326240,1882960,11140560,67329992 for n=1..13.')
