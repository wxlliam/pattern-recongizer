"""Check for S3-0044 (survivor).
Cayley permutations avoiding 112 and the vincular pattern 2-31 have generating function 1/(sqrt(1-4x) - x), the same as certain lattice paths allowed diagonal steps only on the diagonal.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0044.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['C 11 0-0-1 1-20']
d = run(jobs)
for k in ['C|0-0-1,1-20|all']: show(k, d[k])
ok = True
REF = [1, 3, 11, 43, 173, 707, 2917, 12111, 50503, 211263, 885831, 3720995, 15652239, 65913927, 277822147, 1171853635, 4945846997, 20884526283, 88224662549, 372827899079, 1576001732485, 6663706588179, 28181895551161, 119208323665543, 504329070986033, 2133944799315027]  # OEIS A026671, snapshot terms
ok &= all(x == y for x, y in zip(d['C|0-0-1,1-20|all'][0:], REF[0:])) and len(d['C|0-0-1,1-20|all']) > 5
from checklib import brute_cayley
B = brute_cayley(7, ['0-0-1', '1-20']); show('independent brute force n<=7', B)
ok &= B == d['C|0-0-1,1-20|all'][:7]
verdict(ok, 'mutations of length n avoiding every pattern of S. Claim: |Cay_n(0-0-1, 1-20)| = A026671(n) for n >= 1 (g.f. of A026671: 1/(sqrt(1-4x) - x)): 1,3,11,43,173,707,2917,12111,50503,211263,885831,3720995,15652239 for n=1..13.')
