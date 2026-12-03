"""Scan A: Toeplitz +- Hankel determinants det[a(i-j) + eps*a(i+j+c)], symmetric symbols a(-k)=a(k), with modified a(0).
Prescreen n = 5,6,7 (smoothness), then n = 1..12.  Output: out/scanA.jsonl"""
import sys, json, time
from w2lib import *
import os
SUF = '' if os.environ.get('W2_SLOPE', '4') == '4' else '_s' + os.environ['W2_SLOPE']
from pools import *
import flint
from hunter import budget
fq = flint.fmpq
def Q(v):
    v = F(v); return fq(v.numerator, v.denominator)
def toF(v): return F(int(v.p), int(v.q))
TYPES = [(e, c) for e in (1, -1) for c in (0, 1, 2, 3)]
def thdet(pos, neg, a0, e, c, n):
    """det[ t(i-j) + e*h(i+j+c) ], t(k) = pos[k] (k>0), neg[-k] (k<0), a0 (k=0); h(m) = pos[m] (m>0), a0 if m == 0."""
    ent = []
    for i in range(n):
        for j in range(n):
            k = i - j
            t = a0 if k == 0 else (pos[k] if k > 0 else neg[-k])
            m = i + j + c
            h = a0 if m == 0 else pos[m]
            ent.append(t + e * h)
    return flint.fmpq_mat(n, n, ent).det()
def run(pool_items, a0_variants, out, Nfull=12, label=""):
    hits = 0; raw = 0; seen = {}
    with open(out, "w") as fo:
        for name, pos, neg in pool_items:
            for vn, a0 in a0_variants(pos, neg):
                for (e, c) in TYPES:
                    raw += 1
                    ok = True; pre = {}
                    for n in (5, 6, 7):
                        d = toF(thdet(pos, neg, a0, e, c, n)); pre[n] = d
                        if d != 0 and not is_smooth(d, sb(n)): ok = False; break
                    if not ok: continue
                    vals = [toF(thdet(pos, neg, a0, e, c, n)) for n in range(1, Nfull + 1)]
                    if not round_seq(vals): continue
                    key = tuple(abs(v) for v in vals)
                    dup = seen.get(key); seen.setdefault(key, f"{name}|{vn}|{e:+d}H{c}")
                    hits += 1
                    fo.write(json.dumps({"name": name, "a0": vn, "eps": e, "c": c, "dup_of": dup, "vals": [str(v) for v in vals]}) + "\n"); fo.flush()
    return raw, hits, len(seen)
if __name__ == "__main__":
    N = 30
    t0 = time.time()
    with budget("S2-round", "wave2 scanA: symmetric T+-H over Gegenbauer/Jacobi/Legendre-type/Narayana/Schroeder/q=-1/one-sided pools x a(0) variants x 8 types") as b:
        P = sym_pool(N)
        items = [(k, [Q(v) for v in s], [Q(v) for v in s]) for k, s in P.items()]
        def a0v(pos, neg):
            a = pos[0]
            return [("a0", a), ("a0+1", a + 1), ("a0-1", a - 1), ("a0+2", a + 2), ("a0-2", a - 2), ("0", fq(0)), ("2a0", 2 * a), ("a0/2", a / 2)]
        raw, hits, distinct = run(items, a0v, "out/scanA%s.jsonl" % SUF)
        b["raw_hypotheses"] = raw
    print(f"scanA: pool {len(P)}, raw {raw}, hits {hits}, distinct {distinct}, {time.time()-t0:.0f}s")
