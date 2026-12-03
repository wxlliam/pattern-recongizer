"""Check for S3-0021 (weak).
Ascent sequences avoiding 0-00 and 1-01, and inversion sequences avoiding 011 and 0-12, are counted by the series sum_k x^k (1+x)^(k(k+1)/2).
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0021.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 12 0-00 1-01', 'I 12 0-1-1 0-12']
d = run(jobs)
for k in ['A|0-00,1-01|all', 'I|0-1-1,0-12|all']: show(k, d[k])
ok = True
REF = [1, 1, 2, 4, 10, 27, 81, 262, 910, 3363, 13150, 54135, 233671, 1053911, 4951997, 24177536, 122381035, 640937746, 3466900453, 19337255086, 111057640382, 655892813805, 3978591077096, 24760700544301, 157941950878839]  # OEIS A121690, snapshot terms
ok &= all(x == y for x, y in zip(d['A|0-00,1-01|all'][0:], REF[1:])) and len(d['A|0-00,1-01|all']) > 5
ok &= same(d['I|0-1-1,0-12|all'], d['A|0-00,1-01|all'], 0, 0)
verdict(ok, ' of length-n objects of type X containing no occurrence of P or Q. Claim: |A_n(0-00, 1-01)| = |I_n(0-1-1, 0-12)| = A121690(n) (g.f. Sum_k x^k (1+x)^(k(k+1)/2)): 1,2,4,10,27,81,262,910,3363,13150,54135,233671 for n=1..12.')
