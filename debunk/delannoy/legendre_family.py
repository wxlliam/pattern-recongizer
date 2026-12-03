"""Sibling test: replace D(k)=P_k(3) by Legendre P_k(x), symbolic x. Do the four determinants factor?"""
import sys
from flint import fmpq_poly, fmpq_mat, fmpq
import sympy as sp
x = sp.symbols('x')
N = int(sys.argv[1])
P = [sp.Integer(1), x]
for n in range(2, 2 * N + 4):
    P.append(sp.expand(((2 * n - 1) * x * P[n - 1] - (n - 1) * P[n - 2]) / n))
def entry(kind, i, j):
    a = P[abs(i - j)]
    return {'T': a, 'U': a - P[i + j + 1], 'V': a + P[i + j], 'W': a + P[i + j + 1], 'X': a - P[i + j + 2]}[kind]
for n in range(1, N + 1):
    for kind in 'TUVWX':
        M = sp.Matrix(n, n, lambda i, j: entry(kind, i, j))
        d = sp.factor(M.det(method='berkowitz'))
        print(n, kind, d)
