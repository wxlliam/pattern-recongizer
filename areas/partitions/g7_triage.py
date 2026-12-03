import json, glob, re, ast
from core import ROOT
from g7 import count_gap
from hunter.detect import series
from hunter.prior_art import oeis
rows = []
for fn in sorted(glob.glob("out/g7_m*.json")):
    r = json.load(open(fn))
    for p in r["products"]:
        for nm in p["names"]:
            mm = re.match(r"G7\|m=(\d+)\|D=(.*)\|s=(\d+)", nm)
            m, D, s = int(mm.group(1)), ast.literal_eval(mm.group(2)), int(mm.group(3))
            inter = any(D[a][b] != (b - a) % m for a in range(m) for b in range(m) if a != b) or any(D[a][a] > m for a in range(m))
            rows.append((m, D, s, p["modulus"], p["exponents"], inter, nm))
print(len(rows), "product rule sets;", sum(1 for x in rows if x[5]), "with interaction")
out = []
for m, D, s, mod, ex, inter, nm in rows:
    if not inter: continue
    res = sorted((i + 1) % mod for i, e in enumerate(ex) if e == 1)
    neg = sorted((i + 1) % mod for i, e in enumerate(ex) if e < 0)
    other = {(i + 1) % mod: e for i, e in enumerate(ex) if e not in (0, 1)}
    out.append({"name": nm, "m": m, "D": D, "s": s, "modulus": mod, "exponents": ex})
    print(f"m={m} D={D} s={s}  -> mod {mod}: parts in {res}" + (f" other exps {other}" if other else ""))
json.dump(out, open("out/g7_interacting.json", "w"))
