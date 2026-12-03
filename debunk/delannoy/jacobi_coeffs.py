"""Moments of L in xi = x-1 and the Jacobi (three-term recurrence) coefficients of L, xi*L, (xi+2)*L, xi*(xi+2)*L."""
from fractions import Fraction as Fr
from math import comb
import sys
N = int(sys.argv[1]) if len(sys.argv) > 1 else 12
K = 2 * N + 6
# moments of L in x: from L(T_k) = D(k).  Build via Chebyshev expansions of x^k.
D = [sum(comb(n, k) * comb(n + k, k) for k in range(n + 1)) for n in range(K + 2)]
# x^k = 2^{1-k} sum' C(k,j) T_{k-2j}
def Lx(k):
    s = Fr(0)
    for j in range(0, k // 2 + 1):
        m = k - 2 * j
        c = Fr(comb(k, j), 2 ** (k - 1)) if m > 0 else Fr(comb(k, j), 2 ** k)
        s += c * D[m]
    return s
mx = [Lx(k) for k in range(K + 1)]
# shift to xi = x - 1
mxi = [sum(Fr(comb(k, j) * (-1) ** (k - j)) * mx[j] for j in range(k + 1)) for k in range(K + 1)]
pred = [Fr(comb(k, k // 2)) if k % 2 == 0 else Fr(2 * comb(2 * k, k), 2 ** k) for k in range(K + 1)]
print('moments in xi:', mxi[:10]); print('predicted     :', pred[:10]); assert mxi == pred
def mult(m, poly):  # moments of poly(xi)*L ; poly as coefficient list
    return [sum(c * m[k + i] for i, c in enumerate(poly)) for k in range(len(m) - len(poly) + 1)]
def jacobi(m, n):
    # Chebyshev algorithm (exact): returns a_0..a_{n-1}, b_1..b_{n-1}; sigma[k][l] = <p_k, x^l>
    a = []; b = []
    s_prev = [Fr(0)] * (2 * n + 1); s = m[:2 * n]
    a.append(s[1] / s[0]); b.append(None)
    for k in range(1, n):
        s_new = []
        for l in range(k, 2 * n - k):
            s_new_val = s[l + 1] - a[k - 1] * s[l] - (b[k - 1] * s_prev[l] if k > 1 else 0)
            s_new.append((l, s_new_val))
        t = [Fr(0)] * (2 * n + 1)
        for l, v in s_new: t[l] = v
        if t[k] == 0:
            print('  breakdown at', k); break
        b.append(t[k] / s[k - 1]) if True else None
        a.append(t[k + 1] / t[k] - s[k] / s[k - 1])
        s_prev, s = s, t
    return a, b
for name, poly in [('L (V)', [1]), ('xi L (U)', [0, 1]), ('(xi+2) L (W)', [2, 1]), ('xi(xi+2) L (X)', [0, 2, 1])]:
    m = mult(mxi, poly)
    a, b = jacobi(m, N)
    print(name, 'm0 =', m[0])
    print('  a:', ', '.join(str(v) for v in a))
    print('  b:', ', '.join(str(v) for v in b[1:]))
