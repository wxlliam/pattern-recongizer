"""Exploration: does deleting one entry give a bijection {indecomposables of C_n} -> C_{n-1}?
And is {indecomposables starting with a descent} -> B_{n-2} via 'pattern of sigma(3..n)' a bijection?"""
from itertools import permutations
def cls(n):
    out = []
    p = []; used = [False]*(n+1)
    def ok():
        m = len(p); z = p[-1]
        if m >= 3 and p[-3] < z < p[-2]: return False
        best = 0
        for j in range(m-1):
            if p[j] > z and best > p[j]: return False
            if p[j] > best: best = p[j]
        return True
    def rec():
        if len(p) == n: out.append(tuple(p)); return
        for v in range(1, n+1):
            if not used[v]:
                p.append(v); used[v] = True
                if ok(): rec()
                p.pop(); used[v] = False
    rec(); return out
def std(w):
    s = sorted(w); return tuple(s.index(v)+1 for v in w)
def indec(p):
    m = 0
    for i in range(len(p)-1):
        m = max(m, p[i])
        if m == i+1: return False
    return True
C = {n: cls(n) for n in range(0, 11)}
for n in range(2, 11):
    A = [p for p in C[n] if indec(p)]
    Cset = set(C[n-1])
    res = {}
    cands = {
      'del first': lambda p: std(p[1:]),
      'del last': lambda p: std(p[:-1]),
      'del value 1': lambda p: std([v for v in p if v != 1]),
      'del value n': lambda p: std([v for v in p if v != len(p)]),
      'del pos 2': lambda p: std(p[:1]+p[2:]),
      'del pos n-1': lambda p: std(p[:-2]+p[-1:]),
    }
    line = f"n={n} |A|={len(A)} |C_(n-1)|={len(Cset)}"
    for name, f in cands.items():
        img = [f(p) for p in A]
        inC = all(q in Cset for q in img)
        inj = len(set(img)) == len(img)
        line += f" | {name}: inC={inC} inj={inj}"
    print(line)
    Ad = [p for p in A if p[0] > p[1]]
    B = set(q for q in C[n-2] if len(q) < 2 or q[0] < q[1])
    img = [std(p[2:]) for p in Ad]
    print(f"     |A_d|={len(Ad)} |B_(n-2)|={len(B)} tail-pattern: inB={all(q in B for q in img)} inj={len(set(img))==len(img)}")
