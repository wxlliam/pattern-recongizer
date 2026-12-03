"""Check for S3-0012 (survivor).
Inversion sequences avoiding 011 and the vincular pattern 12-0, and set partitions avoiding 1-00 and 2-01, are both counted by the coefficients of the series sum_n x^n (1+(1+x))(1+(1+x)^2)...(1+(1+x)^n), an OEIS entry with no combinatorial interpretation attached.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0012.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 11 0-1-1 12-0', 'R 13 1-00 2-01', 'R 13 100 2-01', 'R 13 110 2-01']
d = run(jobs)
for k in ['R|1-00,2-01|all', 'I|0-1-1,12-0|all', 'R|100,2-01|all', 'R|110,2-01|all']: show(k, d[k])
ok = True
REF = [1, 2, 5, 14, 44, 151, 560, 2221, 9353, 41575, 194148, 948716, 4834965, 25624951, 140886544, 801808675, 4714489141, 28590416466, 178551890345, 1146748103103, 7564646759295, 51195535619574, 355096311786622, 2521828180324820, 18321335891780843, 136055733744848751]  # OEIS A207081, snapshot terms
ok &= all(x == y for x, y in zip(d['R|1-00,2-01|all'][0:], REF[0:])) and len(d['R|1-00,2-01|all']) > 5
ok &= same(d['I|0-1-1,12-0|all'], d['R|1-00,2-01|all'], 0, 0)
ok &= same(d['R|100,2-01|all'], d['R|1-00,2-01|all'], 0, 0)
ok &= same(d['R|110,2-01|all'], d['R|1-00,2-01|all'], 0, 0)
verdict(ok, '2-0)| = |R_n(1-00, 2-01)| = |R_n(100, 2-01)| = |R_n(110, 2-01)| = A207081(n-1) for n >= 1, where A207081 has g.f. Sum_{k>=0} x^k Prod_{j=1..k} (1 + (1+x)^j) = 1,2,5,14,44,151,560,2221,9353,41575,194148,948716,4834965,...')
