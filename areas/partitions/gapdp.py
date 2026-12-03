"""Independent second implementation of the gap-matrix partition counter (prefix sums over the largest part),
used for holdout tests and as the reproduce command of ledger entries.

count(D, m, N, smin=None): number of partitions of n = 0..N (a part may repeat iff D[r][r] <= 0) such that any two
consecutive parts x <= y satisfy  y - x >= D[x mod m][y mod m].
  smin=None : a virtual part 0 precedes the smallest part y, i.e. y >= D[0][y mod m]
  smin=s    : the smallest part is >= s (convention of g7.py)

CLI:  python gapdp.py '<D as JSON>' m smin|v N modulus 'r1,r2,...'
      prints the first 61 terms and compares with partitions into parts = r_i (mod modulus) up to n = N.
"""
import json
import sys


def count(D, m, N, smin=None):
    out = [1] + [0] * N
    pref = {}            # pref[x][n] = sum of f[x'][n] over 1 <= x' <= x, x' = x (mod m); f[y][n] = # with largest part y
    for y in range(1, N + 1):
        rp = y % m
        srcs = []
        for r in range(m):
            lim = y - D[r][rp]
            if r == rp and D[r][rp] <= 0:
                lim = y - m          # strictly smaller parts of the same class; the equal part is handled below
            if lim < 1:
                continue
            x = lim - ((lim - r) % m)   # largest x <= lim with x = r mod m
            if x >= 1:
                srcs.append(pref[x])
        rep = D[rp][rp] <= 0
        first = (y >= smin) if smin is not None else (y >= D[0][rp])
        fy = [0] * (N + 1)
        if first:
            fy[y] = 1
        for n in range(y + 1, N + 1):
            v = fy[n - y] if rep else 0
            for p in srcs:
                v += p[n - y]
            fy[n] = v
        for n in range(y, N + 1):
            out[n] += fy[n]
        prev = pref.get(y - m)
        pref[y] = [a + b for a, b in zip(prev, fy)] if prev is not None else fy
    return out


def product(allowed, N):
    """Coefficients of prod_{i>=1, allowed(i)} 1/(1-q^i)."""
    c = [1] + [0] * N
    for i in range(1, N + 1):
        if allowed(i):
            for n in range(i, N + 1):
                c[n] += c[n - i]
    return c


def residue_product(residues, modulus, N):
    rs = {r % modulus for r in residues}
    return product(lambda i: i % modulus in rs, N)


if __name__ == "__main__":
    D = json.loads(sys.argv[1]); m = int(sys.argv[2])
    smin = None if sys.argv[3] == "v" else int(sys.argv[3])
    N = int(sys.argv[4]); M = int(sys.argv[5]); res = [int(x) for x in sys.argv[6].split(",")]
    A = count(D, m, N, smin)
    B = residue_product(res, M, N)
    bad = next((n for n in range(N + 1) if A[n] != B[n]), None)
    print("A(n), n=0..60:", A[:61])
    print(f"A(n) = #(parts = {res} mod {M}) for all n <= {N}:", bad is None, "" if bad is None else f"(first failure n={bad}: {A[bad]} vs {B[bad]})")
    sys.exit(0 if bad is None else 1)
