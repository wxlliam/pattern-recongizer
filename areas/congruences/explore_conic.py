"""Test of the conic criterion.  W_n(u,v) = sum_k C(n,k)^2 u^k v^(n-k) = [t^n]((t+u)(t+v))^n = T_n(u+v, uv).
Claim tested: if (u+v-1)^2 = L*u*v with L in {1,2,3} (u,v rational, uv != 0) then for every prime p >= 5
not dividing the numerators/denominators of u, v:
     sum_{n=0}^{p-1} W_n(u,v) == ((L-4) u v | p)   (mod p^2).
Controls: L = 0 (u+v = 1), L = 5, and random rational (u,v).
usage: explore_conic.py PMIN PMAX"""
import sys
from fractions import Fraction as F
sys.path.insert(0, ".")
from hunter.detect import congr

def psum_mod(u, v, p, mod):
    """sum_{n<p} T_n(b,c) mod `mod` (= p^2), b=u+v, c=uv, via (n+1)T_{n+1} = (2n+1) b T_n - n (b^2-4c) T_{n-1}."""
    b = (u + v); c = u * v; d = b * b - 4 * c
    bm = b.numerator * pow(b.denominator, -1, mod) % mod
    dm = d.numerator * pow(d.denominator, -1, mod) % mod
    t0, t1, s = 1, bm, 1 + bm
    for n in range(1, p - 1):
        t0, t1 = t1, ((2 * n + 1) * bm * t1 - n * dm * t0) * pow(n + 1, -1, mod) % mod
        s += t1
    return s % mod

def points(L, ks):
    out = []
    for k in ks:
        k = F(k)
        if L == 1:
            den = k * k + k + 1; u, v = k * k / den, (k + 1) ** 2 / den
        elif L == 3:
            den = k * k - k + 1; u, v = 3 * k * k / den, (k + 1) ** 2 / den
        elif L == 2:
            den = 1 + k * k; u, v = 1 + (1 - k * k) / den, 1 + 2 * k / den
        elif L == 0:
            u, v = k, 1 - k
        elif L == 5:                       # (u+v-1)^2 = 5uv through (0,1): u = k(v-1)
            den = k * k - 3 * k + 1; u, v = 5 * k * k / den if den else F(0), (k + 1) ** 2 / den if den else F(0)
        if u * v != 0:
            assert (u + v - 1) ** 2 == L * u * v, (L, k, u, v)
            out.append((u, v))
    return out

def test(u, v, L, P):
    Dn = (L - 4) * u * v
    D = Dn.numerator * Dn.denominator
    used, fail1, fail2 = 0, None, None
    for p in P:
        if any(x % p == 0 for x in (u.numerator, u.denominator, v.numerator, v.denominator, D)):
            continue
        used += 1
        r = (psum_mod(u, v, p, p * p) - congr.legendre(D, p)) % (p * p)
        if r % p and fail1 is None:
            fail1 = p
        if r and fail2 is None:
            fail2 = p
    return used, fail1, fail2

if __name__ == "__main__":
    pmin, pmax = int(sys.argv[1]), int(sys.argv[2])
    P = [p for p in congr.primes_upto(pmax) if p >= max(pmin, 5)]
    ks = [F(1), F(2), F(3), F(-2), F(-3), F(1, 2), F(1, 3), F(2, 3), F(3, 2), F(-1, 2), F(4), F(5), F(-4), F(3, 4), F(5, 2), F(-5, 3), F(7), F(-7, 2)]
    for L in (1, 2, 3, 0, 5):
        npass = 0
        for (u, v) in points(L, ks):
            used, f1, f2 = test(u, v, L, P)
            npass += f2 is None
            print(f"L={L} u={str(u):>8} v={str(v):>8} primes={used} first_fail_mod_p={f1} first_fail_mod_p2={f2}")
        print(f"== L={L}: {npass} points pass mod p^2 on primes {P[0]}..{P[-1]}")
