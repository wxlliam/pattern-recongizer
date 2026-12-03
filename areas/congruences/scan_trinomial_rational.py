"""Scan rational (b,c) = (B/m, C/m^2): does sum_{n<p} T_n(b,c) == (((b-1)^2-4c)|p) mod p^2 for all primes
5 <= p <= PMAX not dividing m, C, or the numerator of (b-1)^2-4c?   T_n(b,c) = [t^n](t^2+bt+c)^n.
usage: scan_trinomial_rational.py PMAX BMAX CMAX MMAX"""
import sys
from fractions import Fraction as F
from math import gcd
sys.path.insert(0, ".")
from hunter.detect import congr

def psum_mod(b, c, p, mod):
    d = b * b - 4 * c
    bm = b.numerator * pow(b.denominator, -1, mod) % mod
    dm = d.numerator * pow(d.denominator, -1, mod) % mod
    t0, t1, s = 1, bm, 1 + bm
    for n in range(1, p - 1):
        t0, t1 = t1, ((2 * n + 1) * bm * t1 - n * dm * t0) * pow(n + 1, -1, mod) % mod
        s += t1
    return s % mod

def holds(b, c, P, need=8):
    D = (b - 1) ** 2 - 4 * c
    if D == 0 or c == 0:
        return None
    Dn = D.numerator * D.denominator
    used = 0
    for p in P:
        if any(x % p == 0 for x in (b.denominator, c.denominator, c.numerator, Dn)):
            continue
        used += 1
        if (psum_mod(b, c, p, p * p) - congr.legendre(Dn, p)) % (p * p):
            return False
    return used >= need

if __name__ == "__main__":
    PMAX, BMAX, CMAX, MMAX = map(int, sys.argv[1:5])
    P = [p for p in congr.primes_upto(PMAX) if p >= 5]
    seen, good, tried = set(), [], 0
    for m in range(1, MMAX + 1):
        for B in range(-BMAX, BMAX + 1):
            for C in range(-CMAX, CMAX + 1):
                b, c = F(B, m), F(C, m * m)
                if (b, c) in seen:
                    continue
                seen.add((b, c)); tried += 1
                if holds(b, c, P):
                    good.append((b, c))
    print("tried", tried, "rational pairs (b,c); primes 5..%d" % P[-1])
    for b, c in good:
        s2 = b * b - 4 * c
        print(f"b={b} c={c}  b^2-4c={s2}  (b-1)^2-4c={(b-1)**2-4*c}  (b-1)^2/c={(b-1)**2/c}")
