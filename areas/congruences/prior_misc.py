import sys, json, re
sys.path.insert(0, ".")
from hunter.prior_art import oeis
Q = {"A244973": ("S5-thue", ["mod 16", "Thue", "mod 8", "(mod p^2)", "mod p^2", "odd"]),
     "A005258": ("S5-v3", ["valuation", "3-adic", "mod 9", "mod 25", "Lucas", "digit"]),
     "A001850": ("S5-del16", ["mod 16", "mod 8", "mod 4", "mod 3", "(mod p^2)"]),
     "A005043": ("S5-rio32", ["mod 32", "mod 16", "mod 8", "mod 3", "never"]),
     "A000172": ("S5-franel", ["mod 32", "mod 8", "mod 4", "2-adic", "valuation", "mod p^2"]),
     "A005260": ("S5-v2quartic", ["2-adic", "valuation", "A000120", "divisible by 2", "mod 4"]),
     "A001006": ("S5-motz", ["mod 8", "mod 25", "divisible by 8", "never", "13^2", "5^2"]),
     "A005259": ("S5-apery", ["mod p^3", "mod 8", "mod 16", "mod 25", "Lucas", "Gessel"]),
     "A018804": ("S5-pillai", ["mod 4", "odd", "congruent"]),
     "A002893": ("S5-a002893", ["mod p^2", "mod 16", "mod p^3", "Sun"]),
     "A006318": ("S5-schr", ["mod 25", "mod 4", "2-adic"]),
     "A000108": ("S5-cat", ["odd", "2^k - 1", "2^k-1"]),
     "A000041": ("S5-part", ["5n+4", "5*n+4", "Ramanujan"]),
     "A002513": ("S5-cubic", ["3n+2", "3*n+2", "mod 3", "cubic"]),
     "A000203": ("S5-sigma", ["mod 12", "mod 4", "mod 3"])}
out = {}
for a, (cid, words) in Q.items():
    m = oeis.mentions(a, words, candidate=cid)
    lines = []
    if m["entry"]:
        for line in m["entry"]["text"].split("\n"):
            if any(w.lower() in line.lower() for w in words):
                lines.append(line[:260])
    out[a] = {"found": m["found"], "lines": lines[:8]}
    print(a, m["found"])
    for l in lines[:6]:
        print("    >", l)
json.dump(out, open("areas/congruences/data/prior_misc.json", "w"), indent=0)
