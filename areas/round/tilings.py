"""Prong A engine: perfect matchings of subgraphs of the square grid by a Kasteleyn-signed determinant.

A region is a set of lattice points (x, y) (= cells for domino tilings) plus an optional
edge filter (for brick-wall = honeycomb graphs, i.e. lozenge tilings).
Sign rule: horizontal edges +1; vertical edge (x,y)-(x,y+1) gets (-1)^(number of region
points strictly left of x in row y).  This is the standard Kasteleyn signing of Z^2
corrected for every deleted vertex (so regions with holes are counted correctly);
verified against brute force in selftest().
"""
import sys, itertools, random
from pathlib import Path
import flint


def matchings(cells, edge_ok=None):
    cells = set(cells)
    B = sorted(c for c in cells if (c[0] + c[1]) % 2 == 0)
    W = sorted(c for c in cells if (c[0] + c[1]) % 2 == 1)
    if len(B) != len(W): return 0
    n = len(B)
    if n == 0: return 1
    wi = {c: i for i, c in enumerate(W)}
    rows = {}
    for (x, y) in cells: rows.setdefault(y, []).append(x)
    left = {}
    for y, xs in rows.items():
        xs.sort()
        for k, x in enumerate(xs): left[(x, y)] = k
    M = flint.fmpz_mat(n, n)
    for i, (x, y) in enumerate(B):
        for (u, v) in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (u, v) in wi and (edge_ok is None or edge_ok((x, y), (u, v))):
                if v == y: s = 1
                else:
                    lo = (x, min(y, v))
                    s = -1 if left[lo] % 2 else 1
                M[i, wi[(u, v)]] = s
    return abs(int(M.det()))


def brute(cells, edge_ok=None):
    cells = frozenset(cells)
    def rec(rem):
        if not rem: return 1
        c = min(rem); x, y = c; tot = 0
        for nb in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)):
            if nb in rem and (edge_ok is None or edge_ok(c, nb)):
                tot += rec(rem - {c, nb})
        return tot
    return rec(cells)


def brick_ok(p, q):
    """Brick-wall (honeycomb) edge filter: keep all horizontal edges, vertical edge (x,y)-(x,y+1) iff x+y even."""
    if p[1] == q[1]: return True
    lo = p if p[1] < q[1] else q
    return (lo[0] + lo[1]) % 2 == 0


def aztec(n):
    return {(x, y) for x in range(-n, n) for y in range(-n, n) if abs(x + .5) + abs(y + .5) <= n}


def hexagon_brick(a, b, c):
    """Honeycomb region dual to the a x b x c hexagon, as plane partitions are awkward here we
    build it from lozenge geometry: triangles U(i,j), D(i,j) of the rhombus grid; U(i,j) -> point (2i+j... )"""
    # triangular lattice in skew coords; unit rhombus (i,j) = U(i,j) + D(i,j).
    # hexagon with sides a,b,c: points (i,j) with 0<=i<a+b... use region: 0 <= i < a+c, 0 <= j < b+c, with corners cut:
    # keep triangles with  c <= i+j(+1 for D) <= a+b+c ... standard: U(i,j) present iff i+j >= c and i+j <= a+b+c-1... (see tri_region)
    return tri_region(lambda kind, i, j: 0 <= i < a + c and 0 <= j < b + c and
                      (i + j >= c if kind == 'U' else i + j >= c - 1 + 0) and
                      (i + j <= a + b + c - 1 - 0 if kind == 'U' else i + j <= a + b + c - 2)
                      and not (kind == 'D' and i + j < c - 1 + 1 - 1) , a + c, b + c)


def tri_region(pred, I, J):
    """Triangles of the rhombus grid 0<=i<I, 0<=j<J selected by pred(kind,i,j), mapped to brick-wall points:
    U(i,j) -> (2i + j, j) ... we use the map U(i,j) -> (2*i + j, j), D(i,j) -> (2*i + j + 1, j).
    Adjacencies: U(i,j)-D(i,j) horizontal; U(i,j)-D(i-1,j) horizontal; U(i,j)-D(i,j-1): (2i+j, j) vs (2i+j, j-1) vertical."""
    pts = set()
    for i in range(-1, I + 1):
        for j in range(-1, J + 1):
            if pred('U', i, j): pts.add((2 * i + j, j))
            if pred('D', i, j): pts.add((2 * i + j + 1, j))
    return pts


def tri_ok(p, q):
    """vertical edge allowed iff the upper point is a U triangle: U(i,j)=(2i+j,j) has x-y even."""
    if p[1] == q[1]: return True
    hi = p if p[1] > q[1] else q
    return (hi[0] - hi[1]) % 2 == 0


def hexagon(a, b, c):
    # rhombus grid (a+c) x (b+c); cut two opposite corners of size c:
    # U(i,j) lower-left triangle of rhombus (i,j): inside iff i+j >= c and i+j <= a+b+c-1
    # D(i,j) upper-right triangle: inside iff i+j >= c-1 and i+j <= a+b+c-2
    def pred(kind, i, j):
        if not (0 <= i < a + c and 0 <= j < b + c): return False
        s = i + j
        return (c <= s <= a + b + c - 1) if kind == 'U' else (c - 1 <= s <= a + b + c - 2)
    return tri_region(pred, a + c, b + c)


def macmahon(a, b, c):
    from fractions import Fraction
    r = Fraction(1)
    for i in range(1, a + 1):
        for j in range(1, b + 1):
            for k in range(1, c + 1):
                r *= Fraction(i + j + k - 1, i + j + k - 2)
    return int(r)


def selftest():
    for n in range(1, 8):
        assert matchings(aztec(n)) == 2 ** (n * (n + 1) // 2), n
    for a, b, c in [(1, 1, 1), (2, 2, 2), (2, 3, 4), (3, 3, 3), (4, 2, 5), (5, 5, 5)]:
        assert matchings(hexagon(a, b, c), tri_ok) == macmahon(a, b, c), (a, b, c, matchings(hexagon(a, b, c), tri_ok), macmahon(a, b, c))
    rng = random.Random(1)
    for trial in range(300):
        w, h = rng.randint(2, 6), rng.randint(2, 5)
        cells = {(x, y) for x in range(w) for y in range(h) if rng.random() < 0.85}
        assert matchings(cells) == brute(cells), cells
        assert matchings(cells, tri_ok) == brute(cells, tri_ok), cells
    # rectangles 2 x n -> Fibonacci, 8x8 -> 12988816
    assert matchings({(x, y) for x in range(8) for y in range(8)}) == 12988816
    print("tilings selftest ok: Aztec 2^(n(n+1)/2) n<=7, MacMahon boxes, 600 random holey regions vs brute force, 8x8")


if __name__ == "__main__":
    selftest()
