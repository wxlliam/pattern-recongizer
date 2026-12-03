"""Cyclic gap family (general form of GEN(m,k)).
Data: m >= 2, M a multiple of m, residues r_1..r_{m-1} in [1, M-1] with r_j == j (mod m); r_0 = 0.
A(n): partitions of n (repeats allowed) such that for consecutive parts x <= y in different classes mod m
      y - x >= (r_{y mod m} - r_{x mod m}) mod M, and (virtual part 0) every part y not divisible by m that is the
      smallest part satisfies y >= r_{y mod m}.
B(n): partitions of n into parts == 0 (mod m) or == r_j (mod M) for some j.
Usage: python an_cyc.py [N] [trials]"""
import sys, random
from core import product_coeffs

def count_A(m, M, r, N, B=128):
    mask = (1 << (B * (N + 1))) - 1
    pre = [[0] * (N + 1) for _ in range(m)]
    total = 1
    for u in range(1, N + 1):
        c2 = u % m
        base = (1 << (B * u)) if u >= r[c2] else 0           # virtual part 0 of class 0
        acc = 0
        for c in range(m):
            gap = 0 if c == c2 else (r[c2] - r[c]) % M
            x = min(u - 1, u - gap)
            if x >= 1:
                acc += pre[c][x]
        base += (acc << (B * u)) & mask
        cur = tot = base
        while cur:                                            # repeated copies of u
            cur = (cur << (B * u)) & mask
            tot += cur
        for c in range(m):
            pre[c][u] = pre[c][u - 1] + (tot if c == c2 else 0)
        total += tot
    one = (1 << B) - 1
    return [(total >> (B * n)) & one for n in range(N + 1)]

def count_B(m, M, r, N):
    res = {x: 1 for x in range(0, M, m)}
    for j in range(1, m):
        res[r[j] % M] = 1
    return product_coeffs(res, M, N)

def brute_A(m, M, r, N):
    out = []
    def gen(n, minpart):
        if n == 0:
            yield []; return
        for q in range(minpart, n + 1):
            for rest in gen(n - q, q):
                yield [q] + rest
    for n in range(N + 1):
        c = 0
        for lam in gen(n, 1):
            seq = [0] + lam
            if all(seq[j + 1] % m == seq[j] % m or seq[j + 1] - seq[j] >= (r[seq[j + 1] % m] - r[seq[j] % m]) % M
                   for j in range(len(seq) - 1)):
                c += 1
        out.append(c)
    return out

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    trials = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    random.seed(7)
    assert count_A(3, 9, [0, 4, 2], 20) == brute_A(3, 9, [0, 4, 2], 20)
    assert count_A(4, 8, [0, 5, 2, 3], 20) == brute_A(4, 8, [0, 5, 2, 3], 20)
    fails = 0
    for t in range(trials):
        m = random.choice([2, 3, 3, 4, 4, 5, 6])
        K = random.choice([1, 2, 2, 3, 3, 4, 5])
        M = m * K
        r = [0] + [j + m * random.randrange(K) for j in range(1, m)]
        A, Bc = count_A(m, M, r, N), count_B(m, M, r, N)
        bad = next((n for n in range(N + 1) if A[n] != Bc[n]), None)
        fails += bad is not None
        if t < 12 or bad is not None:
            print(f"m={m} M={M} r={r}:", f"equal for all n <= {N}" if bad is None else f"DIFFER at n={bad}: {A[bad]} vs {Bc[bad]}")
    print(f"{trials} random instances, {fails} failures, N = {N}")
