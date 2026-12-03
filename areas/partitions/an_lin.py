"""Linear gap family: consecutive parts x<=y must satisfy y - x >= c*(x mod m) + (y mod m)  (c = -1 mod m).
Tests for an Euler product. Usage: an_lin.py [N]"""
import sys
from g7 import count_gap
from hunter.detect import series
N = int(sys.argv[1]) if len(sys.argv) > 1 else 120
for m in range(2, 6):
    for c in (m - 1, 2 * m - 1, 3 * m - 1):
        for s in (1,):
            D = [[c * r + rp for rp in range(m)] for r in range(m)]
            A = count_gap(D, m, N, s, B=192)
            pp = series.periodic_product(A)
            e = series.euler_exponents(A)
            print(m, c, D, "product:", pp if pp else None, "| euler exps:", e[:40], flush=True)
