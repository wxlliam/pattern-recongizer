import sys
from collections import defaultdict
files = sys.argv[1:] or ["areas/automata/data/coven_20.txt"]
D = defaultdict(dict)
for f in files:
    for line in open(f):
        p = line.split()
        if len(p) != 9: continue
        B, n = p[0], int(p[1])
        D[(len(B), n)][B] = dict(goe=int(p[2]), cyc=int(p[3]), ncycles=int(p[4]), longest=int(p[5]), maxtrans=int(p[6]), fixed=int(p[7]), hash=p[8])
def v2(m): return (m & -m).bit_length() - 1
tot = 0; bad = []
for (r, n), d in sorted(D.items()):
    words = sorted(d)
    same_cycles = len({(v["cyc"], v["ncycles"], v["longest"], v["hash"]) for v in d.values()}) == 1
    same_goe = len({v["goe"] for v in d.values()}) == 1
    same_tr = len({v["maxtrans"] for v in d.values()}) == 1
    cyc = d[words[0]]["cyc"]
    if n % r == 0:
        m = n // r; q = 1 << v2(m); pred = 2**n - r * (2**m - 2**(m - q))
    else: pred = 2**n
    tot += len(words)
    if not same_cycles or cyc != pred: bad.append((r, n))
    print(f"r={r} n={n} words={len(words)} same cycle multiset={same_cycles} same GoE={same_goe} same maxtrans={same_tr} cyc={cyc} formula={pred} {'OK' if cyc==pred else 'MISMATCH'} longest={d[words[0]]['longest']}")
print("total (word, n) pairs:", tot, "failures:", bad)
