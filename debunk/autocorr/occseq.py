# Test: is the multiset over x of occurrence-set sequences (O(x), O(Gx), ..., O(G^T x)) determined by AC(B)?
import sys, itertools, collections
from iso import G, ac
def occ(x, n, B):
    r = len(B); return tuple(s for s in range(n) if all(x[(s+k) % n] == B[k] for k in range(r)))
rmax, nmax = int(sys.argv[1]), int(sys.argv[2])
for r in range(2, rmax+1):
    for n in range(r+1, nmax+1):
        cls = collections.defaultdict(list)
        for B in itertools.product((0,1), repeat=r):
            if B[0]: cls[ac(B)].append(B)
        for a, Bs in cls.items():
            if len(Bs) < 2: continue
            out = []
            for T in (0, 1, 2, 3, 2*n):
                sigs = set()
                for B in Bs:
                    c = collections.Counter()
                    for x in itertools.product((0,1), repeat=n):
                        seq = []; y = x
                        for t in range(T+1):
                            seq.append(occ(y, n, B)); y = G(y, n, B)
                        c[tuple(seq)] += 1
                    sigs.add(frozenset(c.items()))
                out.append(len(sigs))
            print(f"r={r} n={n} AC={a} words={len(Bs)} distinct distributions of (O_0..O_T) for T=0,1,2,3,2n: {out}", flush=True)
