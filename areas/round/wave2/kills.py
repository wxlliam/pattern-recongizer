"""Kill stage: (1) one-sided symbols (1+z)^m (1-z^2)^b; (2) scan-D trinomial hits extended to n = 26; (3) near misses of scan A
(smooth at n = 5,6,7, not smooth by n <= 12).  Output out/kills.json"""
import json, sys, time
from w2lib import *
from pools import *
from hunter import budget
import flint
fq = flint.fmpq
def Q(v):
    v = F(v); return fq(v.numerator, v.denominator)
def toF(v): return F(int(v.p), int(v.q))
out = {}
with budget("S2-round", "wave2 kills.py: holdouts for one-sided symbols, trinomial determinants, scan-A near misses") as bud:
    # (1)
    NM = 30; res1 = []
    for m in (0, 1, 2, 3):
        for b in ["1/2", "-1/2", "1/3", "-2/3", "1/4", "3/4", "5/2", "-5/2", "1/5", "-7/3"]:
            bb = F(b)
            base = [binomg(bb, k // 2) * (-1) ** (k // 2) if k % 2 == 0 else F(0) for k in range(2 * NM + 8)]      # (1 - z^2)^b
            a = base
            for _ in range(m): a = [a[k] + (a[k - 1] if k else 0) for k in range(len(a))]                          # times (1+z)
            aq = [Q(v) for v in a]
            for eps, c in [(1, 0), (1, 1), (-1, 1), (-1, 2)]:
                bad = None
                for n in range(1, NM + 1):
                    d = toF(flint.fmpq_mat(n, n, [(aq[i - j] if i >= j else fq(0)) + eps * aq[i + j + c] for i in range(n) for j in range(n)]).det())
                    if d != 0 and not is_smooth(d, 8 * n + 40): bad = n; break
                res1.append((m, b, eps, c, bad))
    out["onesided"] = res1
    from collections import Counter
    print("one-sided (1+z)^m (1-z^2)^b: fails by m:", Counter((m, bad is None) for m, b, e, c, bad in res1))
    print("  examples of failures:", [r for r in res1 if r[4] is not None][:6])
    # (2)
    from scanD import rows
    res2 = []; NM2 = 26
    cache = {}
    for l in open("out/scanD.jsonl"):
        d = json.loads(l)
        if d["dup"]: continue
        b_, d_ = d["b"], d["d"]
        if (b_, d_) not in cache: cache[(b_, d_)] = rows(b_, d_, 4 * NM2 + 6)
        R = cache[(b_, d_)]
        def tri(m, p):
            if m < 0 or p < 0 or p > 2 * m: return 0
            return R[m][p]
        al, be, g1, g2, s, e0 = d["al"], d["be"], d["g1"], d["g2"], d["s"], d["e0"]
        f = lambda i, j: tri(al * i + be * j + e0, al * i + be * j + e0 + g1 * i + g2 * j + s)
        bad = None; nprimes = 0
        for n in range(13, NM2 + 1):
            v = det(f, n)
            if v == 0 or not is_smooth(v, 4 * n + 12): bad = n; break
        v = det(f, 12); nprimes = len(factor_small(v, 60)[0])
        res2.append({**{k: d[k] for k in ("b", "d", "al", "be", "g1", "g2", "s", "e0")}, "fails_at": bad, "n_primes_at_12": nprimes})
    out["scanD"] = res2
    print("scan D distinct hits:", len(res2), "killed by n<=26:", sum(r["fails_at"] is not None for r in res2), "survive:", sum(r["fails_at"] is None for r in res2))
    print("  kills:", [(r["b"], r["d"], r["al"], r["be"], r["g1"], r["g2"], r["s"], r["e0"], r["fails_at"]) for r in res2 if r["fails_at"]][:8])
    print("  survivors with >= 6 distinct primes at n=12:", [(r["b"], r["d"], r["al"], r["be"], r["g1"], r["g2"], r["s"], r["e0"], r["n_primes_at_12"]) for r in res2 if not r["fails_at"] and r["n_primes_at_12"] >= 6])
    # (3)
    from scanA import thdet, TYPES
    P = sym_pool(30); near = []
    for name, s in P.items():
        sq = [Q(v) for v in s]; a = sq[0]
        for vn, a0 in [("a0", a), ("a0+1", a + 1), ("a0-1", a - 1), ("a0+2", a + 2), ("a0-2", a - 2), ("0", fq(0)), ("2a0", 2 * a), ("a0/2", a / 2)]:
            for (e, c) in TYPES:
                vals = {}
                ok = True
                for n in (5, 6, 7):
                    d = toF(thdet(sq, sq, a0, e, c, n)); vals[n] = d
                    if d == 0 or not is_smooth(d, 4 * n + 12) or max(abs(d.numerator), d.denominator) < 10 ** 6: ok = False; break
                if not ok: continue
                for n in range(8, 13):
                    d = toF(thdet(sq, sq, a0, e, c, n))
                    if d != 0 and not is_smooth(d, 8 * n + 12):
                        near.append((name, vn, e, c, n, fstr(d, 8 * n + 12)[-60:])); break
    out["near"] = near
    print("scan-A near misses (smooth and > 10^6 at n = 5,6,7, then a large prime by n <= 12):", len(near)); print("  ", near[:6])
    bud["raw_hypotheses"] = len(res1) + len(res2)
json.dump(out, open("out/kills.json", "w"), indent=1, default=str)
