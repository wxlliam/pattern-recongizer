"""Scan T: spanning-tree counts (matrix-tree theorem, exact) of parametrised graph families; flag smooth counts, squares, twice-squares.
Output out/trees.jsonl"""
import json, time, itertools, math
from w2lib import *
from hunter import budget
import flint
def ntrees(V, E):
    V = list(V); idx = {v: i for i, v in enumerate(V)}; n = len(V)
    if n <= 1: return 1
    L = [[0] * (n - 1) for _ in range(n - 1)]
    for (u, v) in E:
        a, b = idx[u], idx[v]
        if a < n - 1: L[a][a] += 1
        if b < n - 1: L[b][b] += 1
        if a < n - 1 and b < n - 1: L[a][b] -= 1; L[b][a] -= 1
    return int(flint.fmpz_mat(n - 1, n - 1, [x for r in L for x in r]).det())
def induced(cells, nbrs):
    cells = set(cells); E = []
    for c in cells:
        for d in nbrs:
            c2 = tuple(a + b for a, b in zip(c, d))
            if c2 in cells: E.append((c, c2))
    return cells, E
SQ = [(1, 0), (0, 1)]; TRI = [(1, 0), (0, 1), (1, -1)]; KING = [(1, 0), (0, 1), (1, 1), (1, -1)]
def hexcells(n):  # honeycomb graph as brick wall inside a hexagon-ish strip
    return {(x, y) for x in range(2 * n + 2) for y in range(n + 1)}
