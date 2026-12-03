"""Check for S3-0056 (weak).
Three families of parking functions avoiding 112 together with a second pattern match OEIS entries about polyominoes, sets of lists and sylvester classes.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0056.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['K 9 0-0-1 1-1-0', 'K 9 0-0-1 01-1', 'K 9 0-0-1 0-1-2']
d = run(jobs)
for k in ['K|0-0-1,1-1-0|all', 'K|0-0-1,01-1|all', 'K|0-0-1,0-1-2|all']: show(k, d[k])
ok = True
REF = [1, 1, 3, 13, 69, 431, 3103, 25341, 231689, 2345851, 26065011, 315386633, 4128697741, 58145826519, 876660153671, 14089181041141, 240455356435473, 4343224875615731, 82776756452911579, 1660133837750060001, 34950186057896000021, 770651602576606800463]  # OEIS A007808, snapshot terms
ok &= all(x == y for x, y in zip(d['K|0-0-1,1-1-0|all'][0:], REF[1:])) and len(d['K|0-0-1,1-1-0|all']) > 5
REF = [1, 1, 3, 13, 73, 501, 4051, 37633, 394353, 4596553, 58941091, 824073141, 12470162233, 202976401213, 3535017524403, 65573803186921, 1290434218669921, 26846616451246353, 588633468315403843, 13564373693588558173, 327697927886085654441, 8281153039765859726341]  # OEIS A000262, snapshot terms
ok &= all(x == y for x, y in zip(d['K|0-0-1,01-1|all'][0:], REF[1:])) and len(d['K|0-0-1,01-1|all']) > 5
REF = [1, 3, 13, 69, 417, 2759, 19517, 145353, 1127649, 9043787, 74557581, 629098893, 5414566337, 47408631951, 421361152253, 3794711856273, 34576859275329, 318370709407123, 2959117215496589, 27738298012656597, 262027748776257633, 2492702803497220439, 23866706508597243453]  # OEIS A243688, snapshot terms
ok &= all(x == y for x, y in zip(d['K|0-0-1,0-1-2|all'][0:], REF[0:])) and len(d['K|0-0-1,0-1-2|all']) > 5
verdict(ok, '553,58941091; |PF_n(0-0-1, 0-1-2)| = |PF_n(0-0-1, 1-0-2)| = A243688(n) (sylvester classes of parking functions; intervals of the ascent lattice of Dyck paths): 1,3,13,69,417,2759,19517,145353,1127649,9043787 (n = 1..10).')
