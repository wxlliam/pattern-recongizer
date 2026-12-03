"""Prong 3b: constants whose expansions share a TAIL (CF tail => Moebius-equivalent over Z; Engel/Pierce/Lueroth tail =>
affine relation over Q).  Windows of w consecutive terms taken from the non-initial part are hashed."""
import sys, json, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import zoo
from hunter.detect import match
rows = [json.loads(l) for l in open(sys.argv[1])]
val = {}
for r in rows:
    if "error" not in r:
        lo, hi = zoo.ZOO[r["name"]][1](100)
        val[r["name"]] = float(lo)
out = {}
for kind, w, lo_pos, hi_pos in (("cf", 14, 20, 200), ("engel", 6, 4, 40), ("pierce", 6, 4, 40), ("lueroth", 12, 10, 200)):
    idx = collections.defaultdict(set)
    for r in rows:
        if "error" in r: continue
        s = r["exp"].get(kind, [])
        fl = r["flags"].get(kind, {})
        if kind == "cf" and ("quasipoly" in fl or "cfinite" in fl): continue
        for i in range(lo_pos, min(hi_pos, len(s) - w)):
            win = tuple(s[i:i + w])
            if len(set(win)) >= 4 and max(win) >= 6:
                idx[win].add(r["name"])
    # union-find over names sharing a window
    par = {}
    def find(x):
        while par.setdefault(x, x) != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for names in idx.values():
        names = sorted(names)
        for n in names[1:]:
            par[find(n)] = find(names[0])
    cl = collections.defaultdict(list)
    for n in par: cl[find(n)].append(n)
    res = []
    for g in cl.values():
        vals = sorted({round(val[n] % 1, 10) for n in g})
        if len(vals) > 1: res.append({"names": sorted(g), "n_values": len(vals)})
    out[kind] = res
    print(kind, "tail classes with >1 distinct fractional value:", len(res))
    for c in sorted(res, key=lambda c: -c["n_values"]):
        print("   ", c["n_values"], " | ".join(f"{n}={val[n]:.6f}" for n in c["names"][:10]), "..." if len(c["names"]) > 10 else "")
json.dump(out, open(Path(__file__).resolve().parent / "data" / "tail_classes.json", "w"), indent=0)
