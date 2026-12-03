"""Equinumerous pairs with no product: separate 'twist' pairs (equal also when refined by number of parts)
from pairs that agree only in total."""
import json, sys, glob, os, collections
from rules import rule, counts
from refined import count_refined
from hunter.detect import series
SCR = os.environ["S1_SCRATCH"]
pat = sys.argv[1]
groups = collections.defaultdict(list)
for fn in sorted(glob.glob(f"{SCR}/seqs_{pat}.jsonl")):
    for line in open(fn):
        d = json.loads(line)
        t = tuple(d["t"])
        if max(t) < 6 or len(set(t[2:])) < 5: continue
        groups[t].extend(d["n"])
res = {"twist": 0, "coarse": [], "pairs": 0}
for t, names in groups.items():
    by_core = {}
    for nm in names:
        by_core.setdefault(nm.rsplit("|", 1)[0].replace("G1w5", "G1").replace("G1w4", "G1"), nm)
    if len(by_core) < 2: continue
    reps = list(by_core.values())
    ref = []
    for nm in reps:
        tabs, w, A, wts, ban = rule(nm)
        ref.append(tuple(map(tuple, count_refined(tabs, w, A, wts, 30, 8, ban=ban))))
    res["pairs"] += 1
    if len(set(ref)) == 1:
        res["twist"] += 1
    else:
        res["coarse"].append({"names": reps, "terms": list(t), "n_refined_classes": len(set(ref))})
print(pat, "clusters with >1 core:", res["pairs"], "refined-equal:", res["twist"], "coarse-only:", len(res["coarse"]))
json.dump(res, open(f"out/hints_{pat.replace('*','').replace('[','').replace(']','')}.json", "w"))
for c in res["coarse"][:40]:
    print(c["terms"][:14], " || ".join(c["names"][:4]))
