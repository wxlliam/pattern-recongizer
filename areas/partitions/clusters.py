import json, sys, glob, os, collections
SCR = os.environ["S1_SCRATCH"]
pat = sys.argv[1]
show = int(sys.argv[2]) if len(sys.argv) > 2 else 30
groups = collections.defaultdict(list)
for fn in sorted(glob.glob(f"{SCR}/seqs_{pat}.jsonl")):
    for line in open(fn):
        d = json.loads(line)
        t = tuple(d["t"])
        if max(t) < 6 or len(set(t[2:])) < 5: continue
        groups[t].extend(d["n"])
nontriv = []
for t, names in groups.items():
    cores = sorted({nm.rsplit("|", 1)[0].replace("G1w5", "G1").replace("G1w4", "G1") for nm in names})
    if len(cores) > 1:
        nontriv.append((t, cores, names))
print("distinct seqs", len(groups), "clusters with >1 distinct core rule", len(nontriv))
for t, cores, names in nontriv[:show]:
    print(list(t[:16]), " | ".join(names[:6]))
