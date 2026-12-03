"""Congruence, divisibility and p-adic detectors."""
from __future__ import annotations

from .series import find_period


def primes_upto(n: int) -> list[int]:
    sieve = bytearray([1]) * (n + 1)
    sieve[:2] = b"\0\0"
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(n + 1) if sieve[i]]


def vp(n: int, p: int) -> int | None:
    """p-adic valuation; None for n == 0 (infinite)."""
    if n == 0:
        return None
    v = 0
    while n % p == 0:
        n //= p
        v += 1
    return v


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def periodic_mod(seq: list[int], moduli=range(2, 33), min_repeats: float = 4.0) -> dict[int, int]:
    """For each modulus m, the period of a(n) mod m if one is visible (with preperiod 0)."""
    out = {}
    for m in moduli:
        P = find_period([x % m for x in seq], min_repeats=min_repeats)
        if P is not None:
            out[m] = P
    return out


def always_divisible(seq: list[int], start: int = 0) -> int:
    """gcd of all terms from index `start` on (0 if all are zero)."""
    from math import gcd
    g = 0
    for x in seq[start:]:
        g = gcd(g, x)
    return g


def prime_congruence(f, primes: list[int], max_k: int = 4, targets: dict | None = None) -> dict | None:
    """Test a(p) == T(p) (mod p^k) over a list of primes, for a menu of simple targets T.

    `f(p)` returns the exact integer a(p).  `targets` maps a name to a function
    p -> integer; the default menu is small on purpose (every extra target is one
    more hypothesis to pay for in the surplus-bits accounting).

    Returns the best hit: {"target", "k", "primes_tested", "exceptions"} where the
    congruence holds mod p^k for every tested prime outside `exceptions` (at most
    2 small primes are allowed as exceptions), or None.
    """
    if targets is None:
        targets = {
            "0": lambda p: 0, "1": lambda p: 1, "-1": lambda p: -1, "2": lambda p: 2,
            "(-1|p)": lambda p: legendre(-1, p), "(2|p)": lambda p: legendre(2, p),
            "(-2|p)": lambda p: legendre(-2, p), "(3|p)": lambda p: legendre(3, p),
            "(-3|p)": lambda p: legendre(-3, p), "(5|p)": lambda p: legendre(5, p),
            "p": lambda p: p,
        }
    vals = {p: f(p) for p in primes}
    best = None
    for name, T in targets.items():
        for k in range(max_k, 0, -1):
            bad = [p for p in primes if (vals[p] - T(p)) % p ** k]
            if len(bad) <= 2 and all(p <= 7 for p in bad) and len(primes) - len(bad) >= 8:
                if name == "p" and k == 1:
                    continue  # same as target 0
                cand = {"target": name, "k": k, "primes_tested": len(primes), "exceptions": bad,
                        "menu_size": len(targets) * max_k}
                if best is None or k > best["k"]:
                    best = cand
                break
    return best


def valuation_profile(seq: list[int], p: int, start: int = 1) -> list:
    return [vp(x, p) for x in seq[start:]]
