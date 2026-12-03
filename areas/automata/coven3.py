"""Kill test / generalisation of S6-0030 to a 3-letter alphabet:
G_B(x)_i = x_i + [x_{i+1..i+r} = B] mod 3 on a ring of n cells.  Do the functional-graph statistics depend only
on (r, autocorrelation of B)?   Run: .venv/bin/python areas/automata/coven3.py [q=3] [rmax=3] [nmax=9]"""
import sys, itertools, math
from collections import defaultdict
import numpy as np
q = int(sys.argv[1]) if len(sys.argv) > 1 else 3
rmax = int(sys.argv[2]) if len(sys.argv) > 2 else 3
nmax = int(sys.argv[3]) if len(sys.argv) > 3 else 9
def autocorr(B): return tuple(k for k in range(len(B)) if B[k:] == B[:len(B)-k])
def stats(B, n):
    N = q ** n; idx = np.arange(N, dtype=np.int64)
    dig = np.stack([(idx // q ** i) % q for i in range(n)], axis=1)      # dig[:, i] = cell i
    hit = np.ones((N, n), dtype=bool)
    for j, b in enumerate(B): hit &= np.roll(dig, -(j + 1), axis=1) == b
    new = (dig + hit) % q
    f = (new * (q ** np.arange(n, dtype=np.int64))).sum(axis=1)
    goe = N - len(np.unique(f))
    g = f.copy()
    for _ in range(int(math.log2(N)) + 2): g = g[g]
    cyc = np.unique(g); seen = np.zeros(N, dtype=bool); lens = defaultdict(int)
    fl = f.tolist()
    for s in cyc.tolist():
        if seen[s]: continue
        L = 0; t = s
        while not seen[t]: seen[t] = True; t = fl[t]; L += 1
        lens[L] += 1
    # max transient: iterate until image stabilises
    cur = np.arange(N); T = 0; iscyc = np.zeros(N, dtype=bool); iscyc[cyc] = True
    while not iscyc[cur].all(): cur = f[cur]; T += 1
    return (goe, len(cyc), T, tuple(sorted(lens.items())))
groups = defaultdict(list); bad = 0; cases = 0
for r in range(2, rmax + 1):
    for B in itertools.product(range(q), repeat=r):
        groups[(r, autocorr(B))].append(B)
for (r, ac), ws in sorted(groups.items()):
    diff = []
    for n in range(r + 1, nmax + 1):
        st = {B: stats(B, n) for B in ws}; cases += len(ws)
        if len(set(st.values())) > 1: diff.append(n)
    bad += bool(diff)
    print(f"q={q} r={r} autocorrelation={ac} words={len(ws)} n={r+1}..{nmax} identical statistics: {not diff} {diff}", flush=True)
print("classes:", len(groups), "classes with a difference:", bad, "functional graphs computed:", cases)
