"""Attack 1: independent counters.
(1) a(n) by the (u,d,run) DP with suffix sums, exact, n <= NMAX.
(2) y5(n) = #SYT with n cells and <= 5 rows, three ways:
    (a) shape-growth DP, (b) hook length formula summed over partitions with <= 5 parts,
    (c) Gessel's formula  sum_i C(n,2i) (C_i C_{i+2} - C_{i+1}^2)   [= 3-noncrossing partial matchings].
"""
import sys
from math import comb, factorial
from collections import defaultdict
sys.setrecursionlimit(10000)

def a_dp(nmax, cons=3):
    """cons=3: avoid 012 (consecutive) and 02-1.  cons=0: avoid 02-1 only.
    F[u][d]: last step not an ascent (or first letter); G[u][d]: last step an ascent.
    Arrays indexed u in 0..n, d in 1..n+1."""
    assert cons in (0, 3)
    N = nmax + 3
    F = [[0]*N for _ in range(N)]; G = [[0]*N for _ in range(N)]
    F[0][1] = 1
    out = [1]
    for n in range(2, nmax+1):
        F2 = [[0]*N for _ in range(N)]; G2 = [[0]*N for _ in range(N)]
        # non-ascent: (u,d) -> (u-j, d+j), j = 0..u : suffix sums along antidiagonals u+d = m
        for m in range(1, n+1):
            s = 0
            for u in range(m-1, -1, -1):
                d = m-u
                s += F[u][d] + G[u][d]
                F2[u][d] = s
        # ascent: (u,d) -> (u+1,d'), 1<=d'<=d
        for u in range(0, n):
            s = 0
            Fu = F[u]; Gu = G[u]; row = G2[u+1]
            for d in range(n, 0, -1):
                s += Fu[d] + (Gu[d] if cons == 0 else 0)
                row[d] = s
        F, G = F2, G2
        out.append(sum(map(sum, F)) + sum(map(sum, G)))
    return out

def y_shape(nmax, k=5):
    cur = {tuple([0]*k): 1}; out = []
    for n in range(1, nmax+1):
        nxt = defaultdict(int)
        for lam, c in cur.items():
            for i in range(k):
                if i == 0 or lam[i-1] > lam[i]:
                    nxt[lam[:i] + (lam[i]+1,) + lam[i+1:]] += c
        cur = nxt; out.append(sum(cur.values()))
    return out

def partitions(n, k, mx=None):
    if mx is None: mx = n
    if n == 0: yield (); return
    if k == 0: return
    for p in range(min(n, mx), 0, -1):
        for rest in partitions(n-p, k-1, p):
            yield (p,) + rest

def hook(lam):
    n = sum(lam); conj = [sum(1 for x in lam if x > j) for j in range(lam[0])]
    h = 1
    for i, r in enumerate(lam):
        for j in range(r):
            h *= (r-j-1) + (conj[j]-i-1) + 1
    return factorial(n)//h

def y_hook(nmax, k=5):
    return [sum(hook(l) for l in partitions(n, k)) for n in range(1, nmax+1)]

def cat(i): return comb(2*i, i)//(i+1)
def y_gessel(nmax):
    return [sum(comb(n, 2*i)*(cat(i)*cat(i+2)-cat(i+1)**2) for i in range(n//2+1)) for n in range(1, nmax+1)]

if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    ys = y_shape(70); yh = y_hook(45); yg = y_gessel(NMAX)
    print("y5 shape DP  n<=16:", ys[:16])
    print("y5: shape-DP == hook-length (n<=45):", ys[:45] == yh, "; shape-DP == Gessel formula (n<=70):", ys == yg[:70])
    a = a_dp(NMAX)
    print("a(n) n<=16:", a[:16])
    bad = [n for n in range(1, NMAX+1) if a[n-1] != yg[n-1]]
    print("a(n) == y5(n) for all 1<=n<=%d:" % NMAX, not bad, "first mismatches:", bad[:5])
    print("a(%d) =" % NMAX, a[-1])
    b = a_dp(min(NMAX, 60), cons=0)
    print("02-1 only:", b[:20])
