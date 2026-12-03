import sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from toeplitz_hankel import legendre_type, th_det, TYPES
from hunter.detect import recur
import sympy as sp

def ratfit(vals, start, maxdeg=3):
    """fit vals[k] (k = start, start+1, ...) as p(n)/q(n), deg <= maxdeg, by linear algebra over Q; returns sympy expr or None"""
    n = sp.symbols('n')
    for dg in range(0, maxdeg + 1):
        unknowns = 2 * dg + 2
        if len(vals) < unknowns + 4: break
        rows = []
        for k, v in enumerate(vals):
            m = k + start
            rows.append([sp.Rational(m) ** e for e in range(dg + 1)] + [-sp.Rational(v.numerator, v.denominator) * sp.Rational(m) ** e for e in range(dg + 1)])
        M = sp.Matrix(rows)
        ns = M.nullspace()
        if ns:
            v = ns[0]
            p = sum(v[e] * n ** e for e in range(dg + 1)); q = sum(v[dg + 1 + e] * n ** e for e in range(dg + 1))
            return sp.factor(p / q)
    return None

a = legendre_type(3, 1, 200)
N = 16
for typ in ["T-H1", "T+H0", "T-H2", "T+H1", "T-H3", "T+H2", "T+H3"]:
    d = [th_det(a, typ, n) for n in range(1, N + 1)]
    if typ == "T+H1": d = d[0::2]
    if not all(d): print(typ, "has zeros", d[:8]); continue
    r = [Fraction(d[i + 1], d[i]) for i in range(len(d) - 1)]
    q = [r[i + 1] / r[i] for i in range(len(r) - 1)]
    print(typ, "d1,d2 =", d[0], d[1], " q(n)=d(n+2)d(n)/d(n+1)^2 =", ratfit(q, 1), "   [", ", ".join(map(str, q[:5])), "]")
