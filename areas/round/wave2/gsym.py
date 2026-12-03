"""Symbolic-x version: G_n(x) = det[ t(x+i+j, 2i) ]_{0<=i,j<n},  t(m, p) = [z^p] (1+2z+2z^2)^m = sum_k C(m, p-k) C(p-k, k) 2^(p-k)  (polynomial in m)."""
import sympy as sp, sys
x = sp.symbols('x')
def t(m, p):
    return sp.expand(sum(sp.ff(m, p - k) / sp.factorial(p - k) * sp.binomial(p - k, k) * 2 ** (p - k) for k in range(p // 2 + 1)))
NM = int(sys.argv[1]) if len(sys.argv) > 1 else 6
for n in range(1, NM + 1):
    M = sp.Matrix(n, n, lambda i, j: t(x + i + j, 2 * i))
    d = sp.factor(M.det())
    print(n, d, flush=True)
