"""Check for S3-0051 (survivor).
Ascent sequences avoiding three consecutive increasing entries and the vincular pattern 13-2 are counted by standard Young tableaux with at most five rows.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0051.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 13 012 02-1']
d = run(jobs)
for k in ['A|012,02-1|all']: show(k, d[k])
ok = True
REF = [1, 1, 2, 4, 10, 26, 75, 225, 715, 2347, 7990, 27908, 99991, 365587, 1362310, 5159208, 19831101, 77233517, 304423574, 1212962072, 4881181036, 19821471956, 81165639197, 334925706659, 1391935877463, 5823186349671, 24511802558326, 103772782048252, 441696903185704]  # OEIS A049401, snapshot terms
ok &= all(x == y for x, y in zip(d['A|012,02-1|all'][0:], REF[1:])) and len(d['A|012,02-1|all']) > 5
verdict(ok, 'ber of Young tableaux of height <= 5.; equivalently involutions of [n] with no decreasing subsequence of length 6) for all n >= 1: 1,2,4,10,26,75,225,715,2347,7990,27908,99991,365587,1362310,5159208,19831101 for n=1..16.')
