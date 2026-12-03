import sys, collections
groups = collections.defaultdict(list)
for line in sys.stdin:
    parts = [p.strip() for p in line.strip().split('|')]
    if len(parts) < 4: continue
    r, n, B, ac = map(int, parts[0].split())
    groups[(r, n, ac)].append((B, parts[1], parts[2], parts[3]))
bad = collections.Counter(); ex = {}
for key, recs in sorted(groups.items()):
    for i, stat in enumerate(['depth', 'joint_L_h', 'height_depth'], 1):
        vals = collections.defaultdict(list)
        for rec in recs: vals[rec[i]].append(rec[0])
        if len(vals) > 1:
            bad[stat] += 1; ex.setdefault(stat, (key, dict(vals)))
print("classes:", len(groups), "disagreements:", dict(bad))
for s, e in ex.items(): print("first", s, "disagreement:", e[0], {k[:150]: v[:4] for k, v in e[1].items()})
