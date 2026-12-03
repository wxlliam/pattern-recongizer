"""Check that det[y(2i+j)]_{0<=i,j<n},  y(n) = Cat(floor((n+1)/2)) Cat(floor((n+2)/2))  (A005817), is exactly the product
given by Krattenthaler's Lemma 3 (Advanced Determinant Calculus, 1999):
   det_{1<=i,j<=n} [ (X_i+A_n)(X_i+A_{n-1})...(X_i+A_{j+1}) (X_i+B_j)(X_i+B_{j-1})...(X_i+B_2) ] = prod_{i<j}(X_i-X_j) prod_{2<=i<=j<=n}(B_i-A_j).
Reduction (see proofs/interleaved.md): y(2i+j) = Cat(i+p_j) Cat(i+q_j), p_j = floor((j+1)/2), q_j = floor((j+2)/2),
Cat(i+p) = Cat(i) 4^p (i+1/2)_p/(i+2)_p.  With P = p_{n-1}, Q = q_{n-1}:
   y(2i+j) = [Cat(i)^2 (i+1/2) / ((i+2)_P (i+2)_Q)] * 4^(p_j+q_j) * (product of n-1 linear factors in X_i = i as in the lemma)
with, for t = 1..n-1:  B_{t+1} = 1/2 + ceil(t/2) - [t odd]*0 ... (explicitly below), A_{t+1} = 2 + floor(t/2) ... (explicitly below).
Usage: .venv/bin/python areas/round/check_interleave_lemma.py [NMAX=25]
"""
import sys
from fractions import Fraction as F
from math import comb
import flint

def cat(n): return comb(2 * n, n) // (n + 1)
def y(n): return cat((n + 1) // 2) * cat((n + 2) // 2)
def poch(x, k):
    r = F(1)
    for l in range(k): r *= x + l
    return r

def lemma_product(n):
    p = lambda j: (j + 1) // 2
    q = lambda j: (j + 2) // 2
    P, Q = p(n - 1), q(n - 1)
    # step t: column j0 = t-1 -> t.  If t is odd p increases (from (t-1)/2), if t is even q increases (from t/2).
    A = {}; B = {}
    for t in range(1, n):
        if t % 2:  k = (t - 1) // 2; B[t + 1] = F(1, 2) + k;     A[t + 1] = F(2) + k        # gain (i+1/2+k) from (i+1/2)_p, lose (i+2+k)
        else:      k = t // 2;       B[t + 1] = F(1, 2) + k;     A[t + 1] = F(2) + k        # gain (i+1/2+k) from (i+1/2)_q, lose (i+2+k)
    det = F(1)
    for i in range(n):
        for j in range(i + 1, n): det *= (i - j)
    for i in range(2, n + 1):
        for j in range(i, n + 1): det *= B[i] - A[j]
    for i in range(n):
        det *= F(cat(i)) ** 2 * (F(1, 2) + i) / (poch(F(i + 2), P) * poch(F(i + 2), Q))
    for j in range(n): det *= 4 ** (p(j) + q(j))
    return det

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 25
    for n in range(1, NMAX + 1):
        d = int(flint.fmpz_mat(n, n, [y(2 * i + j) for i in range(n) for j in range(n)]).det())
        lp = lemma_product(n)
        assert d == lp, (n, d, lp)
        if n <= 8: print(n, d)
    print(f"det[y(2i+j)] equals the Lemma-3 product for all n <= {NMAX}")
