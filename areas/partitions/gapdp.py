"""Independent second implementation of the gap-matrix partition counter (prefix sums over the last part).

count(D, m, N): number of partitions of n = 0..N (repeated parts allowed where D[r][r] == 0) such that any two
consecutive parts x <= y satisfy  y - x >= D[x mod m][y mod m], where a virtual part 0 precedes the smallest part.
"""


def count(D, m, N):
    # f[y][n] = number of admissible partitions of n with largest part y ; G[r][x][n] = sum of f[x'][n], x' <= x, x' = r mod m
    f = [None] * (N + 1)
    f[0] = [1] + [0] * N
    out = [1] + [0] * N
    pref = {}            # pref[x] = cumulative sum over x' <= x with x' = x mod m
    pref[0] = f[0][:]
    for y in range(1, N + 1):
        rp = y % m
        srcs = []
        for r in range(m):
            lim = y - D[r][rp]
            if r == rp and D[r][rp] <= 0:
                lim = y - m          # strictly smaller parts of the same class; the equal part is handled below
            if lim < 0:
                continue
            x = lim - ((lim - r) % m)   # largest x <= lim with x = r mod m
            if x >= 0 and x in pref:
                srcs.append(pref[x])
        rep = D[rp][rp] <= 0
        fy = [0] * (N + 1)
        for n in range(y, N + 1):
            v = 0
            for p in srcs:
                v += p[n - y]
            if rep:
                v += fy[n - y]
            fy[n] = v
            out[n] += v
        f[y] = fy
        prev = pref.get(y - m)
        pref[y] = [a + b for a, b in zip(prev, fy)] if prev is not None else fy[:]
    return out


def product(allowed, N, maxmult=None):
    """Coefficients of prod_{i>=1, allowed(i)} 1/(1-q^i)."""
    c = [1] + [0] * N
    for i in range(1, N + 1):
        if allowed(i):
            for n in range(i, N + 1):
                c[n] += c[n - i]
    return c
