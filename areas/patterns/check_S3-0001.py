"""Check for S3-0001 (survivor).
Among permutations in which every adjacent pair is followed only by entries larger than the smaller of the two, those that form a single cycle are exactly as numerous as the self-inverse permutations of a set with two fewer elements.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0001.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['P 15 23-1 32-1']
d = run(jobs)
for k in ['P|23-1,32-1|cyc', 'P|23-1,32-1|all']: show(k, d[k])
ok = True
ok &= same(d['P|23-1,32-1|cyc'], d['P|23-1,32-1|all'], 2, 2)
verdict(ok, '. Claim: for n >= 3, #{sigma in Av_n(23-1, 32-1) : sigma is an n-cycle} = I(n-2), where I(m) = number of involutions of [m] (A000085 = 1,1,2,4,10,26,76,...). (|Av_n(23-1,32-1)| = I(n), so equivalently cyc(n) = all(n-2).)')
