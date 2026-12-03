"""Abelian sandpiles (n chips at one site), rotor-router aggregation.  Exact, dict-based.

Graphs (vertex, neighbour list); a vertex topples when chips >= degree, sending one chip to each neighbour.
  Z      integers                       Z2     square lattice
  hexl   triangular lattice (deg 6)     honey  honeycomb (deg 3), brick-wall embedding
  ladder Z x {0,1} (deg 3)              comb   backbone Z x {0}, teeth Z x Z (deg 4 on backbone, 2 elsewhere... see nb)
  tree3  infinite 3-regular tree (root = any vertex), vertices are words
By the abelian property the stabilisation of n chips at the origin is obtained from that of n-1 by adding one chip.
Sequences, n = 1..N:
  topp[n]  total number of topplings to stabilise n chips at origin
  supp[n]  number of sites holding >= 1 chip at the end
  vis[n]   number of sites that ever held a chip (support of final config union toppled sites)
  orig[n]  number of chips at the origin at the end
  otop[n]  number of times the origin topples
"""
import sys, json

def nb_Z(v): return [v-1, v+1]
def nb_Z2(v): x,y=v; return [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
def nb_hexl(v): x,y=v; return [(x+1,y),(x-1,y),(x,y+1),(x,y-1),(x+1,y+1),(x-1,y-1)]
def nb_honey(v):
    x,y=v
    return [(x-1,y),(x+1,y),(x,y+1) if (x+y)%2==0 else (x,y-1)]
def nb_ladder(v): x,y=v; return [(x-1,y),(x+1,y),(x,1-y)]
def nb_comb(v):
    # comb lattice: backbone y=0 (neighbours left,right,up,down), teeth: only up/down
    x,y=v
    return [(x-1,0),(x+1,0),(x,1),(x,-1)] if y==0 else [(x,y+1),(x,y-1)]
def nb_halfcomb(v):
    # one-sided comb: backbone y=0 has left,right,up (deg 3); teeth y>0 have up/down
    x,y=v
    return [(x-1,0),(x+1,0),(x,1)] if y==0 else [(x,y+1),(x,y-1)]
def nb_tree3(v):
    # 3-regular tree: root () has children (0,),(1,),(2,); others have parent + 2 children
    if v == (): return [(0,),(1,),(2,)]
    return [v[:-1], v+(0,), v+(1,)]
GRAPHS = {"Z":(nb_Z,0),"Z2":(nb_Z2,(0,0)),"hexl":(nb_hexl,(0,0)),"honey":(nb_honey,(0,0)),
          "ladder":(nb_ladder,(0,0)),"comb":(nb_comb,(0,0)),"halfcomb":(nb_halfcomb,(0,0)),"tree3":(nb_tree3,())}

def pile(graph, N):
    nb, o = GRAPHS[graph]
    cfg = {}; visited = {o}; ncache = {}
    topp=[0]; supp=[0]; vis=[0]; orig=[0]; otop=[0]
    total = 0; ot = 0; support = 0
    for n in range(1, N+1):
        c = cfg.get(o, 0)
        if c == 0: support += 1
        cfg[o] = c + 1
        stack = [o]
        while stack:
            v = stack.pop()
            ns = ncache.get(v)
            if ns is None: ns = ncache[v] = nb(v)
            d = len(ns); c = cfg.get(v, 0)
            if c < d: continue
            k = c // d
            total += k
            if v == o: ot += k
            cfg[v] = c - k*d
            if c - k*d == 0: support -= 1
            for w in ns:
                cw = cfg.get(w, 0)
                if cw == 0: support += 1; visited.add(w)
                cfg[w] = cw + k
                if cw + k >= (len(ncache[w]) if w in ncache else len(nb(w))): stack.append(w)
        topp.append(total); supp.append(support); vis.append(len(visited)); orig.append(cfg.get(o,0)); otop.append(ot)
    return dict(topp=topp, supp=supp, vis=vis, orig=orig, otop=otop)

def rotor(graph, N):
    """Rotor-router aggregation: particles start at origin one at a time; at an occupied site the rotor
    advances to the next neighbour in the fixed cyclic order of the neighbour list (first use = index 0)
    and the particle moves there; it stops at the first unoccupied site.
    steps[n] = total number of moves made by the first n particles; last[n] = moves by particle n."""
    nb, o = GRAPHS[graph]
    occ = set(); rot = {}
    steps=[0]; last=[0]; tot=0
    for n in range(1, N+1):
        v = o; s = 0
        while v in occ:
            ns = nb(v); r = rot.get(v, 0)
            rot[v] = (r + 1) % len(ns)
            v = ns[r]; s += 1
        occ.add(v); tot += s
        steps.append(tot); last.append(s)
    return dict(steps=steps, last=last)

def parallel_cycle(n):
    """Parallel chip-firing on the cycle C_n (each vertex with >= 2 chips fires one to each neighbour, all at once).
    Over all 3^n configurations with entries in {0,1,2,3}?  Too big; use entries {0,1,2}: returns
    (number of distinct eventual periods, max period, number of configurations that are eventually fixed)."""
    import itertools
    periods = {}
    fixed = 0
    for cfg in itertools.product(range(3), repeat=n):
        seen = {}; c = cfg; t = 0
        while c not in seen:
            seen[c] = t; t += 1
            f = [1 if x >= 2 else 0 for x in c]
            c = tuple(c[i] - 2*f[i] + f[i-1] + f[(i+1) % n] for i in range(n))
        p = t - seen[c]
        periods[p] = periods.get(p, 0) + 1
        if p == 1: fixed += 1
    return periods

if __name__ == "__main__":
    out = {}
    lim = {"Z":400,"Z2":1500,"hexl":1500,"honey":1200,"ladder":400,"comb":800,"halfcomb":800,"tree3":300}
    for g, N in lim.items():
        d = pile(g, N)
        for k, v in d.items(): out[f"pile.{g}.{k}"] = v
        print(g, d["topp"][:12], d["supp"][:12], flush=True)
    for g, N in {"Z":300,"Z2":3000,"hexl":3000,"honey":3000,"ladder":300,"comb":2000,"halfcomb":2000}.items():
        d = rotor(g, N)
        for k, v in d.items(): out[f"rotor.{g}.{k}"] = v
        print("rotor", g, d["last"][:16], flush=True)
    json.dump(out, open("data/seqpile.json","w"))
