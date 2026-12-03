"""Machine checks of every lemma used in proof.md (independent of dp.py / attack1.py)."""
import sys, itertools
from math import comb
from collections import Counter, defaultdict

def cat(i): return comb(2*i, i)//(i+1)
def M(k): return cat(k)*cat(k+2) - cat(k+1)**2

def avoiders(n):
    """all ascent sequences of length n avoiding consecutive 012 and vincular 02-1, straight from the definition"""
    def ok(w):
        L = len(w)
        if L >= 3 and w[-3] < w[-2] < w[-1]: return False
        v = w[-1]
        return not any(w[i] < v < w[i+1] for i in range(L-2))
    def rec(w, asc):
        if len(w) == n: yield tuple(w); return
        for v in range(asc+2):
            w.append(v)
            if ok(w): yield from rec(w, asc + (v > w[-2]))
            w.pop()
    yield from rec([0], 0)

def core(w):
    """the subword of ascent bottoms and tops"""
    keep = set()
    for i in range(len(w)-1):
        if w[i] < w[i+1]: keep.add(i); keep.add(i+1)
    return tuple(w[i] for i in sorted(keep))

def is_updown(c):
    return all((c[i] < c[i+1]) if i % 2 == 0 else (c[i] >= c[i+1]) for i in range(len(c)-1))

NB = int(sys.argv[1]) if len(sys.argv) > 1 else 12
print("== Lemma 2 (fibres): every up-down avoider c of length 2k is the core of exactly C(n,2k) avoiders of length n")
allcores = {}
for n in range(1, NB+1):
    fib = Counter()
    for w in avoiders(n):
        c = core(w); assert len(c) % 2 == 0 and is_updown(c)
        fib[c] += 1
    # the cores that occur must be exactly the up-down avoiders of length 2k <= n, each with fibre C(n,2k)
    ok = True
    for k in range(0, n//2+1):
        ud = [w for w in avoiders(2*k) if is_updown(w) and sum(1 for i in range(2*k-1) if w[i] < w[i+1]) == k] if k else [()]
        allcores[k] = ud
        if len(ud) != M(k): ok = False
        for c in ud:
            if fib[c] != comb(n, 2*k): ok = False
    if set(fib) != {c for k in range(n//2+1) for c in allcores[k]}: ok = False
    print("  n=%2d  #avoiders=%8d  #cores=%5d  all fibres binomial & U_k=C_kC_{k+2}-C_{k+1}^2: %s" % (n, sum(fib.values()), len(fib), ok))
    assert ok

print("== Lemma 3 (cores <-> (x,z) sequences <-> pairs of Dyck paths P<=Q)")
def xz_of_core(c):
    k = len(c)//2; L = [0, 1]; out = []
    for t in range(1, k+1):
        b, cc = c[2*t-2], c[2*t-1]
        assert b in L and cc in L and cc <= t
        L = [v for v in L if not (b < v < cc)] + [t+1]
        out.append((sum(1 for v in L if v < b), sum(1 for v in L if v < b) + sum(1 for v in L if v > cc)))
    return tuple(out)
def xz_seqs(k):
    def rec(seq):
        if len(seq) == k: yield tuple(seq); return
        x, z = seq[-1]
        for x2 in range(0, x+2):
            for z2 in range(x2+1, z+2):
                seq.append((x2, z2)); yield from rec(seq); seq.pop()
    yield from rec([(0, 1)])
def dyck(k):
    def rec(p, h, u):
        if len(p) == 2*k: yield tuple(p); return
        if u < k: p.append(1); yield from rec(p, h+1, u+1); p.pop()
        if h > 0: p.append(-1); yield from rec(p, h-1, u); p.pop()
    yield from rec([], 0, 0)
def heights(p):
    h = 0; out = []
    for s in p:
        h += s; out.append(h)
    return out
for k in range(1, NB//2+1):
    S = set(xz_of_core(c) for c in allcores[k]); T = set(xz_seqs(k))
    D = list(dyck(k)); H = [heights(p) for p in D]
    npairs = sum(1 for a in H for b in H if all(x <= y for x, y in zip(a, b)))
    print("  k=%d  cores=%d  distinct (x,z)-sequences from cores=%d  equals rule-generated set: %s  pairs P<=Q: %d  formula: %d" % (k, len(allcores[k]), len(S), S == T, npairs, M(k)))
    assert len(S) == len(allcores[k]) and S == T and npairs == M(k)

print("== (x,z) rule vs determinant, larger k")
cur = {(0, 1): 1}
for k in range(1, 61):
    assert sum(cur.values()) == M(k), k
    nxt = defaultdict(int)
    # children of (x,z): all (x2,z2), 0<=x2<=x+1, x2<z2<=z+1  -- use 2D prefix sums
    Z = max(z for _, z in cur) + 2
    A = [[0]*(Z+1) for _ in range(Z+1)]
    for (x, z), c in cur.items(): A[x][z] += c
    # B[x2][z2] = sum_{x>=x2-1, z>=z2-1} A[x][z]
    S2 = [[0]*(Z+2) for _ in range(Z+2)]
    for x in range(Z, -1, -1):
        for z in range(Z, -1, -1):
            S2[x][z] = A[x][z] + S2[x+1][z] + S2[x][z+1] - S2[x+1][z+1]
    for x2 in range(0, Z):
        for z2 in range(x2+1, Z+1):
            v = S2[max(x2-1, 0)][max(z2-1, 0)]
            if v: nxt[(x2, z2)] = v
    cur = nxt
print("  (x,z)-tree level sizes == C_k C_{k+2} - C_{k+1}^2 for k = 1..60: True")
