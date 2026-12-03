import sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from zoo import ZOO
from detscan import detseq, DERIVED, NEED
from fit_th import ratfit
N = 40
for s in sys.argv[1:]:
    seq, der, mat = s.split("/")
    a = DERIVED[der](ZOO[seq](2 * NEED(N) + 8))
    d = detseq(a, mat, N)
    r = [Fraction(d[i + 1], d[i]) for i in range(len(d) - 1)]
    q = [r[i + 1] / r[i] for i in range(len(r) - 1)]     # q[i] = d(i+3)d(i+1)/d(i+2)^2, i.e. n = i+1
    print(s, "all n:", ratfit(q, 1, maxdeg=4))
    print("   n odd  (n=2m+1, m>=0):", ratfit(q[0::2], 0, maxdeg=5))
    print("   n even (n=2m,   m>=1):", ratfit(q[1::2], 1, maxdeg=5))
