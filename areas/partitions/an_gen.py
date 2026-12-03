"""GEN(m,k): partitions (repeats allowed) in which, for consecutive distinct parts x < y,
   (y mod m) < (x mod m)  implies  y - x > m(k-1).
Claimed equinumerous with partitions whose parts are == 0 (mod m) or == 1,2,..,m-1 (mod mk).  m=2: proven (parity-separation family)."""
import sys
from g7 import count_gap
from core import product_coeffs
N = int(sys.argv[1]) if len(sys.argv) > 1 else 120

def gen_D(m, k):
    return [[(r2 - r) if r2 >= r else m * k - (r - r2) for r2 in range(m)] for r in range(m)]

def gen_product(m, k, N):
    res = {r: 1 for r in range(0, m * k, m)}
    for r in range(1, m):
        res[r] = 1
    return product_coeffs(res, m * k, N)

if __name__ == "__main__":
    for m in range(2, 8):
        for k in range(1, 7):
            if m * k > 40: continue
            A = count_gap(gen_D(m, k), m, N, 1, B=128)
            Bc = gen_product(m, k, N)
            bad = next((n for n in range(N + 1) if A[n] != Bc[n]), None)
            print(f"m={m} k={k}: D={gen_D(m,k)}", "EQUAL to n=%d" % N if bad is None else f"DIFFER at n={bad}: {A[bad]} vs {Bc[bad]}")
