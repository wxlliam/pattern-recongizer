"""General base b for S7-0013:  P_b = prod_{n>=0} y_n/(y_n+b),  y_n = b^(2^n);  E_b = sum_{m>=0} 1/prod_{n<=m}(y_n+b).
Identity (proved in proofs/S7-0013.md, addendum):  P_b = (b-1) E_b.   Exact check by rational brackets, and census of the
bases whose Engel expansion (digit ceil(1/x), x -> a x - 1) ends in y_n + b.
Usage: python areas/constants/probe_base_b.py [bmax=130]"""
import sys
from fractions import Fraction
def engel(lo, hi, cap=60):
    out = []
    while len(out) < cap and lo > 0:
        a, b = -(-lo.denominator // lo.numerator), -(-hi.denominator // hi.numerator)
        if a != b: break
        out.append(a); lo, hi = a * lo - 1, a * hi - 1
    return out
bmax = int(sys.argv[1]) if len(sys.argv) > 1 else 130
sparse, ident = [], True
for b in range(2, bmax + 1):
    N = 10 if b < 20 else 9
    ys = [b ** (2 ** n) for n in range(N + 1)]
    P = Fraction(1); E = Fraction(0); D = 1
    for y in ys[:-1]:
        P *= Fraction(y, y + b); D *= y + b; E += Fraction(1, D)
    Plo, Phi = P * (1 - Fraction(2 * b, ys[-1])), P            # tail product in (1 - 2b/y_N, 1)
    Elo, Ehi = E, E + Fraction(2, D * ys[-1])                   # tail sum < 2/(D y_N)
    ok = Plo <= (b - 1) * Ehi and (b - 1) * Elo <= Phi         # brackets of P and (b-1)E overlap
    width = max(Phi - Plo, (b - 1) * (Ehi - Elo))
    ident &= ok
    e = engel(Plo, Phi)
    k = sum(1 for x in e if x - b in ys)
    if b <= 12 or k >= 4:
        print(f"b={b}: P = (b-1)E consistent: {ok} (bracket width < 2^-{-(width.numerator.bit_length() - width.denominator.bit_length()) - 1});",
              f"{len(e)} Engel digits, {k} of the form y_n+b:", [x if x < 10 ** 13 else f'<{x.bit_length()} bits>' for x in e[:8]])
    if k >= 4: sparse.append(b)
print("identity consistent for all b:", ident, "| bases with Engel digits eventually y_n + b:", sparse)
