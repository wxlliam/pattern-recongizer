"""Check for S3-0018 (weak).
Derangements avoiding 3412 and 4321 are counted by a three-term linear recurrence a(n) = 3a(n-1) + a(n-2) - a(n-3).
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0018.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['P 12 3-4-1-2 4-3-2-1']
d = run(jobs)
for k in ['P|3-4-1-2,4-3-2-1|der']: show(k, d[k])
ok = True
REF = [1, 2, 7, 22, 71, 228, 733, 2356, 7573, 24342, 78243, 251498, 808395, 2598440, 8352217, 26846696, 86293865, 277376074, 891575391, 2865808382, 9211624463, 29609106380, 95173135221, 305916887580, 983314691581, 3160687827102, 10159461285307, 32655756991442]  # OEIS A030186, snapshot terms
ok &= all(x == y for x, y in zip(d['P|3-4-1-2,4-3-2-1|der'][1:], REF[0:])) and len(d['P|3-4-1-2,4-3-2-1|der']) > 6
verdict(ok, 'rs to sigma as a map i -> sigma(i). Claim: for n >= 2, #{derangements in Av_n(3-4-1-2, 4-3-2-1)} = A030186(n-2) (a(0)=1,a(1)=2,a(2)=7, a(n)=3a(n-1)+a(n-2)-a(n-3)): 0,1,2,7,22,71,228,733,2356,7573,24342,78243 for n=1..12.')
