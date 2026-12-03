# canonical forms of functional graphs of G_B, and of the graph restricted to G^k(X); independent python implementation
import sys, itertools, collections
def G(x, n, B):
    r = len(B); y = list(x)
    for i in range(n):
        if all(x[(i+1+k) % n] == B[k] for k in range(r)): y[i] ^= 1
    return tuple(y)
def ac(B):
    r = len(B); return tuple(k for k in range(r) if B[k:] == B[:r-k])
def build(n, B):
    states = list(itertools.product((0,1), repeat=n)); idx = {s:i for i,s in enumerate(states)}
    return [idx[G(s, n, B)] for s in states]
def canon(f, alive):
    # f: successor list; alive: set of nodes closed under f. canonical form of functional graph on alive
    N = len(f); children = collections.defaultdict(list); indeg = collections.Counter()
    for x in alive: children[f[x]].append(x); indeg[f[x]] += 1
    # find cyclic nodes
    deg = {x: indeg[x] for x in alive}; stack = [x for x in alive if deg[x] == 0]; removed = set()
    order = []
    while stack:
        x = stack.pop(); removed.add(x); order.append(x); y = f[x]; deg[y] -= 1
        if deg[y] == 0: stack.append(y)
    cyc = alive - removed
    ids = {}; 
    def intern(t):
        if t not in ids: ids[t] = len(ids)
        return ids[t]
    th = {}
    for x in order:  # children processed before parents (kahn order)
        th[x] = intern(tuple(sorted(th[c] for c in children[x])))
    seen = set(); cycles = []
    for x in cyc:
        if x in seen: continue
        seq = []; y = x
        while y not in seen:
            seen.add(y); seq.append(intern(tuple(sorted(th[c] for c in children[y] if c not in cyc)))); y = f[y]
        L = len(seq); best = min(tuple(seq[i:] + seq[:i]) for i in range(L)); cycles.append(best)
    # canonical: need id-independent form: expand ids to nested tuples lazily -> use a structural string
    inv = {v:k for k,v in ids.items()}
    memo = {}
    def expand(i):
        if i not in memo: memo[i] = '(' + ''.join(sorted(expand(j) for j in inv[i])) + ')'
        return memo[i]
    cs = []
    for c in cycles:
        e = [expand(i) for i in c]; L = len(e); cs.append(min('|'.join(e[i:] + e[:i]) for i in range(L)))
    return tuple(sorted(cs))
def image(f, alive):
    return {f[x] for x in alive}
if __name__ == '__main__':
    rmax = int(sys.argv[1]); nmax = int(sys.argv[2])
    for r in range(2, rmax+1):
        for n in range(r+1, nmax+1):
            cls = collections.defaultdict(list)
            for B in itertools.product((0,1), repeat=r):
                if B[0] == 0: continue  # complement symmetry
                cls[ac(B)].append(B)
            for a, Bs in cls.items():
                if len(Bs) < 2: continue
                res = collections.defaultdict(list)
                for B in Bs:
                    f = build(n, B); alive = set(range(len(f))); cf = []
                    for k in range(4):
                        cf.append(hash(canon(f, alive))); alive = image(f, alive)
                    res[tuple(cf)].append(''.join(map(str, B)))
                levels = [len({k[i] for k in res}) for i in range(4)]
                print(f"r={r} n={n} AC={a} words={len(Bs)} distinct iso classes of G on X, G(X), G^2(X), G^3(X): {levels}", flush=True)
