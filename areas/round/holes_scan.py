"""Prong A scan 2: base regions (Aztec diamond AD(n), 2n x 2n square, Aztec diamond with central 2x2 hole) with two unit cells
removed at 'landmark' positions (one of each colour).  Also hexagons with two unit triangles removed at landmarks."""
import sys, json, itertools, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from tilings import matchings, aztec, hexagon, tri_ok
from detscan import lpf

def square(n): return {(x, y) for x in range(-n, n) for y in range(-n, n)}
def rect(n): return {(x, y) for x in range(-n, n) for y in range(-n, n + 1)}
def aztec_rect(n):  # (n) x (n+1) Aztec rectangle: one colour class too many by 1 -> remove one landmark below
    return {(x, y) for x in range(-n - 1, n + 1) for y in range(-n, n) if abs(x + .5) + abs(y + .5) <= n + 1 and -n <= y < n}

LM_AZ = {"c00": lambda n: (0, 0), "c-10": lambda n: (-1, 0), "c0-1": lambda n: (0, -1), "c-1-1": lambda n: (-1, -1),
         "topL": lambda n: (-1, n - 1), "topR": lambda n: (0, n - 1), "botL": lambda n: (-1, -n), "botR": lambda n: (0, -n),
         "rightU": lambda n: (n - 1, 0), "rightD": lambda n: (n - 1, -1), "leftU": lambda n: (-n, 0), "leftD": lambda n: (-n, -1),
         "c10": lambda n: (1, 0), "c01": lambda n: (0, 1), "c11": lambda n: (1, 1), "c-20": lambda n: (-2, 0), "c0-2": lambda n: (0, -2),
         "top2L": lambda n: (-1, n - 2), "top2R": lambda n: (0, n - 2), "right2U": lambda n: (n - 2, 0), "right2D": lambda n: (n - 2, -1)}
LM_SQ = dict(LM_AZ, **{"cornTR": lambda n: (n - 1, n - 1), "cornTL": lambda n: (-n, n - 1), "cornBR": lambda n: (n - 1, -n), "cornBL": lambda n: (-n, -n),
                       "cTR2": lambda n: (n - 2, n - 1), "cTL2": lambda n: (-n + 1, n - 1)})
BASES = {"aztec": (aztec, LM_AZ), "square": (square, LM_SQ)}
NS = (3, 4, 5, 6, 7)
res = []; cnt = 0; t0 = time.time()
for bname, (bf, lms) in BASES.items():
    for k in (2, 4):
        for combo in itertools.combinations(sorted(lms), k):
            vals = []; ok = True
            for n in NS:
                base = bf(n); rem = {lms[c](n) for c in combo}
                if len(rem) < k or not rem <= base or sum(1 if (x + y) % 2 else -1 for x, y in rem) != 0: ok = False; break
                m = matchings(base - rem)
                if m == 0: ok = False; break
                vals.append(m)
            if not ok: continue
            cnt += 1
            lps = [lpf(v, 200) for v in vals]
            if all(l is not None and l <= 4 * n + 3 for l, n in zip(lps, NS)):
                res.append({"base": bname, "removed": combo, "vals": vals, "lps": lps})
                print(bname, combo, vals, lps, flush=True)
    print(bname, "done", cnt, round(time.time() - t0), flush=True)
(Path(__file__).parent / "out/holes_scan.json").write_text(json.dumps({"screened": cnt, "hits": res}))
print("screened", cnt, "hits", len(res))
