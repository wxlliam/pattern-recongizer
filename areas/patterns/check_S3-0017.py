"""Check for S3-0017 (weak).
Ascent sequences avoiding both vincular patterns 12-0 and 21-0, inversion sequences avoiding 0-12 and 0-21, and set partitions avoiding 100 all follow a(n) = 2a(n-1) + (n-1)a(n-2).
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0017.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 12 12-0 21-0', 'I 12 0-12 0-21', 'R 13 1-0-0']
d = run(jobs)
for k in ['R|1-0-0|all', 'A|12-0,21-0|all', 'I|0-12,0-21|all']: show(k, d[k])
ok = True
REF = [1, 2, 5, 14, 43, 142, 499, 1850, 7193, 29186, 123109, 538078, 2430355, 11317646, 54229907, 266906858, 1347262321, 6965034370, 36833528197, 199037675054, 1097912385851, 6176578272782, 35409316648435, 206703355298074, 1227820993510153, 7416522514174082]  # OEIS A005425, snapshot terms
ok &= all(x == y for x, y in zip(d['R|1-0-0|all'][0:], REF[0:])) and len(d['R|1-0-0|all']) > 5
ok &= same(d['A|12-0,21-0|all'], d['R|1-0-0|all'], 0, 0)
ok &= same(d['I|0-12,0-21|all'], d['R|1-0-0|all'], 0, 0)
verdict(ok, 'type X containing no occurrence of P or Q. Claim: |A_n(12-0, 21-0)| = |I_n(0-12, 0-21)| = |R_n(1-0-0)| = A005425(n) (a(0)=1,a(1)=2,a(n)=2a(n-1)+(n-1)a(n-2)): 1,2,5,14,43,142,499,1850,7193,29186,123109,538078 for n=1..12.')
