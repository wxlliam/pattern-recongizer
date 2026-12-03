"""Extra kill tests for S6-0030 (binary alphabet): for words with the same length and autocorrelation compare
(a) the in-degree histogram of G_B, (b) the cycle-length multiset / Garden-of-Eden count / longest transient of
shift^s o G_B for s = 1, -1 (shift commutes with G_B but changes the cycles; s = +-1 are the rule-154-like CA).
Run: .venv/bin/python areas/automata/coven_shift.py [rmax=5] [nmax=15]"""
import sys, itertools, math
from collections import defaultdict, Counter
import numpy as np
rmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 15
def autocorr(B): return tuple(k for k in range(len(B)) if B[k:] == B[:len(B)-k])
def graph_stats(f):
    N = len(f); goe = N - len(np.unique(f)); g = f.copy()
    for _ in range(int(math.log2(N)) + 2): g = g[g]
    cyc = np.unique(g); seen = np.zeros(N, dtype=bool); lens = Counter(); fl = f.tolist()
    for s in cyc.tolist():
        if seen[s]: continue
        L = 0; t = s
        while not seen[t]: seen[t] = True; t = fl[t]; L += 1
        lens[L] += 1
    iscyc = np.zeros(N, dtype=bool); iscyc[cyc] = True; cur = np.arange(N); T = 0
    while not iscyc[cur].all(): cur = f[cur]; T += 1
    return (goe, len(cyc), T, tuple(sorted(lens.items())))
def maps(B, n):
    N = 1 << n; idx = np.arange(N, dtype=np.int64)
    dig = np.stack([(idx >> i) & 1 for i in range(n)], axis=1)
    hit = np.ones((N, n), dtype=bool)
    for j, b in enumerate(B): hit &= np.roll(dig, -(j + 1), axis=1) == b
    new = dig ^ hit; w = 1 << np.arange(n, dtype=np.int64)
    out = {}
    for s in (0, 1, -1): out[s] = (np.roll(new, s, axis=1) * w).sum(axis=1)
    return out
groups = defaultdict(list)
for r in range(2, rmax + 1):
    for B in itertools.product((0, 1), repeat=r):
        if B[0] == 1: groups[(r, autocorr(B))].append(B)
bad = Counter(); n_cmp = 0
for (r, ac), ws in sorted(groups.items()):
    if len(ws) < 2: continue
    res = {"indegree": [], "shift+1": [], "shift-1": []}
    for n in range(r + 1, nmax + 1):
        st = defaultdict(set)
        for B in ws:
            m = maps(B, n)
            st["indegree"].add(tuple(sorted(Counter(np.bincount(m[0], minlength=1 << n).tolist()).items())))
            st["shift+1"].add(graph_stats(m[1])); st["shift-1"].add(graph_stats(m[-1]))
        n_cmp += len(ws)
        for k in res:
            if len(st[k]) > 1: res[k].append(n)
    for k in res: bad[k] += bool(res[k])
    print(f"r={r} autocorrelation={ac} words={len(ws)} n={r+1}..{nmax} first widths with a difference:", {k: v[:4] for k, v in res.items()}, flush=True)
print("classes with a difference:", dict(bad), "of", sum(1 for v in groups.values() if len(v) > 1), "multi-word classes;", n_cmp, "(word, n) cases")
