"""Check for S3-0004 (survivor).
Two more coincidences of the same kind: inversion sequences avoiding the vincular pattern 01-1 together with a second pattern are equinumerous with ascent sequences avoiding an unrelated-looking pair.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0004.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['I 11 01-1 12-0', 'A 11 100 21-0', 'A 11 110 21-0', 'I 11 01-1 021', 'A 11 101 201']
d = run(jobs)
for k in ['I|01-1,12-0|all', 'A|100,21-0|all', 'A|110,21-0|all', 'I|01-1,021|all', 'A|101,201|all']: show(k, d[k])
ok = True
ok &= same(d['I|01-1,12-0|all'], d['A|100,21-0|all'], 0, 0)
ok &= same(d['A|110,21-0|all'], d['A|100,21-0|all'], 0, 0)
ok &= same(d['I|01-1,021|all'], d['A|101,201|all'], 0, 0)
verdict(ok, '110, 21-0)| = 1,2,5,14,45,164,669,3012,14789,78430,445793,2698842; (b) |I_n(01-1, 021)| = |A_n(101, 201)| = 1,2,5,14,44,154,597,2547,11880,60188,329223,1933832 (n=1..12; 100, 110, 101, 201, 021 are consecutive patterns).')
