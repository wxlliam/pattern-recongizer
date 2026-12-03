import json, sys, re
from pathlib import Path
from census import describe
for fn in sys.argv[1:]:
    r = json.loads(Path(fn).read_text())
    print("==", r["grid"], r["rule_sets"], r["distinct_sequences"], "stopped" if r["stopped_by_time"] else "")
    for p in sorted(r["products"], key=lambda p: (p["modulus"], p["exponents"])):
        res = {(i + 1): e for i, e in enumerate(p["exponents"]) if e}
        print(f"  mod {p['modulus']:2d} {res}  x{len(p['names'])}")
        for nm in p["names"][:3]:
            m = re.match(r"C\|K=(\d+)\|w=(\d+)\|m=(\d+)\|T=\[(.*)\]\|(.*)", nm)
            if m:
                K, w = int(m.group(1)), int(m.group(2))
                tabs = [int(x) for x in m.group(4).split(",")]
                print("        ", m.group(4), "|", describe(K, w, tabs), "|", m.group(5))
            else:
                print("        ", nm)
