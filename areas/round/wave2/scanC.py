"""Scan C: where on the (x, a0) plane are Toeplitz+-Hankel determinants of Legendre values round?
a(k) = P_k(x) for k >= 1, a(0) = a0;  x on a grid of 75 rationals, a0 in {-4, -7/2, ..., 6};  8 types.  Also the Schroeder-type
sequences [z^k] (1 - x z... ) at general x:  r_x(k) = [z^k] (1 - z - sqrt(1 - 2x z + z^2)) / ((x-1) z)  (x = 3: large Schroeder numbers).
Output out/scanC.jsonl"""
import json, time
from w2lib import *
import os
SUF = '' if os.environ.get('W2_SLOPE', '4') == '4' else '_s' + os.environ['W2_SLOPE']
from pools import *
from scanA import thdet, Q, toF, TYPES
from hunter import budget
import flint
fq = flint.fmpq
if __name__ == "__main__":
    N = 30; t0 = time.time(); raw = 0; hits = []
    xs = sorted({F(p, q) for q in (1, 2, 3, 4, 5) for p in range(0, 31) if F(p, q) <= 10} | {F(17), F(99), F(7, 5), F(17, 15), F(13, 5), F(3, 2), F(5, 3), F(5, 4), F(17, 8), F(26), F(19)})
    a0s = [F(k, 2) for k in range(-8, 13)]
    with budget("S2-round", "wave2 scanC: (x, a0) grid for Legendre P_k(x) and Schroeder-type r_x(k) Toeplitz+-Hankel determinants") as bud, open("out/scanC%s.jsonl" % SUF, "w") as fo:
        for x in xs:
            leg = gegenbauer(F(1, 2), x, N)
            g = gegenbauer(F(-1, 2), x, N + 1)
            seqs = {"P": leg}
            if x != 1: seqs["r"] = [-g[k + 1] / (x - 1) - (1 if k == 0 else 0) / (x - 1) for k in range(N)]
            for nm, s in seqs.items():
                sq = [Q(v) for v in s]
                for a0 in a0s:
                    for (e, c) in TYPES:
                        raw += 1; ok = True
                        for n in (5, 6, 7):
                            d = toF(thdet(sq, sq, Q(a0), e, c, n))
                            if d != 0 and not is_smooth(d, sb(n)): ok = False; break
                        if not ok: continue
                        vals = [toF(thdet(sq, sq, Q(a0), e, c, n)) for n in range(1, 13)]
                        if not round_seq(vals, min_big=3, big=10 ** 5): continue
                        hits.append((nm, str(x), str(a0), e, c))
                        fo.write(json.dumps({"seq": nm, "x": str(x), "a0": str(a0), "eps": e, "c": c, "vals": [str(v) for v in vals]}) + "\n")
        bud["raw_hypotheses"] = raw
    from collections import Counter
    print("grid: x values", len(xs), "a0 values", len(a0s), "raw", raw, "hits", len(hits), f"{time.time()-t0:.0f}s")
    print(Counter((h[0], h[1], h[2]) for h in hits))
