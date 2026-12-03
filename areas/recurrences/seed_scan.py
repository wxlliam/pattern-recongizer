"""Slow solutions of x(n) = x(x(n-2)) + x(n-1-x(n-2)) for seeds 'identity with one repeated value'.
For each seed: slow?  max number of children in the tree with parent g(n)=x(n-2)+1, and an exact
integer linear recurrence for the level sizes (fitted on the last k levels, verified on all earlier ones).
Usage: python seed_scan.py [N=4000000] [maxlen=12]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fractions import Fraction
from nd import seq

def fit(s, maxord=12):
    m = len(s)
    for k in range(1, maxord + 1):
        if m < 3 * k + 6: return None
        A = [[Fraction(s[n - i]) for i in range(1, k + 1)] + [Fraction(s[n])] for n in range(m - k, m)]
        ok = True
        for c in range(k):
            p = next((r for r in range(c, k) if A[r][c] != 0), None)
            if p is None: ok = False; break
            A[c], A[p] = A[p], A[c]
            inv = 1 / A[c][c]; A[c] = [v * inv for v in A[c]]
            for r in range(k):
                if r != c and A[r][c] != 0:
                    f = A[r][c]; A[r] = [a - f * b for a, b in zip(A[r], A[c])]
        if not ok: continue
        co = [A[i][k] for i in range(k)]
        if any(c.denominator != 1 for c in co): continue
        start = k
        for n in range(m - 1, k - 1, -1):
            if sum(co[i] * s[n - 1 - i] for i in range(k)) != s[n]: start = n + 1; break
        if m - start >= 2 * k + 4: return k, [int(c) for c in co], start, m - start - k
    return None

def levels(x):
    n = len(x)
    g = np.concatenate([[0, 0, 1, 1], x[1:n - 1].astype(np.int64) + 1])
    M = len(g) - 1
    if (g[2:] >= np.arange(2, M + 1)).any(): return None, None
    sizes = [1]; e = 1
    while True:
        ns = e + 1
        ne = int(np.searchsorted(g[ns:], e, side='right')) + ns - 1
        if ne >= M - 1 or ne < ns: break
        sizes.append(ne - ns + 1); e = ne
    return sizes, int(np.bincount(g[2:e + 1]).max())

if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 4000000
    maxlen = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    for m in range(3, maxlen + 1):
        for j in range(1, m):
            seed = list(range(1, j + 1)) + list(range(j, m))
            x, d = seq(N, 1, [(0, 2), (1, 2)], seed)
            if d: print(seed, "dies at", d); continue
            df = np.diff(x)
            if df.min() < 0 or df.max() > 1: print(seed, "not slow"); continue
            sizes, maxc = levels(x)
            if sizes is None: print(seed, "no tree"); continue
            print("m=%d j=%d" % (m, j), "x(N)/N=%.5f" % (float(x[-1]) / len(x)), "levels", len(sizes), "maxchildren", maxc, "rec", fit(sizes), flush=True)
