"""Check for S3-0019 (weak).
In the involution-counted class Av(23-1, 32-1), a permutation whose square is again in the class seems always to be its own inverse.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0019.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['P 14 23-1 32-1']
d = run(jobs)
for k in ['P|23-1,32-1|sq', 'P|23-1,32-1|invol', 'P|23-1,32-1|pow']: show(k, d[k])
ok = True
ok &= same(d['P|23-1,32-1|sq'], d['P|23-1,32-1|invol'], 0, 0)
ok &= same(d['P|23-1,32-1|pow'], d['P|23-1,32-1|invol'], 0, 0)
verdict(ok, ")}, of size Fibonacci F(n+1) = 1,2,3,5,8,...; the same count holds for 'all powers in the class'. Same statement tested for 23 further classes containing 2-3-1 or its vincular forms (list in scan_rel.py output, n <= 10).")
