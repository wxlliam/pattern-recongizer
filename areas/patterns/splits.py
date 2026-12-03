import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from triage import cl, refine, kind, pats, tg
n = 0
for c in cl:
    gs = refine(c)
    if len(gs) < 2: continue
    tgs = [{tg(m) for m in g} for g in gs]
    cross = len(set().union(*tgs)) > 1
    n += 1
    if not cross and "-v" not in sys.argv: continue
    print("PREFIX", c["prefix"], [a for a, _ in c["hits"][:2]])
    for g in gs:
        print("    ", g[0], "(+%d)" % (len(g) - 1), c["seqs"][g[0]][8:])
print(n)
