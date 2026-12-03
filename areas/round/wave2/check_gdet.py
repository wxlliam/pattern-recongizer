"""Standalone check (S2-0039):  for t(m, p) = [z^p] (1 + 2z + 2z^2)^m,
      G_n(x) = det[ t(x+i+j, 2i) ]_{0 <= i,j < n}  =  prod_{m=1}^{n-1}  2^m * prod_{k=m}^{2m-1} (2x + 2k + 1) / (2m-1)!!
(1) PROOF for each n <= NPROVE: both sides are polynomials in x of degree <= n(n-1) (entry (i,j) has degree 2i in x), so agreement
    at the n(n-1)+1 integers x = 0..n(n-1) proves the identity for that n.
(2) spot checks at x = 0, 1, 2, 3, 7, 20 for n <= NMAX.
x = 0: 1, 6, 280, 103488, ... = 2^C(n,2) * prod_{k<n} C(4k,2k)/C(2k,k)  (odd parts 1, 3, 35, 1617, 297297 = odd parts of OEIS A059488)
x = 1: 1, 10, 840, 576576, ... = 2^C(n,2) * A059490(n)   (A059490 = 1, 1, 5, 105, 9009, ... = Kuperberg's A_QT^(1)(4n;2))
Usage: .venv/bin/python areas/round/wave2/check_gdet.py [NPROVE=12] [NMAX=40]
"""
import sys, time
from fractions import Fraction as F
import flint
def trinomial_rows(M):
    out = [[1]]
    for m in range(1, M + 1):
        prev = out[-1]; cur = [0] * (2 * m + 1)
        for k, v in enumerate(prev):
            cur[k] += v; cur[k + 1] += 2 * v; cur[k + 2] += 2 * v
        out.append(cur)
    return out
def dfact(m):
    r = 1
    while m > 1: r *= m; m -= 2
    return r
def rhs(n, x):
    r = F(1)
    for m in range(1, n):
        r *= 2 ** m
        for k in range(m, 2 * m): r *= (2 * x + 2 * k + 1)
        r /= dfact(2 * m - 1)
    return r
def main(NPROVE=12, NMAX=40):
    t0 = time.time()
    R = trinomial_rows(max(NPROVE * (NPROVE - 1) + 2 * NPROVE, 20 + 2 * NMAX) + 2)
    t = lambda m, p: R[m][p] if 0 <= p <= 2 * m else 0
    G = lambda n, x: int(flint.fmpz_mat(n, n, [t(x + i + j, 2 * i) for i in range(n) for j in range(n)]).det())
    assert [t(m, m) for m in range(6)] == [1, 2, 8, 32, 136, 592]          # central coefficients, OEIS A006139
    for n in range(1, NPROVE + 1):
        for x in range(0, n * (n - 1) + 1):
            assert G(n, x) == rhs(n, x), ("fails", n, x)
    print(f"identity proved (as a polynomial identity in x) for every n <= {NPROVE}")
    for x in (0, 1, 2, 3, 7, 20):
        for n in range(1, NMAX + 1): assert G(n, x) == rhs(n, x), ("fails", n, x)
        print(f"x = {x}: G_n = {[G(n, x) for n in range(1, 7)]} ...  formula holds for n <= {NMAX}")
    print("digits of G_%d(0): %d   (%.1fs)" % (NMAX, len(str(G(NMAX, 0))), time.time() - t0))
if __name__ == "__main__":
    main(*(int(a) for a in sys.argv[1:3]))
