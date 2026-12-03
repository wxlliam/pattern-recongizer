"""Referee: side statements of proof 3 (not part of the main chain)."""
from itertools import permutations
from math import comb
cat = lambda k: comb(2*k, k)//(k+1)
M = lambda k: cat(k)*cat(k+2) - cat(k+1)**2
f = lambda n: sum(comb(n, 2*k)*M(k) for k in range(n//2+1))
# involutions of [n] with no decreasing subsequence of length 6 (Robinson-Schensted remark)
def involutions(n):
    out = []
    def rec(s, free):
        if not free: out.append(tuple(s[1:])); return
        a = min(free); s[a] = a; rec(s, free - {a})
        for b in free - {a}:
            s[a], s[b] = b, a; rec(s, free - {a, b})
        s[a] = 0
    rec([0]*(n+1), frozenset(range(1, n+1))); return out
def lds(s):
    best = [1]*len(s)
    for i in range(len(s)):
        for j in range(i):
            if s[j] > s[i]: best[i] = max(best[i], best[j] + 1)
    return max(best) if s else 0
for n in range(1, 11):
    c = sum(1 for s in involutions(n) if lds(s) <= 5)
    print(f"n={n}: involutions with no decreasing subsequence of length 6: {c}  formula {f(n)}  {'OK' if c == f(n) else 'MISMATCH'}")
# Remark 2: ascent sequences avoiding 02-1 and consecutive 0123, n = 9 (claimed 11143)
def count(n, run):
    tot = 0
    def ok(w):
        m = len(w)
        if m >= run + 1 and all(w[m - run - 1 + i] < w[m - run + i] for i in range(run)): return False
        v = w[-1]
        for i in range(m - 2):
            if w[i] < w[i+1] and w[i] < v < w[i+1]: return False
        return True
    def rec(w, asc):
        nonlocal tot
        if len(w) == n: tot += 1; return
        for v in range(asc + 2):
            w2 = w + [v]
            if ok(w2): rec(w2, asc + (v > w[-1]))
    rec([0], 0); return tot
print("avoid 02-1 and consecutive 012 :", [count(n, 2) for n in range(1, 10)])
print("avoid 02-1 and consecutive 0123:", [count(n, 3) for n in range(1, 10)])
print("avoid 02-1 only                :", [count(n, 99) for n in range(1, 10)])
