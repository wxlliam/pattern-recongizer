"""Does the functional graph of the toggle map G_B on a ring depend only on the autocorrelation of B?"""
import sys
from collections import defaultdict
def autocorr(B):
    r = len(B)
    return tuple(k for k in range(r) if B[k:] == B[:r-k])   # shifts k at which B overlaps itself
D = defaultdict(lambda: defaultdict(dict))
for f in sys.argv[1:]:
    for line in open(f):
        p = line.split()
        if len(p) != 9: continue
        B, n = p[0], int(p[1])
        D[(len(B), autocorr(B))][n][B] = tuple(p[2:])
nclass = 0; bad = 0; multi = 0
for (r, ac), byn in sorted(D.items()):
    words = sorted(next(iter(byn.values())))
    ok_all = all(len(set(d.values())) == 1 for d in byn.values())
    ok_cyc = all(len({v[1:4] + v[6:] for v in d.values()}) == 1 for d in byn.values())
    nclass += 1; multi += len(words) > 1; bad += (not ok_all)
    firstbad = [n for n, d in sorted(byn.items()) if len(set(d.values())) > 1][:3]
    print(f"r={r} autocorrelation={ac} words={words} n={min(byn)}..{max(byn)} identical stats: {ok_all} (cycle data identical: {ok_cyc}) first n with a difference: {firstbad}")
print("classes:", nclass, "with more than one word:", multi, "classes where some statistic differs:", bad)
