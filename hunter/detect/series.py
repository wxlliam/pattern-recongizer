"""Detectors that work on generating functions and on the size of numbers."""
from __future__ import annotations

import math
from functools import lru_cache

import flint


@lru_cache(maxsize=None)
def _divisors(n: int) -> tuple[int, ...]:
    return tuple(d for d in range(1, n + 1) if n % d == 0)


@lru_cache(maxsize=None)
def mobius(n: int) -> int:
    res, p, m = 1, 2, n
    while p * p <= m:
        if m % p == 0:
            m //= p
            if m % p == 0:
                return 0
            res = -res
        p += 1
    return -res if m > 1 else res


def euler_exponents(c: list[int]) -> list | None:
    """Given c[0]=1, c[1..N], return a[1..N] with  sum c_n q^n = prod_{n>=1} (1-q^n)^(-a_n).

    Exact.  Returns None if c[0] != 1.  Entries are ints when integral, else Fractions
    are avoided: a non-integral exponent is returned as None at that position.
    Uses  n*c_n = sum_{k=1..n} b_k c_{n-k},  b_k = sum_{d|k} d*a_d.
    """
    if not c or c[0] != 1:
        return None
    N = len(c) - 1
    b = [0] * (N + 1)
    for n in range(1, N + 1):
        b[n] = n * c[n] - sum(b[k] * c[n - k] for k in range(1, n))
    a: list = [None] * (N + 1)
    for n in range(1, N + 1):
        s = sum(mobius(n // d) * b[d] for d in _divisors(n))
        a[n] = s // n if s % n == 0 else None
    return a[1:]


def product_from_exponents(a: list[int], N: int) -> list[int]:
    """Inverse of euler_exponents: coefficients of prod (1-q^n)^(-a_n) up to q^N."""
    b = [0] * (N + 1)
    for d, ad in enumerate(a, 1):
        if d > N:
            break
        for k in range(d, N + 1, d):
            b[k] += d * ad
    c = [1] + [0] * N
    for n in range(1, N + 1):
        s = sum(b[k] * c[n - k] for k in range(1, n + 1))
        assert s % n == 0
        c[n] = s // n
    return c


def find_period(a: list, max_period: int | None = None, min_repeats: float = 3.0,
                preperiod: int = 0) -> int | None:
    """Smallest P such that a[i+P] == a[i] for all i >= preperiod, with the data
    covering at least `min_repeats` full periods.  None if there is no such P."""
    body = a[preperiod:]
    n = len(body)
    if any(x is None for x in body):
        return None
    top = int(n / min_repeats) if max_period is None else min(max_period, int(n / min_repeats))
    for P in range(1, top + 1):
        if all(body[i] == body[i + P] for i in range(n - P)):
            return P
    return None


def periodic_product(c: list[int], min_repeats: float = 3.0, max_abs: int = 4) -> dict | None:
    """Is the series a product prod (1-q^n)^(-a_n) with small periodic exponents?

    This is the Rogers-Ramanujan-style detector: a hit means the series is an
    infinite product over residue classes modulo P.
    """
    a = euler_exponents(c)
    if a is None or any(x is None for x in a):
        return None
    P = find_period(a, min_repeats=min_repeats)
    if P is None or max(abs(x) for x in a[:P]) > max_abs:
        return None
    if all(x == 0 for x in a):
        return None
    return {"modulus": P, "exponents": a[:P],            # exponents[i] is for parts == i+1 mod P
            "residues": {(i + 1) % P or P: a[i] for i in range(P) if a[i]},
            "check_terms": len(a) - P}


# ---------------------------------------------------------------- size of numbers

def smooth_part(n: int, bound: int = 10_000) -> tuple[dict[int, int], int]:
    """Trial-divide |n| by primes <= bound.  Returns (factorisation, unfactored cofactor)."""
    n = abs(int(n))
    if n == 0:
        return {}, 0
    f = flint.fmpz(n).factor_smooth(bits=max(15, bound.bit_length() + 1)) if n > 1 else []
    fac, cof = {}, 1
    for p, e in f:
        p = int(p)
        if p <= bound:
            fac[p] = fac.get(p, 0) + int(e)
        else:
            cof *= p ** int(e)
    return fac, cof


def roundness(n: int, bound: int = 10_000) -> dict:
    """How 'round' is n?  Reports the largest prime factor found and the surprise in bits.

    surprise_bits estimates -log2 P(random integer of this size has no prime
    factor above its largest prime), via the Dickman heuristic u^-u.
    """
    fac, cof = smooth_part(n, bound)
    size = max(abs(int(n)), 2)
    if cof != 1 or not fac:
        return {"round": False, "factors": fac, "cofactor": cof, "surprise_bits": 0.0}
    lp = max(fac)
    u = math.log(size) / math.log(max(lp, 2))
    bits = u * math.log2(u) if u > 1 else 0.0
    return {"round": True, "factors": fac, "largest_prime": lp, "cofactor": 1, "surprise_bits": bits}
