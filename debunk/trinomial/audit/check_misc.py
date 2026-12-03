"""Intermediate claims of Theorem B and the remarks, by machine."""
import sys
sys.path.insert(0, 'debunk/trinomial/audit')
from fractions import Fraction as Fr
from math import comb
from sympy import primerange, legendre_symbol
from check_B import S_mod, red, vp

def lucas_mod(n, A, B, M):
    x0, x1 = 0, 1
    for _ in range(n):
        x0, x1 = x1, (A * x1 - B * x0) % M
    return x0

# (1) the three displayed identities d U_p = h phi(d) for the pairs with rational u, v:
#     h_u = (u|p) u^((p-1)/2) exactly, phi(d)/d = (D|p)
UV = [(1, 1), (Fr(1, 2), Fr(1, 2)), (Fr(1, 3), Fr(1, 3)), (1, 2), (1, 3), (3, 4), (Fr(1, 3), Fr(4, 3)), (Fr(1, 4), Fr(3, 4))]
n = 0
for (u, v) in UV:
    b, c = u + v, u * v
    D = (b - 1) ** 2 - 4 * c
    for p in primerange(5, 500):
        M = p * p
        uu, vv = red(u, M), red(v, M)
        L = legendre_symbol(red(D, p), p)
        hu = legendre_symbol(uu % p, p) * pow(uu, (p - 1) // 2, M) % M
        hv = legendre_symbol(vv % p, p) * pow(vv, (p - 1) // 2, M) % M
        assert hu % p == 1 and hv % p == 1
        assert (lucas_mod(p, vv - uu - 1, uu, M) - L * hu) % M == 0
        assert (lucas_mod(p, uu - vv - 1, vv, M) - L * hv) % M == 0
        assert (lucas_mod(p, uu + vv - 1, uu * vv, M) - L * hu * hv) % M == 0
        assert (hu - 1) * (hv - 1) % M == 0
        n += 1
print(f"(1) d U_p = h phi(d) for the 8 pairs with rational u,v, primes 5..499: {n} cases, all hold mod p^2")

# (2) remark: Theorem A at u=v=1/m against the formula quoted from Z.-W. Sun
n = bad = 0
for m in range(-30, 31):
    if m in (0,):
        continue
    for p in primerange(3, 200):
        if m % p == 0:
            continue
        M = p * p
        lhs = sum(comb(2 * k, k) * pow(m, -k, M) for k in range(p)) % M
        dl = (m * (m - 4)) % p
        L = legendre_symbol(dl, p) if dl else 0
        sun = (L + lucas_mod(p - L, m - 2, 1, M)) % M
        u = pow(m, -1, M)
        A = (lucas_mod(p, -1, u, M) * 2 - lucas_mod(p, 2 * u - 1, u * u, M)) % M
        assert S_mod(p, 2 * u, u * u, M) == lhs
        n += 1
        if not (lhs == sun == A):
            bad += 1
            if bad < 5: print("  mismatch m,p,lhs,sun,thmA:", m, p, lhs, sun, A)
print(f"(2) sum_{{k<p}} C(2k,k)/m^k: direct = Sun's formula = Theorem A at u=v=1/m: {n} cases, mismatches {bad}")

# (3) remark: mod p, S_p == (D|p)  (random b, c)
import random
rng = random.Random(1); n = 0
for p in primerange(3, 300):
    for _ in range(30):
        b, c = rng.randrange(p), rng.randrange(p)
        D = ((b - 1) ** 2 - 4 * c) % p
        L = legendre_symbol(D, p) if D else 0
        assert (S_mod(p, b, c, p * p) - L) % p == 0
        n += 1
print(f"(3) S_p(b,c) == (D|p) mod p for random b,c (including p | D, symbol 0): {n} cases hold")
