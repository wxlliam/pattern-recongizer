"""Item 2: closed forms for S_m (from W_n) and X_n of wave 1."""
from w2lib import *
from fractions import Fraction
D = delannoy(140)
N = 30
W = [det(lambda i, j: D[abs(i - j)] + D[i + j + 1], n) for n in range(1, N + 1)]
X = [det(lambda i, j: D[abs(i - j)] - D[i + j + 2], n) for n in range(1, N + 1)]
import math
S = [math.isqrt(abs(W[2 * m])) for m in range(N // 2)]
assert all(S[m] ** 2 == abs(W[2 * m]) for m in range(len(S)))
s = [S[m] // 2 ** (2 * m + 1) for m in range(len(S))]
x = [abs(X[n - 1]) // 4 ** n for n in range(1, N + 1)]
print("s =", s[:8]); print("x =", x[:10])
for v in s[:8]: print("  s:", fstr(v))
for v in x[:10]: print("  x:", fstr(v))
print("s ratios", [Fraction(s[i + 1], s[i]) for i in range(7)])
print("x ratios", [Fraction(x[i + 1], x[i]) for i in range(9)])
