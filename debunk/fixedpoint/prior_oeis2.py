import sys, json
sys.path.insert(0, '.')
from hunter.prior_art import oeis
CAND = "S3-0002"
for a in ["A135307", "A102403"]:
    e = oeis.entry(a, candidate=CAND)
    print("=====", a)
    if e is None: print("no entry"); continue
    if isinstance(e, dict):
        for k, v in e.items():
            if k in ("data",): continue
            print(k, ":", v if not isinstance(v, list) else "\n    " + "\n    ".join(map(str, v)))
    m = oeis.mentions(a, ["fixed", "321", "consecutive", "permutation", "hill", "132", "A102403", "A135307"], candidate=CAND)
    print("mentions:", m)
