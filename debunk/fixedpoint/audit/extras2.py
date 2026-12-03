"""Referee: remarks of Section 7 (not part of the proof) - siblings among consecutive patterns of length 3,4 added to Av(321)."""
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
NM = 10
A = {n: av321(n) for n in range(1, NM + 1)}
from math import comb
assert all(len(A[n]) == comb(2*n, n)//(n+1) for n in A)
for L in (3, 4):
    for pat in permutations(range(1, L + 1)):
        first_fail = None
        for n in range(1, NM + 1):
            cls = [s for s in A[n] if all(std(s[i:i+L]) != pat for i in range(n - L + 1))]
            fx = sum(sum(1 for i in range(n) if s[i] == i + 1) for s in cls)
            if fx != len(cls): first_fail = n; break
        print(''.join(map(str, pat)), "holds for n<=%d" % NM if first_fail is None else "fails first at n=%d" % first_fail)
