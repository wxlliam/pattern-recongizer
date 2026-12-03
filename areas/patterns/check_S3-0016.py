"""Check for S3-0016 (weak).
Ascent sequences avoiding the vincular pattern 02-1 are as numerous as those avoiding the classical pattern 210 (both counted by set partitions without 3-crossings), although the two sets differ.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0016.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 12 02-1', 'A 12 2-1-0']
d = run(jobs)
for k in ['A|02-1|all', 'A|2-1-0|all']: show(k, d[k])
ok = True
ok &= same(d['A|02-1|all'], d['A|2-1-0|all'], 0, 0)
REF = [1, 1, 2, 5, 15, 52, 202, 859, 3930, 19095, 97566, 520257, 2877834, 16434105, 96505490, 580864901, 3573876308, 22426075431, 143242527870, 929759705415, 6123822269373, 40877248201308, 276229252359846, 1887840181793185, 13037523684646810, 90913254352507057]  # OEIS A108304, snapshot terms
ok &= all(x == y for x, y in zip(d['A|02-1|all'][0:], REF[1:])) and len(d['A|02-1|all']) > 5
verdict(ok, 'set of length-n objects of type X containing no occurrence of P or Q. Claim: |A_n(02-1)| = |A_n(2-1-0)| = A108304(n) = 1,2,5,15,52,202,859,3930,19095,97566,520257,2877834 (n=1..12). Also = |I_n(01-1, 2-0-1)| for n <= 10.')
