#!/usr/bin/env python3
"""check_S1-0001.py  --  standalone evidence for candidate S1-0001 (cyclic gap family, m >= 3).

Data: m >= 2, M a multiple of m, residues r_1..r_{m-1} with 1 <= r_j <= M-1 and r_j = j (mod m); r_0 = 0.
A(n) = number of partitions of n (repeated parts allowed) such that any two consecutive parts x <= y lying in
       different residue classes mod m satisfy  y - x >= (r_{y mod m} - r_{x mod m}) mod M,
       and a smallest part y that is not a multiple of m satisfies y >= r_{y mod m}.
B(n) = number of partitions of n into parts that are multiples of m or congruent to some r_j (mod M), j = 1..m-1.
Claim: A(n) = B(n) for all n.

Special case GEN(m,k): r_j = j, M = m*k.  "If y mod m < x mod m for consecutive parts x < y then y - x > m(k-1)"
<-> parts = 0 (mod m) or = 1..m-1 (mod m*k).

Pure Python, exact integers, no dependencies.   Usage:  python check_S1-0001.py [N=300] [random_instances=40]
"""
import random
import sys


def count_gap(D, m, N):
    """Partitions of 0..N with consecutive parts x <= y satisfying y - x >= D[x%m][y%m]; a virtual part 0 precedes."""
    out = [1] + [0] * N
    pref = {0: [1] + [0] * N}      # pref[x] = sum of f[x'] over x' <= x, x' = x (mod m); f[y][n] = # with largest part y
    for y in range(1, N + 1):
        rp = y % m
        srcs = []
        for r in range(m):
            lim = y - D[r][rp]
            if r == rp and D[r][rp] <= 0:
                lim = y - m
            if lim < 0:
                continue
            x = lim - ((lim - r) % m)
            if x >= 0:
                srcs.append(pref[x])
        rep = D[rp][rp] <= 0
        fy = [0] * (N + 1)
        for n in range(y, N + 1):
            v = fy[n - y] if rep else 0
            for p in srcs:
                v += p[n - y]
            fy[n] = v
            out[n] += v
        prev = pref.get(y - m)
        pref[y] = [a + b for a, b in zip(prev, fy)] if prev is not None else fy
    return out


def count_parts(allowed, N):
    c = [1] + [0] * N
    for i in range(1, N + 1):
        if allowed(i):
            for n in range(i, N + 1):
                c[n] += c[n - i]
    return c


def brute_A(m, M, r, N):
    """Direct enumeration of the definition (slow; small N only)."""
    out = [0] * (N + 1)

    def rec(rem, last):          # parts generated in non-decreasing order
        out[N - rem] += 1
        for y in range(max(last, 1), rem + 1):
            if last == 0:
                if y % m and y < r[y % m]:
                    continue
            elif (y - last) % m and y - last < (r[y % m] - r[last % m]) % M:
                continue
            rec(rem - y, y)
    rec(N, 0)
    return out


def instance(m, M, r, N):
    D = [[(r[b] - r[a]) % M if a != b else 0 for b in range(m)] for a in range(m)]
    A = count_gap(D, m, N)
    res = {x % M for x in r[1:]}
    B = count_parts(lambda i: i % m == 0 or i % M in res, N)
    return A, B


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    trials = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    fails = 0
    total = 0
    # 0. the DP against direct enumeration of the definition
    for (m, M, r) in [(3, 6, [0, 1, 2]), (3, 9, [0, 7, 5]), (4, 8, [0, 5, 2, 3]), (5, 10, [0, 6, 2, 3, 9])]:
        ok = brute_A(m, M, r, 22) == instance(m, M, r, 22)[0]
        print(f"brute force check  m={m} M={M} r={r}: {'ok' if ok else 'MISMATCH'}")
        fails += not ok
    # 1. the named sub-family GEN(m,k)
    print("\nGEN(m,k): descent in residue forces a gap > m(k-1)  <->  parts = 0 mod m or = 1..m-1 mod mk")
    for m in range(3, 8):
        for k in range(1, 6):
            A, B = instance(m, m * k, list(range(m)), N)
            bad = next((n for n in range(N + 1) if A[n] != B[n]), None)
            total += 1
            fails += bad is not None
            if (m, k) in ((3, 2), (3, 3), (4, 2)):
                print(f"  m={m} k={k}: A(n), n=0..40 = {A[:41]}")
            print(f"  m={m} k={k}: A(n) = B(n) for n <= {N}: {bad is None}" + ("" if bad is None else f"  FAILS at n={bad}"))
    # 2. random members of the full cyclic family
    rng = random.Random(20261203)
    print("\nrandom members of the cyclic gap family")
    for t in range(trials):
        m = rng.choice([3, 4, 5, 6])
        K = rng.choice([1, 2, 3, 4, 5])
        M = m * K
        r = [0] + [j + m * rng.randrange(K) for j in range(1, m)]
        A, B = instance(m, M, r, N)
        bad = next((n for n in range(N + 1) if A[n] != B[n]), None)
        total += 1
        fails += bad is not None
        print(f"  m={m} M={M} r={r}: {'equal to n=' + str(N) if bad is None else 'FAILS at n=' + str(bad)}")
    print(f"\n{total} instances tested to n = {N}; failures: {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
