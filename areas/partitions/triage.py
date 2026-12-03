import json, sys, glob, re
from pathlib import Path
from core import ROOT
from hunter.prior_art import oeis
from census import describe
def pretty(nm):
    m = re.match(r"C\|K=(\d+)\|w=(\d+)\|m=(\d+)\|T=\[(.*)\]\|(.*)", nm)
    if m:
        return f"C K={m.group(1)} w={m.group(2)} " + describe(int(m.group(1)), int(m.group(2)), [int(x) for x in m.group(4).split(",")]) + " | " + m.group(5)
    return nm
prods = {}
tot = 0
for fn in sorted(glob.glob("out/*.json")):
    r = json.loads(Path(fn).read_text())
    if "products" not in r: continue
    tot += r["rule_sets"]
    for p in r["products"]:
        key = (p["modulus"], tuple(p["exponents"]))
        d = prods.setdefault(key, {"names": [], "terms": p["terms"], "grids": set()})
        d["grids"].add(r["grid"])
        for nm in p["names"]:
            nm2 = nm.replace("G1w5", "G1").replace("G1w4", "G1")
            if nm2 not in d["names"]: d["names"].append(nm2)
print("rule sets", tot, "distinct products", len(prods))
out = []
for key in sorted(prods):
    d = prods[key]
    res = {(i + 1): e for i, e in enumerate(key[1]) if e}
    look = oeis.lookup_local(d["terms"][:28], candidate="S1-triage", note=f"product mod {key[0]} {res}")
    hits = [(a, n[:90]) for a, n, v in look["hits"][:2]]
    out.append({"modulus": key[0], "residues": res, "names": d["names"], "terms": d["terms"], "oeis": hits, "qid": look["qid"], "grids": sorted(d["grids"])})
    print(f"mod {key[0]} {res}  [{len(d['names'])} rules; {','.join(sorted(d['grids']))[:60]}]")
    for h in hits[:1]: print("     OEIS", h[0], h[1])
    for nm in d["names"][:int(sys.argv[1]) if len(sys.argv) > 1 else 2]: print("     ", pretty(nm)[:230])
Path("out/triage.json").write_text(json.dumps(out))
