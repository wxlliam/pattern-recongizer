"""Check for S3-0008 (survivor).
Inversion sequences avoiding 021 and the vincular pattern 10-2 are counted by the same numbers as permutations avoiding the four patterns 1342, 2341, 1423 and 4123.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0008.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 11 0-2-1 10-2', 'P 11 1-3-4-2 2-3-4-1 1-4-2-3 4-1-2-3']
d = run(jobs)
for k in ['I|0-2-1,10-2|all', 'P|1-3-4-2,2-3-4-1,1-4-2-3,4-1-2-3|all']: show(k, d[k])
ok = True
ok &= same(d['I|0-2-1,10-2|all'], d['P|1-3-4-2,2-3-4-1,1-4-2-3,4-1-2-3|all'], 0, 0)
verdict(ok, 'm: |I_n(0-2-1, 10-2)| = |Av_n(1-3-4-2, 2-3-4-1, 1-4-2-3, 4-1-2-3)| for all n. Both: 1,2,6,20,67,223,742,2484,8399,28731,99451,348127 (n=1..12). (The permutation class is {sigma : sigma and sigma^-1 avoid 1342 and 2341}.)')
