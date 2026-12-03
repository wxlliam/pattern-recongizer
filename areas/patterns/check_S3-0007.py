"""Check for S3-0007 (survivor).
Three further coincidences between inversion sequences avoiding 011 plus one more pattern and set partitions (restricted growth words) avoiding consecutive or vincular patterns.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0007.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 11 0-1-1 021', 'R 12 101 201', 'I 11 0-1-1 120', 'R 12 100 201', 'I 11 0-1-1 21-0', 'R 12 2-01', 'R 12 2-10']
d = run(jobs)
for k in ['I|0-1-1,021|all', 'R|101,201|all', 'I|0-1-1,120|all', 'R|100,201|all', 'I|0-1-1,21-0|all', 'R|2-01|all', 'R|2-10|all']: show(k, d[k])
ok = True
ok &= same(d['I|0-1-1,021|all'], d['R|101,201|all'], 0, 0)
ok &= same(d['I|0-1-1,120|all'], d['R|100,201|all'], 0, 0)
ok &= same(d['I|0-1-1,21-0|all'], d['R|2-01|all'], 0, 0)
ok &= same(d['R|2-10|all'], d['R|2-01|all'], 0, 0)
verdict(ok, '2,5,14,44,152,572,2325,10142,47219,233540,1221985; (c) |I_n(0-1-1, 21-0)| = |R_n(2-01)| = |R_n(2-10)| = 1,2,5,15,51,190,762,3256,14718,69996,348689,1812810 (n=1..12; three-letter patterns without dashes are consecutive).')
