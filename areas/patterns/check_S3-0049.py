"""Check for S3-0049 (survivor).
Two classes of words avoiding a vincular and a classical pattern (ascent sequences avoiding 1-32 and 3-2-1; inversion sequences avoiding 13-2 and 2-1-3) are counted by two sister OEIS sequences that are defined only through their Hankel determinants being the Somos-4 sequence.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0049.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 12 0-21 2-1-0', 'I 11 02-1 1-0-2']
d = run(jobs)
for k in ['A|0-21,2-1-0|all', 'I|02-1,1-0-2|all']: show(k, d[k])
ok = True
REF = [1, 1, 2, 5, 14, 43, 143, 507, 1887, 7279, 28828, 116455, 477709, 1983779, 8321474, 35203777, 150014157, 643302743, 2773997104, 12020733635, 52319374842, 228616865437, 1002544803949, 4410700121313, 19462407890220, 86111960348939, 381956399941011]  # OEIS A254314, snapshot terms
ok &= all(x == y for x, y in zip(d['A|0-21,2-1-0|all'][0:], REF[1:])) and len(d['A|0-21,2-1-0|all']) > 5
REF = [1, 1, 2, 6, 21, 78, 299, 1172, 4677, 18947, 77746, 322545, 1350906, 5704822, 24265651, 103872254, 447146683, 1934538301, 8407277728, 36685185300, 160663301053, 705974374128, 3111584887543, 13752592535137, 60939737103636, 270672216346769, 1204862348053296]  # OEIS A254316, snapshot terms
ok &= all(x == y for x, y in zip(d['I|02-1,1-0-2|all'][0:], REF[1:])) and len(d['I|02-1,1-0-2|all']) > 5
verdict(ok, '474,35203777 (n=1..15). (b) |I_n(02-1, 1-0-2)| = A254316(n) (Hankel transform of a(n) is A006720(n+1). Hankel transform of a(n+1) is A006720(n+3).): 1,2,6,21,78,299,1172,4677,18947,77746,322545,1350906,5704822 (n=1..13).')
