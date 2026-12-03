"""Check for S3-0045 (survivor).
Three classes of Cayley permutations defined by vincular patterns with repeated letters match three OEIS entries defined only by q-series-like generating functions (products of (1+x)^k - 1 and relatives).
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0045.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['C 9 0-01', 'C 9 0-00 0-01', 'C 9 0-10 000']
d = run(jobs)
for k in ['C|0-01|all', 'C|0-00,0-01|all', 'C|0-10,000|all']: show(k, d[k])
ok = True
REF = [1, 1, 3, 12, 61, 380, 2815, 24213, 237348, 2612681, 31915787, 428481472, 6271362282, 99388642292, 1695614865711, 30984649882928, 603790447393402, 12498732438500663, 273902239550757626, 6334968666307580051, 154211723833861061644, 3941258052200287007636]  # OEIS A158691, snapshot terms
ok &= all(x == y for x, y in zip(d['C|0-01|all'][0:], REF[1:])) and len(d['C|0-01|all']) > 5
REF = [1, 1, 3, 11, 55, 339, 2499, 21433, 209717, 2305719, 28141925, 377579731, 5523750291, 87508680045, 1492510215135, 27266981038343, 531245913925837, 10995334516297279, 240925208376757203, 5571653169126500083, 135617881389268715939, 3465772763274106884733]  # OEIS A207556, snapshot terms
ok &= all(x == y for x, y in zip(d['C|0-00,0-01|all'][0:], REF[1:])) and len(d['C|0-00,0-01|all']) > 5
REF = [1, 1, 3, 11, 56, 350, 2609, 22582, 222625, 2462969, 30219676, 407276420, 5981197376, 95073427910, 1626294895274, 29788176027819, 581704672430937, 12064521684969823, 264843222932272690, 6135057298705027024, 149559103545555671423, 3827360866024134614644]  # OEIS A207433, snapshot terms
ok &= all(x == y for x, y in zip(d['C|0-10,000|all'][0:], REF[1:])) and len(d['C|0-10,000|all']) > 5
verdict(ok, '1..k} ((1+x)^j - 1)): 1,3,11,55,339,2499,21433,209717,2305719,28141925; (c) |Cay_n(0-10, 000)| = A207433(n) (g.f. Sum_k Prod_{j=1..k} (q^j - 1), q = 1+x+x^2): 1,3,11,56,350,2609,22582,222625,2462969,30219676 (n = 1..10).')
