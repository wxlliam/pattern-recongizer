import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from tilings import matchings, hexagon, tri_ok, macmahon
from lozenge_scan import SH, U, D
from detscan import lpf
import flint
def fac(x): return " ".join(f"{p}^{e}" if e > 1 else f"{p}" for p, e in flint.fmpz(abs(x)).factor())
d = json.load(open(Path(__file__).parent / "out/lozenge_scan.json"))
seen = {}
for h in d["hits"]:
    seen.setdefault(tuple(h["vals"]), []).append(h)
print(len(seen), "distinct value sequences among", len(d["hits"]), "hits")
out = []
for vals, hs in seen.items():
    h = hs[0]; sf = SH[h["shape"]]; du, dd = h["U"], h["D"]
    adjacent = (tuple(dd) == tuple(du)) or (dd[0] == du[0] - 1 and dd[1] == du[1]) or (dd[0] == du[0] and dd[1] == du[1] - 1)
    ext = []; fail = None
    for n in (7, 8, 9, 10):
        a, b, c = sf(n); ci, cj = (a + c) // 2, (b + c) // 2
        if a + b + c > 36: break
        m = matchings(hexagon(a, b, c) - {U(ci + du[0], cj + du[1]), D(ci + dd[0], cj + dd[1])}, tri_ok)
        l = lpf(m, 10 ** 4)
        ext.append(m)
        if (l is None or l > a + b + c + 2) and fail is None: fail = (n, l, fac(m) if m < 10 ** 40 else "big")
    out.append({"shape": h["shape"], "U": du, "D": dd, "adjacent": adjacent, "n_dups": len(hs), "vals": list(vals) + ext, "fail": fail})
    print(h["shape"], du, dd, "adjacent" if adjacent else "separate", "x%d" % len(hs), "FAIL at n=%d lpf=%s" % (fail[0], fail[1]) if fail else "round through n=%d" % (6 + len(ext)))
json.dump(out, open(Path(__file__).parent / "out/lozenge_kill.json", "w"))
print(sum(1 for o in out if o["fail"]), "killed;", sum(1 for o in out if not o["fail"]), "persist")
