"""Within-class relations among filters of a permutation class: totfix == all, cyc(n) == all(n-k), der == shifted all, etc."""
import sys
from pathlib import Path
from collections import defaultdict
sys.path.insert(0, str(Path(__file__).parent))
from analyze import load, canon
seqs = load()
cls = defaultdict(dict)
for name, s in seqs.items():
    t, p, f = name.split("|")
    if t == "P": cls[p][f] = s
seen = set()
def nontriv(s): return len(set(s)) >= 6 and s[-1] > 60
out = defaultdict(list)
for p, d in cls.items():
    key = canon("P", p, "cyc")       # orbit under rc (and inverse when classical)
    if key in seen: continue
    seen.add(key)
    a = d["all"]
    if not nontriv(a): continue
    if d["totfix"] == a: out["totfix==all"].append(p)
    for f in ("cyc", "der", "fix1", "cyc2", "invol", "sq", "pow"):
        for k in (1, 2, 3):
            if nontriv(d[f]) and d[f][k + 2:] == a[2:len(a) - k]: out[f"{f}(n)==all(n-{k})"].append(p)
    for f, g in (("der", "fix1"), ("cyc", "der"), ("cyc", "invol"), ("sq", "invol"), ("der", "invol"), ("cyc2", "der"), ("cyc","sq"),("cyc","pow"),("der","sq")):
        for k in (0, 1, 2):
            if nontriv(d[f]) and nontriv(d[g]) and (d[f][k + 2:] == d[g][2:len(a) - k] or d[g][k + 2:] == d[f][2:len(a) - k]):
                out[f"{f}~{g} shift{k}"].append(p)
for k, v in out.items():
    print(k, len(v)); 
    for p in v[:40]: print("    ", p, cls[p]["all"][-3:])
