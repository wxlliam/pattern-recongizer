"""Standalone check of S7-0006 (no project imports, exact integer/rational arithmetic only).

Claim: for every integer c >= 2 the number beta(c) = 1 - (c-1)(c - sqrt(c^2-1))/2 has Lueroth expansion
2, 2, c_0+1, 2, 2, c_1+1, ...  with c_0 = c, c_{n+1} = 2 c_n^2 - 1;  and sqrt(3)-1 has 2, 3, 2, 2, 8, 2, 2, 98, ...
Lueroth map on (0,1]: digit a = floor(1/x) + 1, then x -> a(a-1)x - (a-1).
A digit is 'certified' when both ends of an exact rational bracket of x give the same digit.

Usage: python areas/constants/check_S7-0006.py [bits=20000] [cmax=12]
"""
import sys
from fractions import Fraction
from math import isqrt

def sqrt_bracket(n, bits):
    s = isqrt(n << (2 * bits))
    return Fraction(s, 1 << bits), Fraction(s + 1, 1 << bits)

def lueroth(lo, hi, cap=400):
    out = []
    while len(out) < cap and lo > 0:
        a, b = (lo.denominator // lo.numerator) + 1, (hi.denominator // hi.numerator) + 1   # floor(1/x)+1
        if a != b:
            break
        out.append(a)
        lo, hi = a * (a - 1) * lo - (a - 1), a * (a - 1) * hi - (a - 1)
    return out

def predicted(c, n):
    out, cn = [], c
    while len(out) < n:
        out += [2, 2, cn + 1]
        cn = 2 * cn * cn - 1
    return out[:n]

bits = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
cmax = int(sys.argv[2]) if len(sys.argv) > 2 else 12
ok = True
for c in range(2, cmax + 1):
    slo, shi = sqrt_bracket(c * c - 1, bits)
    lo = 1 - Fraction(c - 1, 2) * (c - slo)       # increasing in sqrt
    hi = 1 - Fraction(c - 1, 2) * (c - shi)
    got = lueroth(lo, hi)
    good = got == predicted(c, len(got))
    ok &= good and len(got) >= 9
    show = [d if d < 10 ** 12 else f"<{d.bit_length()} bits>" for d in got[:18]]
    print(f"c={c}: {len(got)} certified digits, as predicted: {good};  {show}")
slo, shi = sqrt_bracket(3, bits)
got = lueroth(slo - 1, shi - 1)
pred = [2, 3] + predicted(7, max(0, len(got) - 2))
good = got == pred[:len(got)]
ok &= good
print(f"sqrt(3)-1: {len(got)} certified digits, as predicted (2, 3, then beta(7)): {good};  {[d if d < 10**12 else '<%d bits>' % d.bit_length() for d in got[:17]]}")
print("ALL OK" if ok else "FAILED")
