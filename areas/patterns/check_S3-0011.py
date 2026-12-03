"""Check for S3-0011 (survivor).
Among the permutations avoiding 4321 and 3421 (a family counted by the large Schroeder numbers), those with no fixed point are counted by an old OEIS sequence called 'generalized Fibonacci numbers', defined with no reference to permutations.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0011.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['P 11 3-4-2-1 4-3-2-1']
d = run(jobs)
for k in ['P|3-4-2-1,4-3-2-1|der']: show(k, d[k])
ok = True
REF = [1, 2, 7, 26, 107, 468, 2141, 10124, 49101, 242934, 1221427, 6222838, 32056215, 166690696, 873798681, 4612654808, 24499322137, 130830894666, 702037771647, 3783431872018, 20469182526595, 111133368084892, 605312629105205, 3306633429423460, 18111655081108453]  # OEIS A006603, snapshot terms
ok &= all(x == y for x, y in zip(d['P|3-4-2-1,4-3-2-1|der'][1:], REF[0:])) and len(d['P|3-4-2-1,4-3-2-1|der']) > 6
verdict(ok, ' #{sigma in Av_n(4-3-2-1, 3-4-2-1) : sigma(i) != i for all i} = A006603(n-2), where A006603 = 1,2,7,26,107,468,2141,10124,49101,242934,1221427,... Computed: 0,1,2,7,26,107,468,2141,10124,49101,242934,1221427 for n=1..12.')
