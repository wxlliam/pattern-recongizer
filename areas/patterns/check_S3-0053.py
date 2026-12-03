"""Check for S3-0053 (weak).
Four further word classes with vincular patterns match OEIS entries whose definitions are close relatives (ascent sequences without flat steps, descent sequences, a known inversion-sequence family, pattern-avoiding matchings).
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0053.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['A 11 0-12 0-21', 'I 10 0-11 10-1', 'I 10 00-0 01-1', 'I 10 0-00 0-1-1']
d = run(jobs)
for k in ['A|0-12,0-21|all', 'I|0-11,10-1|all', 'I|00-0,01-1|all', 'I|0-00,0-1-1|all']: show(k, d[k])
ok = True
REF = [1, 1, 2, 4, 9, 21, 52, 134, 361, 1009, 2926, 8768, 27121, 86373, 282864, 950866, 3277169, 11564353, 41739130, 153919324, 579411641, 2224535125, 8703993420, 34681783422, 140637608089, 580019801201, 2431509498406, 10355296410712]  # OEIS A084261, snapshot terms
ok &= all(x == y for x, y in zip(d['A|0-12,0-21|all'][0:], REF[1:])) and len(d['A|0-12,0-21|all']) > 5
REF = [1, 1, 1, 2, 5, 16, 61, 271, 1372, 7795, 49093, 339386, 2554596, 20794982, 182010945, 1704439030, 17003262470, 180011279335, 2015683264820, 23801055350435, 295563725628564, 3850618520827590, 52514066450469255, 748191494586458700, 11115833059268126770]  # OEIS A138265, snapshot terms
ok &= all(x == y for x, y in zip(d['I|0-11,10-1|all'][0:], REF[2:])) and len(d['I|0-11,10-1|all']) > 5
REF = [1, 1, 2, 4, 9, 23, 67, 222, 832, 3501, 16412, 85062, 484013, 3004342, 20226212, 146930527, 1146389206, 9566847302, 85073695846, 803417121866, 8032911742979, 84796557160893, 942648626858310, 11009672174119829, 134809696481902160, 1727161011322322267, 23110946295566466698, 322435363123261622935]  # OEIS A225588, snapshot terms
ok &= all(x == y for x, y in zip(d['I|00-0,01-1|all'][0:], REF[1:])) and len(d['I|00-0,01-1|all']) > 5
REF = [1, 1, 2, 4, 10, 28, 88, 304, 1144, 4648, 20248, 94024, 463144, 2409928, 13198888, 75848584, 456066664, 2862257608, 18708144808, 127096142344, 895846801384, 6540722530888, 49392459602728, 385251753351304, 3099780861286504, 25698921466247368, 219294936264513448]  # OEIS A229046, snapshot terms
ok &= all(x == y for x, y in zip(d['I|0-00,0-1-1|all'][0:], REF[1:])) and len(d['I|0-00,0-1-1|all']) > 5
verdict(ok, '093,339386,2554596,20794982; |I_n(00-0, 01-1)| = A225588(n) (descent sequences): 1,2,4,9,23,67,222,832,3501,16412,85062,484013; |I_n(0-00, 0-1-1)| = A229046(n) (offset 0): 1,2,4,10,28,88,304,1144,4648,20248,94024,463144.')
