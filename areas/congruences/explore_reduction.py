"""Numerical test (exact rationals) of a Sun-type polynomial congruence that would explain the v = 1 case:
   sum_{n=0}^{p-1} sum_k C(n,k)^2 x^k  ==  p * sum_{k=0}^{p-1} x^k / ((2k+1) C(2k,k))   (mod p^2),  any integer x.
Both sides are p-adic integers; compared modulo p^2 for p < 80 and x in -6..7."""
from fractions import Fraction as F
from math import comb
P = [5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79]
bad = []
for p in P:
    for x in range(-6, 8):
        lhs = sum(sum(comb(n, k) ** 2 * x ** k for k in range(n + 1)) for n in range(p))
        rhs = sum(F(p * x ** k, (2 * k + 1) * comb(2 * k, k)) for k in range(p))
        diff = F(lhs) - rhs
        if diff.denominator % p == 0 or diff.numerator % (p * p):
            bad.append((p, x))
print("failures (p,x):", bad[:10], "of", len(P) * 14)
