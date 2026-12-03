"""Exact expansions of constants from rational brackets, and detectors on the term sequences.

Every expansion takes lo <= x <= hi (gmpy2.mpq) and returns only the terms that are the
same for every real number in [lo, hi] (the last shared term is dropped, because the two
endpoint expansions can agree on a term by accident of where the interval ends).
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import gmpy2
from gmpy2 import mpq, mpz

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

# ------------------------------------------------------------------ expansions


def cf_rational(x, max_terms=10**9):
    p, q = mpz(x.numerator), mpz(x.denominator)
    out = []
    while q and len(out) < max_terms:
        a, r = gmpy2.f_divmod(p, q)
        out.append(int(a))
        p, q = q, r
    return out


def cf(lo, hi, max_terms=2000):
    """Certified simple continued fraction [a0; a1, a2, ...] (same rule as hunter.constants.certified_cf)."""
    a, b = cf_rational(lo, max_terms + 2), cf_rational(hi, max_terms + 2)
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]:
        k += 1
    return a[:max(k - 1, 0)][:max_terms]


def _iterate(lo, hi, digit, step, max_terms):
    out = []
    while len(out) < max_terms:
        if lo > hi:
            lo, hi = hi, lo
        if lo <= 0:
            break
        a, b = digit(lo), digit(hi)
        if a != b:
            break
        out.append(int(a))
        lo, hi = step(lo, a), step(hi, a)
        if lo == 0 or hi == 0:
            break
    return out[:-1]


def _ceil_inv(x):   # ceil(1/x), x > 0
    return -((-x.denominator) // x.numerator)


def _floor_inv(x):  # floor(1/x)
    return x.denominator // x.numerator


def engel(lo, hi, max_terms=400):
    """x = 1/a1 + 1/(a1 a2) + ...,  0 < x <= 1;  a = ceil(1/x), x -> a x - 1."""
    return _iterate(lo, hi, _ceil_inv, lambda x, a: x * a - 1, max_terms)


def pierce(lo, hi, max_terms=400):
    """x = 1/a1 - 1/(a1 a2) + 1/(a1 a2 a3) - ...,  0 < x < 1;  a = floor(1/x), x -> 1 - a x."""
    return _iterate(lo, hi, _floor_inv, lambda x, a: 1 - x * a, max_terms)


def sylvester(lo, hi, max_terms=60):
    """Greedy Egyptian fraction x = 1/a1 + 1/a2 + ...;  a = ceil(1/x), x -> x - 1/a."""
    return _iterate(lo, hi, _ceil_inv, lambda x, a: x - mpq(1, a), max_terms)


def alt_sylvester(lo, hi, max_terms=60):
    """x = 1/a1 - 1/a2 + 1/a3 - ...;  a = floor(1/x), x -> 1/a - x."""
    return _iterate(lo, hi, _floor_inv, lambda x, a: mpq(1, a) - x, max_terms)


def lueroth(lo, hi, max_terms=400):
    """x = 1/a1 + 1/(a1(a1-1)a2) + ...;  a = floor(1/x)+1 >= 2, x -> a(a-1)x - (a-1)."""
    return _iterate(lo, hi, lambda x: _floor_inv(x) + 1, lambda x, a: x * a * (a - 1) - (a - 1), max_terms)


def cantor_product(lo, hi, max_terms=60):
    """x = prod (1 + 1/a_n), x > 1;  a = floor(1/(x-1)) + 1, x -> x / (1 + 1/a)."""
    if lo <= 1:
        return []
    out = []
    while len(out) < max_terms:
        if lo <= 1 or hi <= 1:
            break
        a, b = _floor_inv(lo - 1) + 1, _floor_inv(hi - 1) + 1
        if a != b:
            break
        out.append(int(a))
        f = mpq(a, a + 1)
        lo, hi = lo * f, hi * f
    return out[:-1]


def frac_bracket(lo, hi):
    """Shift an interval into (0,1) by subtracting floor; None if it straddles an integer."""
    f = gmpy2.floor(lo)
    f = mpz(f)
    if hi >= f + 1 or lo <= f:
        return None
    return lo - f, hi - f


def all_expansions(lo, hi):
    lo, hi = mpq(lo), mpq(hi)
    out = {"cf": cf(lo, hi)}
    fb = frac_bracket(lo, hi)
    if fb:
        l, h = fb
        out["engel"] = engel(l, h)
        out["pierce"] = pierce(l, h)
        out["sylv"] = sylvester(l, h)
        out["altsylv"] = alt_sylvester(l, h)
        out["lueroth"] = lueroth(l, h)
        out["cantor"] = cantor_product(l + 1, h + 1)
    return out


# ------------------------------------------------------------------ brackets

def _ratio_ok(prev, t):
    return (len(prev) >= 3 and abs(t) * 4 <= abs(prev[-1]) * 3 and abs(prev[-1]) * 4 <= abs(prev[-2]) * 3
            and abs(prev[-2]) * 4 <= abs(prev[-3]) * 3)


def series_bracket(term, bits, n0=0, max_terms=200000):
    """Bracket for sum_{n>=n0} term(n).  term(n) exact rationals with |term(n+1)| <= (3/4)|term(n)| for all
    n >= the cut (caller's responsibility; the last three ratios are checked), so |tail| <= 4|first omitted term|.
    Partial sums are accumulated in fixed point with W = bits+64 fractional bits, rounding each term down for the
    lower end and up for the upper end, so the result is a rigorous bracket."""
    W = bits + 64
    one = mpz(1) << W
    lo = hi = mpz(0)
    prev = []
    n = n0
    eps = mpq(1, mpz(1) << bits)
    while True:
        t = mpq(term(n))
        if abs(t) < eps and _ratio_ok(prev, t):
            tt = 4 * abs(t)
            return mpq(lo, one) - tt, mpq(hi, one) + tt
        num = t.numerator * one
        lo += gmpy2.f_div(num, t.denominator)
        hi += gmpy2.c_div(num, t.denominator)
        prev = (prev + [t])[-3:]
        n += 1
        if n - n0 > max_terms:
            raise RuntimeError("too many terms")


def product_bracket(term, bits, n0=0, sign=1, max_terms=200000):
    """Bracket for prod_{n>=n0} (1 + sign*term(n)), 0 < term(n) < 1 rational, ratio <= 3/4 from the cut on,
    cut where term < 2^-bits.  Tail product lies in [1, exp(4t)] subset [1, 1+8t] for sign=+1 and in
    [1-4t, 1] for sign=-1 (t = first omitted term).  Fixed-point accumulation with directed rounding."""
    W = bits + 64
    one = mpz(1) << W
    lo = hi = one
    prev = []
    n = n0
    eps = mpq(1, mpz(1) << bits)
    while True:
        t = mpq(term(n))
        assert 0 < t < 1 or (sign > 0 and t > 0)
        if t < eps and _ratio_ok(prev, t):
            l, h = mpq(lo, one), mpq(hi, one)
            return (l, h * (1 + 8 * t)) if sign > 0 else (l * (1 - 4 * t), h)
        f = 1 + sign * t
        lo = gmpy2.f_div(lo * f.numerator, f.denominator)
        hi = gmpy2.c_div(hi * f.numerator, f.denominator)
        prev = (prev + [t])[-3:]
        n += 1
        if n - n0 > max_terms:
            raise RuntimeError("too many terms")


def arb_bracket(fn, bits):
    """Rigorous rational bracket of a real constant computed with python-flint arb balls."""
    import flint
    old = flint.ctx.prec
    flint.ctx.prec = bits + 64
    try:
        x = fn(flint)
        m, e = x.mid().man_exp()
        rm, re_ = x.rad().man_exp()
        mid = mpq(int(m)) * (mpq(2) ** int(e))
        rad = mpq(int(rm)) * (mpq(2) ** int(re_))
        return mid - rad, mid + rad
    finally:
        flint.ctx.prec = old


# ------------------------------------------------------------------ integer sequences used in the zoo

_fibc = {}


def fib(n):
    return int(gmpy2.fib(n))


def luc(n):
    return int(gmpy2.lucas(n))


def lucas_seq(P, Q, n):
    """(U_n, V_n) for x^2 - P x + Q."""
    u0, u1, v0, v1 = 0, 1, 2, P
    # simple binary via matrix power
    def mul(A, B):
        return (A[0] * B[0] + A[1] * B[2], A[0] * B[1] + A[1] * B[3], A[2] * B[0] + A[3] * B[2], A[2] * B[1] + A[3] * B[3])
    R, M, k = (1, 0, 0, 1), (P, -Q, 1, 0), n
    while k:
        if k & 1:
            R = mul(R, M)
        M = mul(M, M)
        k >>= 1
    # [U_{n+1}; U_n] = M^n [1; 0]
    U = R[2]
    U1 = R[0]
    V = 2 * U1 - P * U
    return int(U), int(V)


def pell(n):
    return lucas_seq(2, -1, n)[0]


def pellq(n):
    return lucas_seq(2, -1, n)[1]


# ------------------------------------------------------------------ detectors

def _solve_fit(rows, rhs, margin):
    """Exact least-unknowns fit: rows (list of lists of ints), rhs ints.  Uses the first len(unknowns)
    independent equations, verifies all.  Returns Fractions or None."""
    import flint
    k = len(rows[0])
    if len(rows) < k + margin:
        return None
    A = flint.fmpq_mat(k, k, [x for r in rows[:k] for x in r])
    b = flint.fmpq_mat(k, 1, rhs[:k])
    try:
        x = A.solve(b)
    except ZeroDivisionError:
        return None
    c = [Fraction(int(v.p), int(v.q)) for v in x.entries()]
    for r, y in zip(rows, rhs):
        if sum(ci * ri for ci, ri in zip(c, r)) != y:
            return None
    return c


def nonlinear(s, margin=3):
    """Polynomial recurrences among consecutive terms.  Returns list of (name, coeffs)."""
    out = []
    n = len(s)
    if n < 6 or len(set(s)) < 5:
        return out
    forms = {
        "a(n+1) = c0 + c1 a(n) + c2 a(n)^2": (lambda i: [1, s[i], s[i] ** 2], lambda i: s[i + 1], 0),
        "a(n+1) = c0 + c1 a(n) + c2 a(n)^2 + c3 a(n)^3": (lambda i: [1, s[i], s[i] ** 2, s[i] ** 3], lambda i: s[i + 1], 0),
        "a(n+1) = c0 + c1 a(n) + c2 a(n-1) + c3 a(n)a(n-1)": (lambda i: [1, s[i], s[i - 1], s[i] * s[i - 1]], lambda i: s[i + 1], 1),
        "a(n+1) = c0 + c1 a(n) + c2 a(n-1) + c3 a(n)a(n-1) + c4 a(n)^2 + c5 a(n-1)^2":
            (lambda i: [1, s[i], s[i - 1], s[i] * s[i - 1], s[i] ** 2, s[i - 1] ** 2], lambda i: s[i + 1], 1),
        "a(n+1) a(n-1) = c0 + c1 a(n) + c2 a(n)^2 + c3 a(n)^3": (lambda i: [1, s[i], s[i] ** 2, s[i] ** 3], lambda i: s[i + 1] * s[i - 1], 1),
        "a(n+1) = c0 + c1 a(n) + c2 a(n)^2/a(n-1) [times a(n-1)]":
            (lambda i: [s[i - 1], s[i] * s[i - 1], s[i] ** 2], lambda i: s[i + 1] * s[i - 1], 1),
        "a(n+2) = c0 + c1 a(n+1) + c2 a(n) + c3 a(n+1)a(n) + c4 a(n+1)^2 a(n) [a(n-1) involved]":
            (lambda i: [1, s[i], s[i - 1], s[i] * s[i - 1], s[i] ** 2 * s[i - 1], s[i] * s[i - 1] ** 2], lambda i: s[i + 1], 1),
    }
    for name, (row, rhs, start) in forms.items():
        idx = list(range(start, n - 1))
        c = _solve_fit([row(i) for i in idx], [rhs(i) for i in idx], margin)
        if c is not None:
            out.append((name, c, len(idx) - len(c)))
            if len(out) >= 2:
                break
    return out


def palindrome_info(s):
    """Longest mirror-symmetric block allowing a central core of up to 4 unconstrained terms
    (folded continued fractions are w, core, reverse(w) with a perturbed core).
    Returns (start, length) of the block including the core."""
    n = len(s)
    best = (0, 0)
    for l0 in range(n):
        for gap in range(0, 6):
            l, r = l0, l0 + gap + 1
            if r >= n:
                break
            while l >= 0 and r < n and s[l] == s[r]:
                l -= 1
                r += 1
            if r - l - 1 > best[1] and (l0 - l) >= 4:
                best = (l + 1, r - l - 1)
    return best


def is_perfect_power(x):
    return x > 1 and gmpy2.is_power(mpz(x))


def progression_fits(s, max_mod=6, skip=(0, 1, 2)):
    """Quasi-polynomial (Hurwitz-type) structure: every residue class mod m of s[k:] is a polynomial of
    degree <= 3 with at least 5 zero differences.  Returns (skip, m, degrees) for the smallest m."""
    from hunter.detect import recur
    for k in skip:
        t = s[k:k + 150]
        for m in range(1, max_mod + 1):
            degs = []
            for r in range(m):
                sub = t[r::m]
                p = recur.polynomial(sub, margin=5) if len(sub) >= 9 else None
                if p is None or p["degree"] > 3:
                    degs = None
                    break
                degs.append(p["degree"])
            if degs:
                return k, m, degs
    return None


def detect_all(s):
    """Run every detector on an integer term sequence; return dict of flags (empty = nothing)."""
    from hunter.detect import recur
    flags = {}
    if len(s) < 8:
        return flags
    qp = progression_fits(s)
    if qp:
        flags["quasipoly"] = qp
        return flags
    for k in (0, 1, 2):
        t = s[k:k + 120]
        if len(t) >= 14 and len(set(t)) >= 5:
            c = recur.cfinite(t, margin=6)
            if c and c["order"] <= 6:
                flags["cfinite"] = (k, c["order"], [str(x) for x in c["coeffs"]])
                break
            h = recur.hypergeometric(t, max_degree=3, margin=6)
            if h:
                flags["hypergeometric"] = (k, h["polys"])
                break
    for k in (0, 1, 2, 3):
        nl = nonlinear(s[k:])
        if nl:
            flags["nonlinear"] = (k, [(nm, [str(x) for x in c], chk) for nm, c, chk in nl])
            break
    st, ln = palindrome_info(s[:600])
    if ln >= 9 and ln >= 0.4 * min(len(s), 600) and len(set(s[st:st + ln])) >= 3:
        flags["palindrome"] = (st, ln, len(s))
    big = [x for x in s[1:] if x > 50]
    if len(big) >= 5 and len(big) <= 0.5 * len(s):
        if all(is_perfect_power(x) for x in big):
            flags["big_terms_perfect_powers"] = len(big)
        nl = nonlinear(big, margin=2)
        if nl:
            flags["big_terms_nonlinear"] = [(nm, [str(x) for x in c], chk) for nm, c, chk in nl]
    if len(s) >= 8 and len(set(s)) >= 5 and all(is_perfect_power(x) for x in s[2:]):
        flags["all_perfect_powers"] = True
    return flags
