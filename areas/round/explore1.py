import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from fractions import Fraction
import flint
from zoo import ZOO
from detscan import detseq, DERIVED, MATS, NEED
from hunter.detect import recur, series

def fac(x):
    if x == 0: return "0"
    f = flint.fmpz(abs(x)).factor()
    return ("-" if x < 0 else "") + " ".join(f"{p}^{e}" if e > 1 else f"{p}" for p, e in f)

def study(seq, der, mat, N=24, show=10):
    a = DERIVED[der](ZOO[seq](2 * NEED(N) + 8))
    d = detseq(a, mat, N)
    print(f"== {seq}/{der}/{mat}")
    for n, x in enumerate(d[:show], 1): print("  n=%d  %s" % (n, fac(x)[:150]))
    if all(d):
        r = [Fraction(d[i + 1], d[i]) for i in range(len(d) - 1)]
        rr = [r[i + 1] / r[i] for i in range(len(r) - 1)]
        print("  ratio-of-ratios d(n+2)d(n)/d(n+1)^2, n=1..:", ", ".join(str(x) for x in rr[:12]))
    return d

if __name__ == "__main__":
    for s in sys.argv[1:]:
        seq, der, mat = s.split("/")
        study(seq, der, mat)
