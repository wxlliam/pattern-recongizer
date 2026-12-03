"""Check for S3-0015 (weak).
Ascent sequences in which no descent is later followed by a letter below its bottom are counted by the Bell numbers, although they are not the set-partition words.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0015.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 12 21-0']
d = run(jobs)
for k in ['A|21-0|all']: show(k, d[k])
ok = True
REF = [1, 1, 2, 5, 15, 52, 203, 877, 4140, 21147, 115975, 678570, 4213597, 27644437, 190899322, 1382958545, 10480142147, 82864869804, 682076806159, 5832742205057, 51724158235372, 474869816156751, 4506715738447323, 44152005855084346, 445958869294805289, 4638590332229999353, 49631246523618756274]  # OEIS A000110, snapshot terms
ok &= all(x == y for x, y in zip(d['A|21-0|all'][0:], REF[1:])) and len(d['A|21-0|all']) > 5
verdict(ok, 'f length-n objects of type X containing no occurrence of P or Q. Claim: |A_n(21-0)| = Bell(n) = 1,2,5,15,52,203,877,4140,21147,115975,678570,4213597 (n=1..12). The class is not R_n (e.g. the RGF 0,1,2,1,0 contains 21-0).')
