"""Prong A scan 3: lozenge tilings of hexagons H(a,b,c) (sides functions of n) with one up- and one down-pointing unit
triangle removed at landmark positions near the centre.  Triangles: U(i,j), D(i,j) = the two halves of rhombus (i,j) of the
(a+c) x (b+c) rhombus grid (see tilings.hexagon)."""
import sys, json, itertools, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from tilings import matchings, hexagon, tri_ok, macmahon
from detscan import lpf
U = lambda i, j: (2 * i + j, j)
D = lambda i, j: (2 * i + j + 1, j)
SH = {"n,n,n": lambda n: (n, n, n), "n,n,n+1": lambda n: (n, n, n + 1), "n+1,n,n": lambda n: (n + 1, n, n), "n,n+1,n+1": lambda n: (n, n + 1, n + 1),
      "n,n,2": lambda n: (n, n, 2), "n,n,3": lambda n: (n, n, 3), "2,n,n": lambda n: (2, n, n), "n,n,2n": lambda n: (n, n, 2 * n), "2n,n,n": lambda n: (2 * n, n, n),
      "n,n+2,n": lambda n: (n, n + 2, n), "n+1,n+1,n": lambda n: (n + 1, n + 1, n), "n,2n,n": lambda n: (n, 2 * n, n)}
OFF = [(0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, -1), (-1, 1), (1, 1), (-1, -1)]
NS = (2, 3, 4, 5, 6)
cnt = 0; hits = []; t0 = time.time()
for sname, sf in SH.items():
    for du in OFF:
        for dd in OFF:
            vals = []; ok = True
            for n in NS:
                a, b, c = sf(n)
                ci, cj = (a + c) // 2, (b + c) // 2
                H = hexagon(a, b, c)
                u = U(ci + du[0], cj + du[1]); d = D(ci + dd[0], cj + dd[1])
                if u not in H or d not in H: ok = False; break
                m = matchings(H - {u, d}, tri_ok)
                if m == 0: ok = False; break
                vals.append(m)
            if not ok: continue
            cnt += 1
            if vals[-1].bit_length() < 24: continue
            lps = [lpf(v, 300) for v in vals]
            # compare with the largest prime of the full hexagon count: a hexagon formula has primes < a+b+c
            if all(l is not None and l <= sum(sf(n)) + 2 for l, n in zip(lps, NS)):
                hits.append({"shape": sname, "U": du, "D": dd, "vals": vals, "lps": lps})
                print(sname, "U+", du, "D+", dd, vals, lps, flush=True)
print("screened", cnt, "hits", len(hits), round(time.time() - t0))
(Path(__file__).parent / "out/lozenge_scan.json").write_text(json.dumps({"screened": cnt, "hits": hits}))
