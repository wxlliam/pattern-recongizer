"""Wave-2 detection: shifted equalities among (class, statistic) sequences, average statistics, OEIS prescreen."""
import sys, json, itertools
from collections import defaultdict
from fractions import Fraction
from w2lib import *
sys.path.insert(0, str(ROOT))
seqs = load()
cls = defaultdict(dict)
for name, s in seqs.items():
    p, f = name.split("|"); cls[p][f] = s
# dedupe classes that are literally the same set written with redundant patterns: identical on every statistic
sig = {}
for p in sorted(cls, key=lambda p: (len(p), p)):
    k = tuple(tuple(cls[p][f]) for f in STATS if f != "totexc")
    sig.setdefault(k, []).append(p)
alias = {v[0]: v[1:] for v in sig.values()}
# are the members of a signature group the same set up to inverse / reverse-complement?  (checked on S_7)
def classset(p, n=7): return frozenset(brute_class(n, p.split(",")))
def orbit_key(S):
    n = len(next(iter(S)))
    def inv_(w):
        o = [0] * n
        for i, x in enumerate(w): o[x] = i
        return tuple(o)
    def rc_(w): return tuple(n - 1 - x for x in reversed(w))
    ims = [S, frozenset(map(inv_, S)), frozenset(map(rc_, S)), frozenset(inv_(rc_(w)) for w in S)]
    return min(tuple(sorted(I)) for I in ims)
unexplained = []
import os
if os.environ.get("W2_SETS", "1") == "1":
    for k, v in sig.items():
        if len(v) > 1 and len(set(cls[v[0]]["all"][3:9])) >= 5:
            orb = defaultdict(list)
            for p in v: orb[orbit_key(classset(p))].append(p)
            if len(orb) > 1: unexplained.append([o for o in orb.values()])
json.dump(unexplained, open(HERE / "data" / "samesig_unexplained.json", "w"), indent=0)
print("signature groups with >1 set-orbit (same 19 statistics, sets not related by inverse/rc):", len(unexplained))
for u in unexplained: print("   ", u, cls[u[0][0]]["all"][-2:])
json.dump(alias, open(HERE / "data" / "aliases.json", "w"), indent=0)
print("classes before dedupe", len(cls), "after", len(alias))
cls = {p: cls[p] for p in alias}
for p, d in cls.items():
    d["imb"] = [abs(2 * e - a) for e, a in zip(d["even"], d["all"])]     # |even - odd|
    d["totaexc"] = [n * a - fx - e for n, (a, fx, e) in enumerate(zip(d["all"], d["totfix"], d["totexc"]), 1)]
def nontriv(w): return len(set(w)) >= 5 and max(w) > 40
LO, HI = 4, 9
keys = defaultdict(list)
for p, d in cls.items():
    for f, s in d.items():
        if f == "maxord": continue
        if f == "inv" and s == d["all"][:len(s)]: continue
        for j in range(0, 4):
            if len(s) < HI + j: continue
            w = tuple(s[LO + j - 1:HI + j])
            if nontriv(w): keys[w].append((p, f, j))
raw = 0; clusters = []; seenrel = set()
for w, mem in sorted(keys.items(), key=lambda kv: min(x[2] for x in kv[1])):
    # dedupe 'all' members by full symmetry class
    seen, m2 = set(), []
    for p, f, j in mem:
        k = (full_canon(p.split(",")) if f == "all" else p, f)
        if k in seen: continue
        seen.add(k); m2.append((p, f, j))
    if len(m2) < 2: continue
    if all(f == "all" for _, f, _ in m2): continue        # plain Wilf-type coincidences: wave 1
    # same class, same stat, different shift = nothing
    raw += len(m2) - 1
    # verify on the full common range
    def tail(p, f, j): return cls[p][f][LO + j - 1:]
    groups = defaultdict(list)
    L = min(len(tail(*m)) for m in m2)
    for m in m2: groups[tuple(tail(*m)[:L])].append(m)
    rel = frozenset((p, f) for p, f, j in m2)
    relk = (rel, tuple(sorted((p, f, j - min(x[2] for x in m2)) for p, f, j in m2)))
    if min(x[2] for x in m2) > 0 and relk in seenrel: raw -= len(m2) - 1; continue
    seenrel.add(relk)
    clusters.append({"window": list(w), "L": L, "groups": [[list(k), v] for k, v in groups.items()]})
json.dump(clusters, open(HERE / "data" / "clusters2.json", "w"))
print("classes", len(cls), "sequences", sum(len(d) for d in cls.values()), "discovery collisions (raw hyps)", raw, "clusters", len(clusters))
ns = sum(1 for c in clusters if len(c["groups"]) > 1)
print("clusters that split on the holdout terms:", ns)
with open(HERE / "data" / "clusters2.txt", "w") as out:
    for c in sorted(clusters, key=lambda c: -c["window"][-1]):
        out.write(f"## window n={LO}..{HI}: {c['window']}  aligned terms {c['L']}  {'SPLIT' if len(c['groups'])>1 else 'holds'}\n")
        for k, v in c["groups"]:
            out.write(f"   tail {k[6:]}\n")
            for p, f, j in v: out.write(f"      {f:8} shift {j}  {p}\n")
# ---- averages: stat(n) * q(n) = all(n) * p(n)
import flint
shapes = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1)]
avg = []; rawavg = 0
for p, d in cls.items():
    a = d["all"]
    if not nontriv(a[3:9]): continue
    for f in ("totfix", "totcyc", "totexc", "tot2cyc", "cyc", "der", "invol", "fix1", "fix2", "even", "issq", "ord3", "ord4", "cyc2", "fpfinv"):
        s = d[f]
        if len(set(s[3:])) < 4: continue
        for dp, dq in shapes:
            rawavg += 1
            unk = dp + dq + 2
            rows = list(range(3, len(a) + 1))      # n = 3..N
            M = flint.fmpz_mat(len(rows), unk, [x for n in rows for x in ([a[n - 1] * n ** e for e in range(dp + 1)] + [-s[n - 1] * n ** e for e in range(dq + 1)])])
            X, nz = M.nullspace()
            if nz >= 1 and len(rows) - unk >= 4:
                vec = [int(X[i, 0]) for i in range(unk)]
                g = 0
                for v in vec: g = int(flint.fmpz(g).gcd(v))
                vec = [v // g for v in vec]
                avg.append((p, f, dp, dq, vec[:dp + 1], vec[dp + 1:], len(rows) - unk)); break
print("average-type fits:", len(avg), "of", rawavg, "tried")
with open(HERE / "data" / "avg2.txt", "w") as out:
    for p, f, dp, dq, P, Q, chk in sorted(avg, key=lambda t: (t[1], t[2] + t[3], t[0])):
        out.write(f"{f:8} {p:28} {f}(n)*({Q}) = all(n)*({P})  [coeffs low->high in n] check {chk}  all={cls[p]['all'][-3:]}\n")
json.dump({"raw_clusters": raw, "raw_avg": rawavg, "splits": ns}, open(HERE / "data" / "raw_counts.json", "w"))
