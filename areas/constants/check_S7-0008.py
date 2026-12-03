"""Standalone check of S7-0008 (no project imports, exact rational arithmetic only).

Claim: c >= 3 integer, x_0 = c, x_{n+1} = x_n^2 - 1, S = sum_{n>=0} (-1)^n / x_n.  The Pierce expansion of S
(digit p = floor(1/x), then x -> 1 - p x;  S = 1/p1 - 1/(p1 p2) + 1/(p1 p2 p3) - ...) is
    c+1,  c^2,  (c+1)(c-1)^2,  then (x_{k-2}/x_{k-4})^2 for the k-th digit (k = 1 is the first), k >= 4
(for c = 3: 4, 9, 16, 21^2, 496^2, ...: all squares).  Also shows the refuted guess S7-0009 (c = 4: third digit 45; c = 2: generic).
Bracket: consecutive partial sums of an alternating series with decreasing terms.

Usage: python areas/constants/check_S7-0008.py [N=13 terms of the series] [cmax=12]
"""
import sys
from fractions import Fraction
from math import isqrt

def orbit(c, n):
    xs = [c]
    while len(xs) < n:
        xs.append(xs[-1] ** 2 - 1)
    return xs

def bracket(c, N):
    xs = orbit(c, N + 2)
    s = sum(Fraction((-1) ** n, xs[n]) for n in range(N))
    t = s + Fraction((-1) ** N, xs[N])
    return (min(s, t), max(s, t)), xs

def pierce(lo, hi, cap=400):
    out = []
    while len(out) < cap and lo > 0:
        a, b = lo.denominator // lo.numerator, hi.denominator // hi.numerator
        if a != b:
            break
        out.append(a)
        lo, hi = 1 - a * hi, 1 - a * lo
    return out

N = int(sys.argv[1]) if len(sys.argv) > 1 else 13
cmax = int(sys.argv[2]) if len(sys.argv) > 2 else 12
ok = True
for c in range(2, cmax + 1):
    (lo, hi), xs = bracket(c, N)
    got = pierce(lo, hi)
    pred = [c + 1, c * c, (c + 1) * (c - 1) ** 2] + [(xs[k - 2] // xs[k - 4]) ** 2 for k in range(4, N + 2)]
    good = got == pred[:len(got)]
    squares = sum(1 for d in got if isqrt(d) ** 2 == d)
    show = [d if d < 10 ** 12 else f"<{d.bit_length()} bits>" for d in got[:8]]
    if c == 2:
        print(f"c=2 (outside the claim): {len(got)} certified digits, {squares} squares; {show}")
        continue
    ok &= good and len(got) >= 8
    print(f"c={c}: {len(got)} certified digits, as predicted: {good}; perfect squares among them: {squares}; {show}")
print("ALL OK" if ok else "FAILED")
