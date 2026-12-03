"""Check for S3-0041 (survivor).
Ordered set partitions written as words (Cayley permutations) that avoid the two vincular patterns 13-2 and 2-13 are counted by the multi-directed animals on the triangular lattice, a family from statistical physics whose generating function is known not to satisfy any linear differential equation.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0041.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['C 11 02-1 1-02']
d = run(jobs)
for k in ['C|02-1,1-02|all']: show(k, d[k])
ok = True
REF = [1, 3, 11, 44, 184, 790, 3450, 15242, 67895, 304267, 1369761, 6188002, 28031111, 127253141, 578694237, 2635356807, 12015117401, 54831125131, 250418753498, 1144434017309]  # OEIS A059715, snapshot terms
ok &= all(x == y for x, y in zip(d['C|02-1,1-02|all'][0:], REF[0:])) and len(d['C|02-1,1-02|all']) > 5
from checklib import brute_cayley
B = brute_cayley(7, ['02-1', '1-02']); show('independent brute force n<=7', B)
ok &= B == d['C|02-1,1-02|all'][:7]
verdict(ok, 'pattern of S. Claim: |Cay_n(02-1, 1-02)| = A059715(n) for all n >= 1 (A059715: Number of multi-directed animals on the triangular lattice.): 1,3,11,44,184,790,3450,15242,67895,304267,1369761,6188002,28031111 for n=1..13.')