FAM = {
 "grid n x n": lambda n: induced({(x, y) for x in range(n) for y in range(n)}, SQ),
 "grid n x (n+1)": lambda n: induced({(x, y) for x in range(n) for y in range(n + 1)}, SQ),
 "grid 2n x n": lambda n: induced({(x, y) for x in range(2 * n) for y in range(n)}, SQ),
 "aztec diamond cells AD(n) (dual graph)": lambda n: induced({(x, y) for x in range(-n, n) for y in range(-n, n) if abs(x + .5) + abs(y + .5) <= n}, SQ),
 "aztec diamond vertices |x|+|y|<=n": lambda n: induced({(x, y) for x in range(-n, n + 1) for y in range(-n, n + 1) if abs(x) + abs(y) <= n}, SQ),
 "odd aztec |x|+|y|<=n, x+y even king-diagonals": lambda n: induced({(x, y) for x in range(-n, n + 1) for y in range(-n, n + 1) if abs(x) + abs(y) <= n and (x + y) % 2 == 0}, [(1, 1), (1, -1)]),
 "staircase x+y<n (square)": lambda n: induced({(x, y) for x in range(n + 1) for y in range(n + 1) if x + y <= n}, SQ),
 "triangular triangle side n": lambda n: induced({(x, y) for x in range(n + 1) for y in range(n + 1) if x + y <= n}, TRI),
 "triangular rhombus n x n": lambda n: induced({(x, y) for x in range(n) for y in range(n)}, TRI),
 "triangular hexagon side n": lambda n: induced({(x, y) for x in range(-n, n + 1) for y in range(-n, n + 1) if abs(x + y) <= n}, TRI),
 "king n x n": lambda n: induced({(x, y) for x in range(n) for y in range(n)}, KING),
 "brick/honeycomb strip (2n+2) x (n+1)": lambda n: (hexcells(n), [(c, c2) for c in hexcells(n) for c2 in [(c[0] + 1, c[1])] if c2 in hexcells(n)] + [(c, (c[0], c[1] + 1)) for c in hexcells(n) if (c[0] + c[1]) % 2 == 0 and (c[0], c[1] + 1) in hexcells(n)]),
 "torus C_n x C_n": lambda n: ({(x, y) for x in range(n) for y in range(n)}, [((x, y), ((x + 1) % n, y)) for x in range(n) for y in range(n)] + [((x, y), (x, (y + 1) % n)) for x in range(n) for y in range(n)]) if n >= 3 else (set([0]), []),
 "cylinder C_n x P_n": lambda n: ({(x, y) for x in range(n) for y in range(n)}, [((x, y), ((x + 1) % n, y)) for x in range(n) for y in range(n)] + [((x, y), (x, y + 1)) for x in range(n) for y in range(n - 1)]) if n >= 3 else (set([0]), []),
 "cylinder C_2n x P_n": lambda n: ({(x, y) for x in range(2 * n) for y in range(n)}, [((x, y), ((x + 1) % (2 * n), y)) for x in range(2 * n) for y in range(n)] + [((x, y), (x, y + 1)) for x in range(2 * n) for y in range(n - 1)]) if n >= 2 else (set([0]), []),
 "moebius ladder 2n": lambda n: (set(range(2 * n)), [(i, (i + 1) % (2 * n)) for i in range(2 * n)] + [(i, i + n) for i in range(n)]) if n >= 2 else (set([0]), []),
 "hypercube Q_n": lambda n: (set(range(2 ** n)), [(v, v ^ (1 << k)) for v in range(2 ** n) for k in range(n) if not v >> k & 1]),
 "K_n x K_n rook": lambda n: ({(x, y) for x in range(n) for y in range(n)}, [((x, y), (x2, y)) for x in range(n) for x2 in range(x + 1, n) for y in range(n)] + [((x, y), (x, y2)) for x in range(n) for y in range(n) for y2 in range(y + 1, n)]),
 "Johnson J(n,2) triangular graph": lambda n: (set(itertools.combinations(range(n), 2)), [(a, b) for a in itertools.combinations(range(n), 2) for b in itertools.combinations(range(n), 2) if a < b and len(set(a) & set(b)) == 1]),
 "Kneser K(n,2)": lambda n: (set(itertools.combinations(range(n), 2)), [(a, b) for a in itertools.combinations(range(n), 2) for b in itertools.combinations(range(n), 2) if a < b and not set(a) & set(b)]) if n >= 5 else (set([0]), []),
 "K_n minus perfect matching (cocktail party 2n)": lambda n: (set(range(2 * n)), [(a, b) for a in range(2 * n) for b in range(a + 1, 2 * n) if b != a + n]),
 "K_{n,n} minus perfect matching (crown)": lambda n: (set(range(2 * n)), [(a, n + b) for a in range(n) for b in range(n) if a != b]) if n >= 3 else (set([0]), []),
 "threshold: half graph n": lambda n: (set(range(2 * n)), [(a, n + b) for a in range(n) for b in range(n) if a <= b]),
 "wheel W_n": lambda n: (set(range(n + 1)), [(i, (i + 1) % n) for i in range(n)] + [(i, n) for i in range(n)]) if n >= 3 else (set([0]), []),
 "square of cycle C_n^2": lambda n: (set(range(n)), [(i, (i + 1) % n) for i in range(n)] + [(i, (i + 2) % n) for i in range(n)]) if n >= 5 else (set([0]), []),
 "prism C_n x K_2": lambda n: (set(range(2 * n)), [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % n) for i in range(n)] + [(i, n + i) for i in range(n)]) if n >= 3 else (set([0]), []),
 "grid 3 x n": lambda n: induced({(x, y) for x in range(3) for y in range(n)}, SQ),
 "triangular strip 3 x n": lambda n: induced({(x, y) for x in range(3) for y in range(n)}, TRI),
 "square grid with diagonal half x<=y": lambda n: induced({(x, y) for x in range(n + 1) for y in range(n + 1) if x <= y}, SQ),
 "P_n x P_n x P_2": lambda n: induced({(x, y, z) for x in range(n) for y in range(n) for z in range(2)}, [(1, 0, 0), (0, 1, 0), (0, 0, 1)]),
 "P_n^3 cube": lambda n: induced({(x, y, z) for x in range(n) for y in range(n) for z in range(n)}, [(1, 0, 0), (0, 1, 0), (0, 0, 1)]) if n <= 7 else (set([0]), []),
}
def issq(v): return v >= 0 and math.isqrt(v) ** 2 == v
if __name__ == "__main__":
    t0 = time.time()
    with budget("S2-round", "wave2 spanning-tree scan: 31 parametrised graph families, matrix-tree theorem") as bud, open("out/trees.jsonl", "w") as fo:
        for name, f in FAM.items():
            vals = []; sizes = []
            for n in range(2, 13):
                V, E = f(n)
                if len(V) > 700: break
                vals.append(ntrees(V, E)); sizes.append(len(V))
            big = [(n, v) for n, v in zip(range(2, 99), vals) if v > 10 ** 6]
            smooth = bool(big) and all(is_smooth(v, max(30, 3 * s ** 0.5 + 10)) for (n, v), s in zip(zip(range(2, 99), vals), sizes) if v > 1)
            sq = sum(issq(v) for n, v in big); sq2 = sum(v % 2 == 0 and issq(v // 2) for n, v in big)
            sqn = sum(any(v % k == 0 and issq(v // k) for k in (n, n + 1, 2 * n, n * n, 3, 3 * n, 2 * n + 1)) for n, v in big)
            rec = {"family": name, "n0": 2, "sizes": sizes, "vals": [str(v) for v in vals], "smooth": smooth, "n_big": len(big), "squares": sq, "twice_squares": sq2, "k_times_square": sqn,
                   "fact": [fstr(v, 3000) for v in vals[:9]]}
            fo.write(json.dumps(rec) + "\n")
            print(name, "| n<=", 1 + len(vals), "| smooth", smooth, "| sq", sq, "2sq", sq2, "ksq", sqn, "of", len(big), "|", rec["fact"][3:7])
        bud["raw_hypotheses"] = len(FAM) * 3
    print(f"trees {time.time()-t0:.0f}s")
