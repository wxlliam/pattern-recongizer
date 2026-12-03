"""Check for S3-0014 (weak).
Ascent sequences avoiding the vincular pattern 0-21 (a letter, later an adjacent descent that stays above it) are counted by the antidiagonal sums of the nexus numbers.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0014.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 12 0-21']
d = run(jobs)
for k in ['A|0-21|all']: show(k, d[k])
ok = True
REF = [1, 2, 5, 14, 43, 144, 523, 2048, 8597, 38486, 182905, 919146, 4866871, 27068420, 157693007, 959873708, 6091057009, 40213034874, 275699950381, 1959625294310, 14418124498211, 109655727901592, 860946822538675, 6969830450679864, 58114638923638573]  # OEIS A047970, snapshot terms
ok &= all(x == y for x, y in zip(d['A|0-21|all'][0:], REF[0:])) and len(d['A|0-21|all']) > 5
verdict(ok, ' Claim: |A_n(0-21)| equals the n-th term (first term at n=1) of OEIS A047970 (antidiagonal sums of the nexus-number array A047969): 1,2,5,14,43,144,523,2048,8597,38486,182905,919146 (n=1..12). Also = |I_n(0-1-1, 1-0-0)|.')
