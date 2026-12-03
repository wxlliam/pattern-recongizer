"""Prong 3c: do the Engel / Pierce / Sylvester / Cantor / Lueroth digits (or the partial products of Engel/Pierce digits)
of one constant equal the convergent denominators or numerators of another constant's continued fraction?"""
import sys, json, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from hunter.detect import match
rows = [json.loads(l) for l in open(sys.argv[1])]
A, B = {}, {}
for r in rows:
    if "error" in r: continue
    c = r["exp"]["cf"][:600]
    if len(c) >= 10:
        p0, q0, p1, q1 = 1, 0, c[0], 1
        P, Q = [p1], [q1]
        for a in c[1:]:
            p0, q0, p1, q1 = p1, q1, a * p1 + p0, a * q1 + q0
            P.append(p1); Q.append(q1)
        A["q:" + r["name"]] = Q[1:]; continue_marker = 0
        A["p:" + r["name"]] = P[1:]
    for k in ("engel", "pierce", "sylv", "altsylv", "cantor", "lueroth"):
        v = r["exp"].get(k, [])[:45]
        if len(v) >= 8:
            B[k + ":" + r["name"]] = v
            if k in ("engel", "pierce"):
                pr, t = [], 1
                for x in v:
                    t *= x; pr.append(t)
                B[k + "prod:" + r["name"]] = pr
print(len(A), len(B))
MIN = 8
idx = collections.defaultdict(list)
for n, s in A.items():
    for off in range(0, 6):
        t = s[off:off + MIN]
        if len(t) == MIN and not match.is_boring(t) and t[-1] > 10**4:
            idx[tuple(t)].append((n, off))
hits = []
for n, s in B.items():
    for off in range(0, 6):
        t = s[off:off + MIN]
        if len(t) == MIN and tuple(t) in idx:
            for m, o2 in idx[tuple(t)]:
                k = 0
                while off + k < len(s) and o2 + k < len(A[m]) and s[off + k] == A[m][o2 + k]: k += 1
                hits.append((n, off, m, o2, k))
seen = set()
for h in sorted(hits, key=lambda h: -h[4]):
    key = (h[0], h[2])
    if key in seen: continue
    seen.add(key)
    print(h, [str(x)[:12] for x in B[h[0]][h[1]:h[1] + 6]])
print("hits", len(seen))

# ---- subsequence version: the first 5 digits > 1000 of a digit sequence all occur among the p's or q's of a CF
inv = collections.defaultdict(set)
for n, s in A.items():
    for x in s:
        if x > 1000: inv[x].add(n)
sub = []
for n, s in B.items():
    big = [x for x in s if x > 1000][:5]
    if len(big) < 4: continue
    cand = None
    for x in big:
        cand = set(inv.get(x, ())) if cand is None else cand & inv.get(x, set())
        if not cand: break
    if cand:
        sub.append((n, sorted(cand), [str(x)[:14] for x in big]))
print("subsequence hits", len(sub))
grp = collections.defaultdict(list)
for n, c, big in sub: grp[(tuple(c), tuple(big))].append(n)
for (c, big), ns in grp.items(): print("  digits of", ns[:6], "inside", list(c)[:6], big)
