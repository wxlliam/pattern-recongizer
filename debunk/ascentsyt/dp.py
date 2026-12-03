"""Polynomial-state DP for ascent sequences avoiding consecutive increasing runs of length `cons`
(cons=3: pattern 012; cons=4: 0123; cons=0: no restriction) and the vincular pattern 02-1.

State after reading a prefix: (u, d, r)
  allowed values = values v in [0, asc+1] not strictly inside any earlier ascent interval (w_i, w_{i+1});
  u = # allowed values below the last letter, d = # allowed values above it (d >= 1: asc+1 is always allowed),
  r = length of the current increasing run ending at the last letter (capped; irrelevant if cons == 0).
"""
import sys
from collections import defaultdict

def syt_at_most_rows(nmax, k):
    """# SYT with n cells, <= k rows, by direct DP over shapes (adding one cell at a time)."""
    cur = {tuple([0]*k): 1}
    out = []
    for n in range(1, nmax+1):
        nxt = defaultdict(int)
        for lam, c in cur.items():
            for i in range(k):
                if i == 0 or lam[i-1] > lam[i]:
                    mu = lam[:i] + (lam[i]+1,) + lam[i+1:]
                    nxt[mu] += c
        cur = nxt
        out.append(sum(cur.values()))
    return out

def count(nmax, cons=3):
    cur = {(0, 1, 1): 1}
    out = [1]
    for n in range(2, nmax+1):
        nxt = defaultdict(int)
        for (u, d, r), c in cur.items():
            # level or descent to allowed index u-j
            for j in range(0, u+1):
                nxt[(u-j, d+j, 1)] += c
            # ascent
            if cons == 0 or r+1 < cons:
                rr = 1 if cons == 0 else r+1
                for dd in range(1, d+1):
                    nxt[(u+1, dd, rr)] += c
        cur = nxt
        out.append(sum(cur.values()))
    return out

if __name__ == "__main__":
    N = int(sys.argv[1]); cons = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    a = count(N, cons)
    print(a[:20])
    if cons == 3:
        s = syt_at_most_rows(min(N, 60), 5)
        print(s[:20])
        bad = [i+1 for i in range(len(s)) if s[i] != a[i]]
        print("first mismatch vs SYT<=5 rows (n<=%d):" % len(s), bad[:5])
