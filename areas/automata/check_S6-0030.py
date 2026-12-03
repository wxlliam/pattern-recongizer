"""S6-0030: toggle maps on a ring and the autocorrelation of the word.

For a binary word B = b_1..b_r and a ring of n cells define  G_B(x)_i = x_i XOR [x_{i+1} ... x_{i+r} = B]
(indices mod n).  Claim: the functional graph statistics of G_B on {0,1}^n -- number of states without
preimage, number of states on cycles, the multiset of cycle lengths, the longest transient -- depend only on r
and on the autocorrelation set of B, {k in 0..r-1 : b_{k+1..r} = b_{1..r-k}}.

Standalone, pure Python.   usage: python check_S6-0030.py [rmax=5] [nmax=13]
(The C program coven.c + run_coven_all.sh + coven_autocorr.py did r <= 6 up to n = 23 and r = 7, 8 up to n = 19.)
"""
import sys, itertools
from collections import defaultdict
rmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 13
def autocorr(B):
    r = len(B)
    return tuple(k for k in range(r) if B[k:] == B[:r - k])
def stats(B, n):
    N = 1 << n; m = N - 1; succ = [0] * N
    for x in range(N):
        t = m
        for j, b in enumerate(B, 1):
            sh = ((x >> j) | (x << (n - j))) & m          # bit i = cell i+j
            t &= sh if b == "1" else (~sh & m)
        succ[x] = x ^ t
    deg = [0] * N
    for s in succ: deg[s] += 1
    goe = sum(1 for d in deg if d == 0)
    h = [0] * N; st = [s for s in range(N) if deg[s] == 0]; removed = 0
    while st:
        s = st.pop(); removed += 1; t = succ[s]
        if h[t] < h[s] + 1: h[t] = h[s] + 1
        deg[t] -= 1
        if deg[t] == 0: st.append(t)
    maxtrans = max(h[s] for s in range(N) if deg[s])
    seen = bytearray(N); lens = defaultdict(int)
    for s in range(N):
        if deg[s] and not seen[s]:
            l = 0; t = s
            while not seen[t]: seen[t] = 1; t = succ[t]; l += 1
            lens[l] += 1
    return goe, N - removed, maxtrans, tuple(sorted(lens.items()))
classes = defaultdict(list)
for r in range(2, rmax + 1):
    for B in itertools.product("01", repeat=r):
        B = "".join(B)
        if B[0] == "1": classes[(r, autocorr(B))].append(B)      # words starting with 0 are complements of these
fails = 0; compared = 0
for (r, ac), words in sorted(classes.items()):
    for n in range(r + 2, nmax + 1):
        res = {B: stats(B, n) for B in words}
        same = len(set(res.values())) == 1
        compared += len(words) - 1; fails += (not same)
        goe, cyc, mt, lens = res[words[0]]
        if len(words) > 1 and n in (nmax - 1, nmax):
            print(f"r={r} autocorr={ac} n={n} words={','.join(words)}: identical={same}  no-preimage={goe} on-cycles={cyc} longest-transient={mt} cycles(len:count)={dict(lens) if len(lens) < 8 else str(len(lens)) + ' lengths'}")
print(f"word pairs compared (with a class representative): {compared}; (class, n) cases with any difference: {fails}")
