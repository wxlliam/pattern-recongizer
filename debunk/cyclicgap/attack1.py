"""Attack 1: independent enumeration of A(n), B(n) for the cyclic-gap family.
Written from the formal statement only.  Two methods for A: literal brute force over
all partitions (small n) and a DP over (sum, largest part) (larger n)."""
import sys, itertools, random
import numpy as np

def partitions(n, maxpart=None):
    # weakly decreasing tuples
    if maxpart is None: maxpart = n
    if n == 0:
        yield (); return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest

def admissible(p_inc, m, M, r):
    # p_inc: weakly increasing
    if not p_inc: return True
    x1 = p_inc[0]
    if x1 % m and x1 < r[x1 % m]: return False
    for a, b in zip(p_inc, p_inc[1:]):
        if a % m != b % m and b - a < (r[b % m] - r[a % m]) % M: return False
    return True

def A_brute(N, m, M, r):
    return [sum(1 for p in partitions(n) if admissible(p[::-1], m, M, r)) for n in range(N + 1)]

def A_dp(N, m, M, r):
    # f[s][y] = # admissible partitions of s with largest part y (python ints via object arrays)
    f = [[0] * (N + 1) for _ in range(N + 1)]
    A = [0] * (N + 1); A[0] = 1
    # pre[s][c][x] = sum_{x'<=x, x'%m==c} f[s][x']
    pre = [None] * (N + 1)
    for s in range(1, N + 1):
        row = f[s]
        for y in range(1, s + 1):
            rem = s - y
            cy = y % m
            if rem == 0:
                row[y] = 1 if (cy == 0 or y >= r[cy]) else 0
                continue
            tot = 0
            pr = pre[rem]
            for c in range(m):
                if c == cy: lim = y
                else: lim = y - ((r[cy] - r[c]) % M)
                if lim >= 1:
                    tot += pr[c][min(lim, rem)]
            row[y] = tot
        pr = [[0] * (s + 1) for _ in range(m)]
        for c in range(m):
            acc = 0; pc = pr[c]
            for x in range(1, s + 1):
                if x % m == c: acc += row[x]
                pc[x] = acc
        pre[s] = pr
        A[s] = sum(row)
    return A

def B_count(N, m, M, r):
    allowed = [k for k in range(1, N + 1) if k % m == 0 or any(k % M == r[j] for j in range(1, m))]
    c = [0] * (N + 1); c[0] = 1
    for k in allowed:
        for s in range(k, N + 1):
            c[s] += c[s - k]
    return c

def all_r(m, M):
    return [ (0,) + t for t in itertools.product(*[[x for x in range(1, M) if x % m == j] for j in range(1, m)])]

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "brute":
        NB = int(sys.argv[2]); cnt = 0
        for m in (2, 3, 4, 5):
            for k in (1, 2, 3, 4):
                M = m * k
                rs = all_r(m, M)
                if len(rs) > 40:
                    random.seed(1); rs = random.sample(rs, 40)
                for r in rs:
                    a = A_brute(NB, m, M, r); d = A_dp(NB, m, M, r); b = B_count(NB, m, M, r)
                    cnt += 1
                    if a != d or a != b:
                        print("MISMATCH", m, M, r, a, d, b); sys.exit(1)
        print("brute/dp/B agree on", cnt, "instances to n =", NB)
    elif mode == "dp":
        N = int(sys.argv[2]); cnt = 0; random.seed(7)
        inst = []
        for m in (2, 3, 4, 5, 6, 7):
            for k in (1, 2, 3, 5, 8):
                M = m * k
                rs = all_r(m, M) if k ** (m - 1) <= 6 else None
                if rs is None:
                    rs = set()
                    while len(rs) < 6:
                        rs.add((0,) + tuple(random.choice([x for x in range(1, M) if x % m == j]) for j in range(1, m)))
                    rs = sorted(rs)
                    # extremes: all minimal, all maximal, decreasing
                    rs.append((0,) + tuple(j for j in range(1, m)))
                    rs.append((0,) + tuple(M - m + j for j in range(1, m)))
                    rs.append((0,) + tuple(M - m + j - m * min(j - 1, k - 1) for j in range(1, m)))
                for r in sorted(set(rs)): inst.append((m, M, r))
        inst.append((2, 200, (0, 199))); inst.append((2, 200, (0, 1))); inst.append((3, 300, (0, 298, 2))); inst.append((3, 600, (0, 1, 599)))
        for (m, M, r) in inst:
            a = A_dp(N, m, M, r); b = B_count(N, m, M, r); cnt += 1
            if a != b:
                n0 = next(i for i in range(N + 1) if a[i] != b[i])
                print("MISMATCH", m, M, r, "first n", n0, a[n0], b[n0]); sys.exit(1)
        print("dp A == B on", cnt, "instances to n =", N)
        print("example m=3 M=6 r=(1,2):", A_dp(30, 3, 6, (0, 1, 2)))
