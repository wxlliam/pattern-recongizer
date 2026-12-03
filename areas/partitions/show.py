import json, sys
from pathlib import Path
for fn in sys.argv[1:]:
    r = json.loads(Path(fn).read_text())
    print("==", r["grid"], r["rule_sets"], r["distinct_sequences"], "stopped" if r["stopped_by_time"] else "")
    for p in sorted(r["products"], key=lambda p: (p["modulus"], p["exponents"])):
        res = {(i + 1): e for i, e in enumerate(p["exponents"]) if e}
        print(f"  mod {p['modulus']:2d} {res}  x{len(p['names'])}  {p['names'][0]}" + (f"  || {p['names'][1]}" if len(p['names'])>1 else ""))
