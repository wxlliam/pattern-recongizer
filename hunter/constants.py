"""Exact tools for constants.

Floating point is exploration only.  Evidence about a constant comes from one of:
  * certified continued-fraction partial quotients, derived from two rationals
    that bracket the constant (exact arithmetic), or
  * rigorous ball arithmetic (python-flint `arb`), with the digit count stated.
"""
from __future__ import annotations

from fractions import Fraction


def cf_of_fraction(x: Fraction, max_terms: int = 10**9) -> list[int]:
    out = []
    p, q = x.numerator, x.denominator
    while q and len(out) < max_terms:
        a = p // q
        out.append(a)
        p, q = q, p - a * q
    return out


def certified_cf(lo: Fraction, hi: Fraction) -> list[int]:
    """Partial quotients shared by every real number in [lo, hi].

    If lo <= x <= hi then the continued fraction of x starts with the returned
    list.  (The common prefix of the two expansions, minus the last shared term,
    which can differ by the 1-ambiguity at the end of a finite expansion.)
    """
    a, b = cf_of_fraction(lo), cf_of_fraction(hi)
    k = 0
    while k < min(len(a), len(b)) and a[k] == b[k]:
        k += 1
    return a[:max(k - 1, 0)]


def engel_expansion(lo: Fraction, hi: Fraction, max_terms: int = 200) -> list[int]:
    """Engel expansion x = 1/a1 + 1/(a1 a2) + ... certified for all x in [lo, hi], x in (0,1]."""
    out = []
    while len(out) < max_terms and lo > 0:
        a_lo, a_hi = -(-1 // lo), -(-1 // hi)      # ceil(1/lo), ceil(1/hi)
        if a_lo != a_hi:
            break
        a = a_lo
        out.append(int(a))
        lo, hi = lo * a - 1, hi * a - 1
        if lo <= 0 or hi <= 0:
            break
    return out[:-1] if out else out


def pcf_convergents(a, b, n: int) -> tuple[Fraction, Fraction]:
    """Last two convergents of the polynomial continued fraction
        a(0) + b(1)/(a(1) + b(2)/(a(2) + ...))   after n steps.  Exact."""
    p0, q0, p1, q1 = 1, 0, a(0), 1
    for k in range(1, n + 1):
        p0, q0, p1, q1 = p1, q1, a(k) * p1 + b(k) * p0, a(k) * q1 + b(k) * q0
    return Fraction(p0, q0) if q0 else Fraction(p1, q1), Fraction(p1, q1)


def pslq_explore(x, basis: dict, dps: int = 60, maxcoeff: int = 1000):
    """EXPLORATION ONLY.  Integer relation between x and named constants (mpmath floats)."""
    import mpmath as mp
    with mp.workdps(dps):
        names = list(basis)
        vec = [mp.mpf(x)] + [mp.mpf(basis[n]) for n in names]
        rel = mp.pslq(vec, maxcoeff=maxcoeff, maxsteps=20000)
    return None if rel is None else dict(zip(["x"] + names, rel))
