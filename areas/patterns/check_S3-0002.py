"""Check for S3-0002 (survivor).
Take the permutations with no three entries in decreasing order (anywhere) and no three consecutive entries in the order low-high-middle. On average such a permutation has exactly one fixed point, for every size.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0002.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['P 13 132 3-2-1']
d = run(jobs)
for k in ['P|132,3-2-1|totfix', 'P|132,3-2-1|all']: show(k, d[k])
ok = True
ok &= same(d['P|132,3-2-1|totfix'], d['P|132,3-2-1|all'], 0, 0)
verdict(ok, '-> sigma(i). Claim: for all n >= 1, sum over sigma in Av_n(3-2-1, 132) [132 consecutive] of #{i : sigma(i) = i} equals |Av_n(3-2-1, 132)|. Both equal 1,2,4,9,23,63,178,514,1515,4545,13827,42540,132124,413741 for n=1..14.')
