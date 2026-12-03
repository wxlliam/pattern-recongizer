import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from domino_scan import region, symmetric
from tilings import matchings
from detscan import lpf
import flint
def fac(x):
    return " ".join(f"{p}^{e}" if e > 1 else f"{p}" for p, e in flint.fmpz(abs(x)).factor())
d = json.load(open(Path(__file__).parent / f"out/domino_scan{sys.argv[1]}.json"))
print(d["screened"], d["nonzero"], len(d["hits"]))
groups = {}
for h in d["hits"]:
    groups.setdefault(tuple(h["vals"]), []).append(h)
for vals, hs in sorted(groups.items()):
    pure2 = all(v & (v - 1) == 0 for v in vals)
    h = hs[0]
    print(len(hs), "x", "pure2" if pure2 else "", [fac(v) for v in vals][:6] if not pure2 else [v.bit_length() - 1 for v in vals], "| e.g.", h["lw"], h["rw"], h["w0"], "sym=" + ",".join(sorted(set(x["sym"] for x in hs))))
