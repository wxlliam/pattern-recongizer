# compare, for small n, the SET of ascent sequences avoiding vincular 02-1 with sets avoiding classical patterns
import itertools, sys
def asc_seqs(n):
    def rec(w, asc):
        if len(w) == n: yield tuple(w); return
        for v in range(asc+2):
            w.append(v); yield from rec(w, asc + (v > w[-2])); w.pop()
    yield from rec([0], 0)
def has_classical(w, p):
    k = len(p)
    for idx in itertools.combinations(range(len(w)), k):
        v = [w[i] for i in idx]
        if all((v[a] < v[b]) == (p[a] < p[b]) and (v[a] == v[b]) == (p[a] == p[b]) for a in range(k) for b in range(a+1, k)): return True
    return False
def has_021v(w):
    return any(w[i] < w[k] < w[i+1] for i in range(len(w)-1) for k in range(i+2, len(w)))
def has_012c(w):
    return any(w[i] < w[i+1] < w[i+2] for i in range(len(w)-2))
for n in range(1, 10):
    S = list(asc_seqs(n))
    V = {w for w in S if not has_021v(w)}
    out = {'n': n, '02-1': len(V), '02-1&012c': sum(1 for w in V if not has_012c(w))}
    for p in [(2,0,1), (2,1,0), (0,2,1)]:
        P = {w for w in S if not has_classical(w, p)}
        out[''.join(map(str,p))] = (len(P), P == V, sum(1 for w in P if not has_012c(w)))
    print(out)
