#!/usr/bin/env python3
"""check_S1-0002.py  --  standalone evidence for candidate S1-0002 (linear gap family).

Data: m >= 2, K >= 1.
A(n) = number of partitions of n (repeated parts allowed) such that any two consecutive parts x <= y satisfy
           y - x >= (m*K - 1) * (x mod m) + (y mod m).
       (Multiples of m may repeat freely; a part x = r mod m, r != 0, is followed by a gap of at least (mK-1) r.)
B(n) = number of partitions of n into multiples of m (unrestricted) and parts = 1 (mod m*K) each used at most m-1 times
     = number of partitions of n into parts = 1 (mod m*K) or multiples of m that are not = m (mod m*m*K).
Claim: A(n) = B(n) for all n.   Generating function  prod_{j>=0} (1 + z_j + ... + z_j^{m-1}) / (q^m; q^m)_inf, z_j = q^{mKj+1}.

m = 2, K = 2 is proved (proofs/X03.md); K = 1, m = 2 is an order-1 statement.  Everything else is tested only.
Pure Python, exact integers, no dependencies.   Usage:  python check_S1-0002.py [N=300]
"""
import sys


def count_gap(D, m, N):
    """Partitions of 0..N with consecutive parts x <= y satisfying y - x >= D[x%m][y%m]; a virtual part 0 precedes."""
    out = [1] + [0] * N
    pref = {0: [1] + [0] * N}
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


def count_B(m, K, N):
    c = [1] + [0] * N
    for i in range(1, N + 1):
        if i % m == 0:                       # unrestricted multiples of m
            for n in range(i, N + 1):
                c[n] += c[n - i]
        elif i % (m * K) == 1 % (m * K):     # at most m-1 copies
            new = c[:]
            for n in range(N + 1):
                for t in range(1, m):
                    if n - t * i < 0:
                        break
                    new[n] += c[n - t * i]
            c = new
    return c


def count_B_residues(m, K, N):
    M = m * m * K
    c = [1] + [0] * N
    for i in range(1, N + 1):
        if i % (m * K) == 1 % (m * K) or (i % m == 0 and i % M != m % M):
            for n in range(i, N + 1):
                c[n] += c[n - i]
    return c


def brute_A(m, K, N):
    out = [0] * (N + 1)
    c = m * K - 1

    def rec(rem, last):
        out[N - rem] += 1
        for y in range(max(last, 1), rem + 1):
            if last and y - last < c * (last % m) + (y % m):
                continue
            rec(rem - y, y)
    rec(N, 0)
    return out


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    fails = 0
    total = 0
    for (m, K) in [(2, 2), (3, 1), (3, 2), (4, 1)]:
        D = [[(m * K - 1) * r + rp for rp in range(m)] for r in range(m)]
        ok = brute_A(m, K, 24) == count_gap(D, m, 24)
        print(f"brute force check m={m} K={K}: {'ok' if ok else 'MISMATCH'}")
        fails += not ok
    for m in range(2, 8):
        for K in range(1, 6):
            D = [[(m * K - 1) * r + rp for rp in range(m)] for r in range(m)]
            A = count_gap(D, m, N)
            B = count_B(m, K, N)
            B2 = count_B_residues(m, K, N)
            bad = next((n for n in range(N + 1) if A[n] != B[n] or B[n] != B2[n]), None)
            total += 1
            fails += bad is not None
            if (m, K) in ((3, 1), (3, 2), (4, 1), (2, 3)):
                print(f"  m={m} K={K}: A(n), n=0..40 = {A[:41]}")
            print(f"  m={m} K={K}: A(n) = B(n) for n <= {N}: {bad is None}" + ("" if bad is None else f"  FAILS at n={bad}"))
    print(f"\n{total} instances tested to n = {N}; failures: {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
