"""Check for S3-0046 (weak).
Two Cayley-permutation classes with simple closed forms: one is a Stirling transform of the powers of two, the other is n*3^(n-1) + (3^n+1)/2.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0046.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['C 11 0-0-1 01-2', 'C 11 0-12 2-10']
d = run(jobs)
for k in ['C|0-0-1,01-2|all', 'C|0-12,2-10|all']: show(k, d[k])
ok = True
REF = [1, 1, 3, 11, 47, 227, 1215, 7107, 44959, 305091, 2206399, 16913987, 136823263, 1163490499, 10366252031, 96491364675, 935976996127, 9440144423875, 98800604237119, 1071092025420867, 12008090971866207, 139014305916844739, 1659578039401022079, 20405708646650507075]  # OEIS A035009, snapshot terms
ok &= all(x == y for x, y in zip(d['C|0-0-1,01-2|all'][0:], REF[1:])) and len(d['C|0-0-1,01-2|all']) > 5
REF = [1, 3, 11, 41, 149, 527, 1823, 6197, 20777, 68891, 226355, 738113, 2391485, 7705895, 24712007, 78918989, 251105873, 796364339, 2518233179, 7942120025, 24988621541, 78452649023, 245818300271, 768835960421, 2400651060089]  # OEIS A086972, snapshot terms
ok &= all(x == y for x, y in zip(d['C|0-12,2-10|all'][0:], REF[0:])) and len(d['C|0-12,2-10|all']) > 5
verdict(ok, '(n,k) 2^(k-1) (A035009): 1,3,11,47,227,1215,7107,44959,305091,2206399,16913987; |Cay_n(0-12, 2-10)| = n*3^(n-1) + (3^n+1)/2 with n replaced by n-1 (A086972(n-1)): 1,3,11,41,149,527,1823,6197,20777,68891,226355 (n=1..11).')
