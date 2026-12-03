"""wave-2 helpers for S2-round: exact determinants, smoothness screen, sequence generators."""
import sys
from fractions import Fraction
from math import comb, gcd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import flint

_PR = [p for p in range(2, 2000) if all(p % q for q in range(2, int(p ** .5) + 1))]

def smooth_rest(v, bound):
    """|v| with all prime factors <= bound removed (v integer != 0)."""
    v = abs(int(v))
    for p in _PR:
        if p > bound: break
        while v % p == 0: v //= p
    return v

def is_smooth(v, bound):
    if isinstance(v, Fraction): return v != 0 and smooth_rest(v.numerator, bound) == 1 and smooth_rest(v.denominator, bound) == 1
    return v != 0 and smooth_rest(v, bound) == 1

import os
SLOPE = int(os.environ.get("W2_SLOPE", "4"))
def sb(n):
    """smoothness bound used by the scans at matrix size n (W2_SLOPE*n + 12; scans were run with slope 4 and again with slope 8)."""
    return SLOPE * n + 12

def round_seq(vals, n0=1, slope=None, const=12, min_big=4, big=10 ** 6):
    """vals[k] is the value at n = n0+k.  True iff every nonzero value is (slope*n+const)-smooth and at least
    min_big values exceed `big` in absolute value (numerator or denominator)."""
    nb = 0
    for k, v in enumerate(vals):
        if v == 0: continue
        if not is_smooth(v, (SLOPE if slope is None else slope) * (n0 + k) + const): return False
        if isinstance(v, Fraction):
            if max(abs(v.numerator), v.denominator) > big: nb += 1
        elif abs(v) > big: nb += 1
    return nb >= min_big

def det(f, n):
    """exact determinant of the n x n matrix f(i,j) (ints or Fractions)."""
    ent = [f(i, j) for i in range(n) for j in range(n)]
    if all(isinstance(e, int) for e in ent):
        return int(flint.fmpz_mat(n, n, ent).det())
    L = 1
    for e in ent:
        e = Fraction(e); L = L * e.denominator // gcd(L, e.denominator)
    d = int(flint.fmpz_mat(n, n, [int(Fraction(e) * L) for e in ent]).det())
    return Fraction(d, L ** n)

def detseq(f, N, n0=1):
    return [det(f, n) for n in range(n0, N + 1)]

def factor_small(v, bound=5000):
    """dict prime->exp for the bound-smooth part, plus the rest."""
    out = {}
    num, den = (v.numerator, v.denominator) if isinstance(v, Fraction) else (int(v), 1)
    rest = [abs(num), den]
    for s, idx in ((1, 0), (-1, 1)):
        x = rest[idx]
        for p in _PR:
            if p > bound: break
            while x % p == 0: x //= p; out[p] = out.get(p, 0) + s
        rest[idx] = x
    return out, Fraction(rest[0], rest[1])

def fstr(v, bound=5000):
    if v == 0: return "0"
    f, r = factor_small(v, bound)
    s = ("-" if v < 0 else "") + " ".join(f"{p}^{e}" if e != 1 else str(p) for p, e in sorted(f.items()))
    if r != 1: s += f" * [{r}]"
    return s or "1"

def delannoy(N):
    a = [1, 3]
    for n in range(2, N): a.append((3 * (2 * n - 1) * a[n - 1] - (n - 1) * a[n - 2]) // n)
    return a

def series_pow(coeffs_fn, N):
    raise NotImplementedError

def gegenbauer(alpha, x, N):
    """C_k^{(alpha)}(x) = [z^k] (1 - 2xz + z^2)^(-alpha), k < N, exact Fractions."""
    alpha = Fraction(alpha); x = Fraction(x)
    c = [Fraction(1), 2 * alpha * x]
    for k in range(2, N):
        c.append((2 * x * (k + alpha - 1) * c[k - 1] - (k + 2 * alpha - 2) * c[k - 2]) / k)
    return c[:N]

def jacobi(a, b, x, N):
    """P_n^{(a,b)}(x), n < N, exact, by the explicit sum  sum_s C(n+a,n-s) C(n+b,s) ((x-1)/2)^s ((x+1)/2)^(n-s) (a, b nonneg integers)."""
    x = Fraction(x); u = (x - 1) / 2; w = (x + 1) / 2
    return [sum(comb(n + a, n - s) * comb(n + b, s) * u ** s * w ** (n - s) for s in range(n + 1)) for n in range(N)]

def toint(seq):
    return [int(v) if Fraction(v).denominator == 1 else Fraction(v) for v in seq]
