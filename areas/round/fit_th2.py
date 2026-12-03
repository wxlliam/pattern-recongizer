import sys, math
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from toeplitz_hankel import legendre_type, th_det, TYPES, fac
from fit_th import ratfit
from hunter.prior_art import oeis
a = legendre_type(3, 1, 200)
N = 44
d = [th_det(a, "T+H1", n) for n in range(1, N + 1)]
assert all(x == 0 for x in d[1::2])
s = [math.isqrt(abs(x)) for x in d[0::2]]
assert all(y * y == abs(x) for x, y in zip(d[0::2], s))
print("sqrt|T+H1| odd n:", s[:6], "signs", [1 if x > 0 else -1 for x in d[0::2]][:8])
for x in s[:8]: print("   ", fac(x))
r = [Fraction(s[i + 1], s[i]) for i in range(len(s) - 1)]
q = [r[i + 1] / r[i] for i in range(len(r) - 1)]
print("q(m) =", ratfit(q, 1, maxdeg=6))
# T-H2 by parity
d2 = [th_det(a, "T-H2", n) for n in range(1, N + 1)]
r = [Fraction(d2[i + 1], d2[i]) for i in range(len(d2) - 1)]
q = [r[i + 1] / r[i] for i in range(len(r) - 1)]
print("T-H2 q odd n:", ratfit(q[0::2], 0, maxdeg=3), " (n=2m+1, m=0..)");
print("T-H2 q even n:", ratfit(q[1::2], 1, maxdeg=3), " (n=2m, m=1..)")
# moments
from math import comb
mu = [sum(comb(m, j) * a[abs(m - 2 * j)] for j in range(m + 1)) for m in range(14)]
print("mu", mu)
for name, t in [("mu", mu), ("T-H1/2^(2n-1)", [abs(th_det(a, "T-H1", n)) // 2 ** (2 * n - 1) for n in range(1, 10)]),
                ("T-H1", [abs(th_det(a, "T-H1", n)) for n in range(1, 9)]), ("T+H0", [abs(th_det(a, "T+H0", n)) for n in range(1, 9)]),
                ("T-H2", [abs(x) for x in d2[:8]]), ("sqrtT+H1", s[:7]), ("T", [abs(th_det(a, "T", n)) for n in range(1, 12)]),
                ("T+H0/2^(2n-1)", [abs(th_det(a, "T+H0", n)) // 2 ** (2 * n - 1) for n in range(1, 10)]),
                ("T-H2/2^(2n)", [abs(x) // 4 ** (i + 1) for i, x in enumerate(d2[:9])]), ("sqrt/2^", [x // 2 ** (2 * i + 1) for i, x in enumerate(s[:8])])]:
    r = oeis.lookup_local(t, candidate="S2-delannoy-TH", min_terms=5, note=name)
    print(name, t[:7], "->", [h[:2] for h in r["hits"][:3]], r["qid"])
