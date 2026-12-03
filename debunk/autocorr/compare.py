import sys, collections
# group lines by (r,n,AC); compare each statistic level
groups = collections.defaultdict(list)
for line in sys.stdin:
    parts = [p.strip() for p in line.strip().split('|')]
    if len(parts) < 5: continue
    r, n, B, ac = map(int, parts[0].split())
    rec = dict(B=B, leaves=parts[1], ncyc=parts[2], maxh=parts[3], cyc=parts[4],
               indeg=parts[5] if len(parts) > 5 else None, height=parts[6] if len(parts) > 6 else None)
    groups[(r, n, ac)].append(rec)
bad = collections.Counter(); tot = 0; multi = 0
examples = {}
for key, recs in sorted(groups.items()):
    tot += 1
    if len(recs) > 1: multi += 1
    for stat in ['leaves', 'ncyc', 'maxh', 'cyc', 'indeg', 'height']:
        vals = collections.defaultdict(list)
        for rec in recs: vals[rec[stat]].append(rec['B'])
        if len(vals) > 1:
            bad[stat] += 1
            examples.setdefault(stat, (key, {k: v[:3] for k, v in vals.items()}))
print("classes (r,n,AC):", tot, "with >1 word:", multi)
print("classes with disagreement per statistic:", dict(bad))
for s, e in examples.items():
    if s in ('leaves','ncyc','maxh','cyc','height'):
        print("FIRST DISAGREEMENT", s, e)
    else:
        print("first indeg disagreement at", e[0])
