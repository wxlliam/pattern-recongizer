"""Scan E: (1) pieces of Aztec diamonds cut by axis-parallel and zigzag (diagonal) lines through or next to the centre
(half / quarter / 'quartered' / triangle regions), (2) fortress-type regions of the square-octagon (4-8-8) graph.
Counts by Kasteleyn determinant (wave-1 tilings.matchings).  Flags smooth counts and compares odd parts with the
product sequences of the T+-H cluster (A = A059490, B = odd part of A059488, X, C, E, s, s', J1).   Output out/tilings2.jsonl"""
import json, time, itertools, math
from w2lib import *
import tilings
from hunter import budget
from fractions import Fraction as F
def odd(v):
    v = abs(v)
    while v and v % 2 == 0: v //= 2
    return v
def targets(N=9):
    def df(m):
        r = 1
        while m > 1: r *= m; m -= 2
        return r
    RA = lambda m: F(df(4 * m - 3), df(2 * m - 3) * df(2 * m - 1))
    RB = lambda k: F(math.comb(4 * k, 2 * k), math.comb(2 * k, k))
    A = [F(1)]; B = [F(1)]
    for m in range(1, N + 1): A.append(A[-1] * RA(m)); B.append(B[-1] * RB(m))
    s = [F(1)]; sp = [F(1)]
    for k in range(N): s.append(s[-1] * RA(2 * k + 2)); sp.append(sp[-1] * RA(2 * k + 1))
    J1 = [F(3)]
    for k in range(N): J1.append(J1[-1] * F(df(8 * k + 11), (8 * k + 9) * df(4 * k + 5) * df(4 * k + 3)))
    X = [s[n // 2] * J1[(n + 1) // 2 - 1] for n in range(1, N + 1)]
    T = {"A059490": A, "B(odd A059488)": B, "s": s, "s'": sp, "J1": J1, "X": X,
         "C": [1, 1, 7, 147, 14553, 5054049, 7747696671, 43604271643075], "E": [3, 21, 539, 53361, 20711691, 31750364789, 192987376377939]}
    return {k: [odd(int(v)) for v in vs] for k, vs in T.items()}
def match_targets(vals, T):
    o = [odd(v) for v in vals]
    out = []
    for k, t in T.items():
        tt = [x for x in t if x > 100]
        for st in range(len(tt) - 2):
            w = tt[st:st + 3]
            for i in range(len(o) - 2):
                if o[i:i + 3] == w: out.append(k)
    return sorted(set(out))
def aztec_piece(n, cuts):
    cells = set()
    for x in range(-n, n):
        for y in range(-n, n):
            if abs(x + .5) + abs(y + .5) > n: continue
            if all(c(x, y) for c in cuts): cells.add((x, y))
    return cells
CUT1 = {"-": None, "y>=x-1": lambda x, y: y >= x - 1, "y>=x": lambda x, y: y >= x, "y>=x+1": lambda x, y: y >= x + 1}
CUT2 = {"-": None, "y>=-x-2": lambda x, y: y >= -x - 2, "y>=-x-1": lambda x, y: y >= -x - 1, "y>=-x": lambda x, y: y >= -x}
CUT3 = {"-": None, "x>=-1": lambda x, y: x >= -1, "x>=0": lambda x, y: x >= 0, "x>=1": lambda x, y: x >= 1}
CUT4 = {"-": None, "y>=-1": lambda x, y: y >= -1, "y>=0": lambda x, y: y >= 0, "y>=1": lambda x, y: y >= 1}
# ---- fortress: 4-8-8 graph embedded in Z^2: city (k,l) = 2x2 block at (3k,3l); road E: (3k+1,3l)-(3k+2,3l)-(3k+2,3l+1)-(3k+3,3l+1); road N: (3k+1,3l+1)-(3k+1,3l+2)-(3k,3l+2)-(3k,3l+3)
def fortress(cities, drop=()):
    cities = set(cities); V = set(); E = set()
    def e(p, q): E.add(frozenset((p, q)))
    for (k, l) in cities:
        blk = [(3 * k, 3 * l), (3 * k + 1, 3 * l), (3 * k + 1, 3 * l + 1), (3 * k, 3 * l + 1)]
        V.update(blk)
        for i in range(4): e(blk[i], blk[(i + 1) % 4])
        if (k + 1, l) in cities:
            path = [(3 * k + 1, 3 * l), (3 * k + 2, 3 * l), (3 * k + 2, 3 * l + 1), (3 * k + 3, 3 * l + 1)]
            V.update(path); [e(path[i], path[i + 1]) for i in range(3)]
        if (k, l + 1) in cities:
            path = [(3 * k + 1, 3 * l + 1), (3 * k + 1, 3 * l + 2), (3 * k, 3 * l + 2), (3 * k, 3 * l + 3)]
            V.update(path); [e(path[i], path[i + 1]) for i in range(3)]
    V -= set(drop)
    return V, (lambda p, q: frozenset((p, q)) in E)
def corner_vertices(cities):
    """city-vertices whose road is missing (degree 2), listed by side: the road-less corner of each boundary city."""
    cities = set(cities); out = {"E": [], "N": [], "W": [], "S": []}
    for (k, l) in cities:
        if (k + 1, l) not in cities: out["E"].append((3 * k + 1, 3 * l))
        if (k, l + 1) not in cities: out["N"].append((3 * k + 1, 3 * l + 1))
        if (k - 1, l) not in cities: out["W"].append((3 * k, 3 * l + 1))
        if (k, l - 1) not in cities: out["S"].append((3 * k, 3 * l))
    return out
if __name__ == "__main__":
    t0 = time.time(); T = targets(); raw = 0
    assert tilings.matchings(*fortress({(0, 0)})) == 2 and tilings.matchings(*fortress({(0, 0), (1, 0)})) == tilings.brute(*fortress({(0, 0), (1, 0)}))
    V, ok = fortress({(k, l) for k in range(2) for l in range(2)}); assert tilings.matchings(V, ok) == tilings.brute(V, ok)
    with budget("S2-round", "wave2 tilings2: Aztec-diamond pieces (256 cut combinations) + fortress/square-octagon regions") as bud, open("out/tilings2.jsonl", "w") as fo:
        seen = {}
        for (n1, c1), (n2, c2), (n3, c3), (n4, c4) in itertools.product(CUT1.items(), CUT2.items(), CUT3.items(), CUT4.items()):
            cuts = [c for c in (c1, c2, c3, c4) if c]
            if not cuts: continue
            raw += 1
            vals = [tilings.matchings(aztec_piece(n, cuts)) for n in range(2, 12)]
            if sum(v > 0 for v in vals) < 5: continue
            key = tuple(vals)
            if key in seen: continue
            seen[key] = 1
            nz = [(n, v) for n, v in zip(range(2, 12), vals) if v > 0]
            smooth = all(is_smooth(v, 4 * n + 12) for n, v in nz) and sum(v > 10 ** 6 for n, v in nz) >= 3
            m = match_targets(vals, T)
            fo.write(json.dumps({"kind": "aztec-piece", "cuts": [n1, n2, n3, n4], "n0": 2, "vals": [str(v) for v in vals], "smooth": smooth, "matches": m}) + "\n")
            if smooth or m: print("AZTEC", [n1, n2, n3, n4], "smooth" if smooth else "", m, [fstr(v, 300) for v in vals[3:8]], flush=True)
        # fortress scans
        shapes = {"square n x n": lambda n: {(k, l) for k in range(n) for l in range(n)},
                  "rect n x (n+1)": lambda n: {(k, l) for k in range(n) for l in range(n + 1)},
                  "rect n x 2n": lambda n: {(k, l) for k in range(n) for l in range(2 * n)},
                  "diamond |k|+|l|<n": lambda n: {(k, l) for k in range(-n, n + 1) for l in range(-n, n + 1) if abs(k) + abs(l) < n},
                  "aztec-cities": lambda n: {(k, l) for k in range(-n, n) for l in range(-n, n) if abs(k + .5) + abs(l + .5) <= n},
                  "staircase k+l<n": lambda n: {(k, l) for k in range(n) for l in range(n) if k + l < n}}
        for sname, sh in shapes.items():
            for dropset in ["", "E", "N", "EN", "EW", "NS", "ENWS", "E-alt", "ENWS-alt", "EW-alt", "ENWS-alt2"]:
                raw += 1; vals = []
                for n in range(1, 9):
                    c = sh(n)
                    if len(c) > 110: break
                    cv = corner_vertices(c); drop = []
                    sides = dropset.split("-")[0]
                    for sd in sides:
                        lst = sorted(cv[sd])
                        if dropset.endswith("alt"): lst = lst[0::2]
                        elif dropset.endswith("alt2"): lst = lst[1::2]
                        drop += lst
                    V, ok = fortress(c, drop)
                    vals.append(tilings.matchings(V, ok))
                nz = [v for v in vals if v > 0]
                if len(nz) < 4: continue
                smooth = all(is_smooth(v, 30) for v in nz) and sum(v > 10 ** 5 for v in nz) >= 3
                fo.write(json.dumps({"kind": "fortress", "shape": sname, "drop": dropset, "n0": 1, "vals": [str(v) for v in vals], "smooth": smooth}) + "\n")
                print("FORT", sname, "| drop", dropset or "none", "| smooth" if smooth else "|", [fstr(v, 2000) for v in vals[:8]], flush=True)
        bud["raw_hypotheses"] = raw
    print(f"tilings2 raw {raw} {time.time()-t0:.0f}s")
