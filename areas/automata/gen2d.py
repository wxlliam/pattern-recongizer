"""2D single-seed sequences with numpy.

Lattices / neighbourhoods (offset lists):
  vn   square, 4 neighbours          moore  square, 8 neighbours
  hex  triangular lattice (6 neighbours), embedded in Z^2 with offsets (+-1,0),(0,+-1),(1,1),(-1,-1)
  tri  honeycomb-dual: triangular cells, 3 edge-neighbours; embedded as Z^2 with parity:
       cell (i,j): neighbours (i,j-1),(i,j+1) and (i+1,j) if (i+j) even else (i-1,j)
Rule: outer-totalistic, birth set B (subset of 1..k), survival set S (subset of 0..k).
"accumulating": S = all (once on stays on).
Returns pop[n] for n = 0..T from the given seed (list of (i,j)).
"""
import sys, json, itertools
import numpy as np

NB = {"vn": [(1,0),(-1,0),(0,1),(0,-1)],
      "moore": [(a,b) for a in (-1,0,1) for b in (-1,0,1) if (a,b)!=(0,0)],
      "hex": [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1)]}

def shift(a, di, dj):
    out = np.zeros_like(a)
    n, m = a.shape
    si = slice(max(di,0), n+min(di,0)); so = slice(max(-di,0), n+min(-di,0))
    sj = slice(max(dj,0), m+min(dj,0)); sp = slice(max(-dj,0), m+min(-dj,0))
    out[so, sp] = a[si, sj]
    return out

def run(lattice, B, S, T, seed=((0,0),)):
    W = 2*T + 7
    a = np.zeros((W, W), dtype=np.int8)
    c = W // 2
    if lattice == "tri" and c % 2: c += 1
    for (i,j) in seed: a[c+i, c+j] = 1
    k = 3 if lattice == "tri" else len(NB[lattice])
    bt = np.zeros(k+1, dtype=np.int8); st = np.zeros(k+1, dtype=np.int8)
    for b in B: bt[b] = 1
    for s in S: st[s] = 1
    if lattice == "tri":
        ii, jj = np.indices((W, W)); even = ((ii + jj) % 2 == 0)
    pop = [int(a.sum())]
    for t in range(T):
        if lattice == "tri":
            s = shift(a,0,1) + shift(a,0,-1) + np.where(even, shift(a,1,0), shift(a,-1,0))
        else:
            s = sum(shift(a,di,dj) for di,dj in NB[lattice])
        a = np.where(a == 1, st[s], bt[s]).astype(np.int8)
        pop.append(int(a.sum()))
    return pop

def subsets(lo, hi):
    items = list(range(lo, hi+1))
    for r in range(len(items)+1):
        for c in itertools.combinations(items, r): yield c

if __name__ == "__main__":
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 64
    out = {}
    for lat, k in (("vn",4),("moore",8),("hex",6),("tri",3)):
        for B in subsets(1, k):
            if not B: continue
            nm = "".join(map(str,B))
            # accumulating
            out[f"{lat}.B{nm}.acc"] = run(lat, B, range(k+1), T)
            # no survival ("B/"), and life-like totalistic variants: S = B (pure totalistic on outer sum)
            out[f"{lat}.B{nm}.S"] = run(lat, B, (), T)
            out[f"{lat}.B{nm}.S{nm}"] = run(lat, B, B, T)
    # totalistic including centre (sum of k+1 cells in set C): B = C, S = {c-1}
    for lat, k in (("vn",4),("moore",8),("hex",6)):
        for C in subsets(1, k+1):
            if not C: continue
            nm = "".join(map(str,C))
            out[f"{lat}.T{nm}"] = run(lat, [c for c in C if c<=k], [c-1 for c in C], T)
    json.dump(out, open(f"data/seq2d_{T}.json","w"))
    print(len(out))
