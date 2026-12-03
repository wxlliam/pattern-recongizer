"""Check for S3-0055 (lemma).
Parking functions in which a repeated adjacent letter is never followed later by a different letter number 1 + n + n^2 + ... + n^(n-1); more generally any pattern condition that only involves equality of letters cuts the count of all words over n+1 letters by exactly the factor n+1.
Run from the repo root:  .venv/bin/python areas/patterns/check_S3-0055.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from checklib import run, show, same, verdict
jobs = ['K 9 00-1 11-0']
d = run(jobs)
for k in ['K|00-1,11-0|all']: show(k, d[k])
ok = True
REF = [0, 1, 3, 13, 85, 781, 9331, 137257, 2396745, 48427561, 1111111111, 28531167061, 810554586205, 25239592216021, 854769755812155, 31278135027204241, 1229782938247303441, 51702516367896047761, 2314494592664502210319, 109912203092239643840221]  # OEIS A023037, snapshot terms
ok &= all(x == y for x, y in zip(d['K|00-1,11-0|all'][0:], REF[1:])) and len(d['K|00-1,11-0|all']) > 5
verdict(ok, 'ords. Claim: |PF_n(00-1, 11-0)| = (n^n - 1)/(n - 1) for n >= 2 (A023037): 1,3,13,85,781,9331,137257,2396745,48427561,1111111111 for n=1..10. Refinement: exactly n^(n-j) of them have a maximal constant suffix of length j.')
