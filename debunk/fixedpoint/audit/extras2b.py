"""Referee: Section 7 remark, length-5 consecutive patterns that themselves avoid 321, n <= 10."""
from itertools import permutations
def av321(n):
    out = []
    def rec(s, unused, M):
        if not unused: out.append(tuple(s)); return
        m = min(unused)
        for v in unused:
            if v > M or v == m: rec(s + [v], unused - {v}, max(M, v))
    rec([], frozenset(range(1, n + 1)), 0); return out
def std(w):
    r = sorted(w); return tuple(r.index(v) + 1 for v in w)
NM = 10; L = 5
A = {n: av321(n) for n in range(1, NM + 1)}
W = {n: [[std(s[i:i+L]) for i in range(n - L + 1)] for s in A[n]] for n in A}
FX = {n: [sum(1 for i in range(n) if s[i] == i + 1) for s in A[n]] for n in A}
res = {}
for pat in av321(L):
    ff = None
    for n in range(1, NM + 1):
        tot = cnt = 0
        for ws, fx in zip(W[n], FX[n]):
            if pat not in ws: cnt += 1; tot += fx
        if tot != cnt: ff = n; break
    res[pat] = ff
print("length-5 patterns avoiding 321 for which the identity holds for all n<=%d:" % NM, [''.join(map(str, p)) for p, v in res.items() if v is None])
print("first-failure n histogram for the others:", sorted({v: sum(1 for x in res.values() if x == v) for v in res.values() if v}.items()))
