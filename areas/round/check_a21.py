"""Standalone check: determinants det[a(2i+j)]_{0<=i,j<n} for two "quarter-plane walk" sequences are explicit products.

 w(n) = C(n, floor(n/2)) * C(n+1, floor((n+1)/2))            = 1, 2, 6, 18, 60, 200, 700, ...   (OEIS A005566)
 y(n) = Cat(floor((n+1)/2)) * Cat(ceil((n+1)/2))             = 1, 1, 2, 4, 10, 25, 70, 196, ... (OEIS A005817)
 Claim, with d(n) the n x n determinant and Q(n) = d(n+2) d(n) / d(n+1)^2  (n >= 1):
 (A) a = w, matrix [w(2i+j)]:    d = 1, 6, 120, 5040, 1693440, ...
       n = 2m+1:  Q = 16 (2m+1)(2m+3)(4m+3)(4m+5) / (27 (m+1)(3m+2)(3m+4))
       n = 2m:    Q = 8 (2m+1)(4m+1)(4m+3) / ((3m+1)^2 (3m+2)^2)
 (B) a = w, matrix [w(2i+j+1)]:  d = 2, 12, 200, 23520, ...
       n = 2m+1:  Q = 16 (4m+5)^2 / (9 (m+1)(3m+4)^2)
       n = 2m:    Q = 8 (2m+1)^3 (4m+3)^2 / (3 (3m+1)(3m+2)^3)
 (C) a = y, matrix [y(2i+j)]:    d = 1, 2, 10, 140, 8400, 1155000, ...
       n = 2m+1:  Q = 16 (m+2)(2m+3)(2m+5)(4m+3)(4m+5) / (9 (3m+4)^3 (3m+5))
       n = 2m:    Q = 8 (2m+1)(4m+1)(4m+3) / (3 (m+1)^2 (3m+2)^2)
 Usage: .venv/bin/python areas/round/check_a21.py [NMAX=60]
"""
import sys, time
from fractions import Fraction as F
from math import comb
import flint

def w(n): return comb(n, n // 2) * comb(n + 1, (n + 1) // 2)
def cat(n): return comb(2 * n, n) // (n + 1)
def y(n): return cat((n + 1) // 2) * cat((n + 2) // 2)

QA = (lambda m: F(16 * (2*m+1) * (2*m+3) * (4*m+3) * (4*m+5), 27 * (m+1) * (3*m+2) * (3*m+4)),
      lambda m: F(8 * (2*m+1) * (4*m+1) * (4*m+3), (3*m+1)**2 * (3*m+2)**2))
QB = (lambda m: F(16 * (4*m+5)**2, 9 * (m+1) * (3*m+4)**2),
      lambda m: F(8 * (2*m+1)**3 * (4*m+3)**2, 3 * (3*m+1) * (3*m+2)**3))
QC = (lambda m: F(16 * (m+2) * (2*m+3) * (2*m+5) * (4*m+3) * (4*m+5), 9 * (3*m+4)**3 * (3*m+5)),
      lambda m: F(8 * (2*m+1) * (4*m+1) * (4*m+3), 3 * (m+1)**2 * (3*m+2)**2))

def run(name, a, r, Q, NMAX):
    d = [int(flint.fmpz_mat(n, n, [a(2 * i + j + r) for i in range(n) for j in range(n)]).det()) for n in range(1, NMAX + 1)]
    for n in range(1, NMAX - 1):
        q = F(d[n + 1] * d[n - 1], d[n] ** 2)
        want = Q[0]((n - 1) // 2) if n % 2 else Q[1](n // 2)
        assert q == want, (name, "fails at n =", n)
    print(name, d[:8], f"... product recurrence verified for n <= {NMAX - 2}")
    return d

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    assert [w(n) for n in range(7)] == [1, 2, 6, 18, 60, 200, 700] and [y(n) for n in range(8)] == [1, 1, 2, 4, 10, 25, 70, 196]
    t0 = time.time()
    run("(A) det[w(2i+j)]  ", w, 0, QA, NMAX)
    run("(B) det[w(2i+j+1)]", w, 1, QB, NMAX)
    run("(C) det[y(2i+j)]  ", y, 0, QC, NMAX)
    print(f"{time.time() - t0:.1f}s")
