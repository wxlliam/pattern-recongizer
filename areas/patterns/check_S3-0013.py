"""Check for S3-0013 (weak).
Permutations with no decreasing triple and no three consecutive entries in the order low-high-middle are counted by the Dyck paths that never contain up-down-down-up.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0013.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['P 13 132 3-2-1']
d = run(jobs)
for k in ['P|132,3-2-1|all']: show(k, d[k])
ok = True
REF = [1, 1, 2, 4, 9, 23, 63, 178, 514, 1515, 4545, 13827, 42540, 132124, 413741, 1304891, 4141198, 13214815, 42375461, 136478383, 441285890, 1431925180, 4661485203, 15219836738, 49827678840, 163535624722, 537962562453, 1773437280323]  # OEIS A135307, snapshot terms
ok &= all(x == y for x, y in zip(d['P|132,3-2-1|all'][0:], REF[1:])) and len(d['P|132,3-2-1|all']) > 5
verdict(ok, 's to sigma as a map i -> sigma(i). Claim: |Av_n(3-2-1, 132)| (132 consecutive) = A135307(n) = number of Dyck paths of semilength n with no factor UDDU: 1,2,4,9,23,63,178,514,1515,4545,13827,42540,132124,413741 (n=1..14).')
