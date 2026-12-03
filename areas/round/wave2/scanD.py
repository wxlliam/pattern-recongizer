"""Scan D: determinants whose entries are trinomial coefficients with the power tied to the matrix index:
  M[i][j] = [z^p] (1 + b z + d z^2)^m,  m = al*i + be*j + e0,  p = m + g1*i + g2*j + s   (p = m is the central coefficient).
Output out/scanD.jsonl"""
import json, time
from w2lib import *
import os
SUF = '' if os.environ.get('W2_SLOPE', '4') == '4' else '_s' + os.environ['W2_SLOPE']
from hunter import budget
import flint
def rows(b, d, M):
    out = [[1]]
    for m in range(1, M + 1):
        prev = out[-1]; cur = [0] * (2 * m + 1)
        for k, v in enumerate(prev):
            cur[k] += v; cur[k + 1] += b * v; cur[k + 2] += d * v
        out.append(cur)
    return out
BD = [(1, 1), (3, 2), (2, 2), (1, -1), (0, 1), (3, 1), (1, 2), (2, -1), (4, 1), (2, 3), (4, 3), (1, 3), (0, -1), (2, 1), (1, 0), (5, 4), (4, 2), (6, 1)]
AB = [(1, 1), (1, 0), (2, 0), (2, 1), (1, 2), (2, 2), (0, 1), (0, 2)]
G = [(1, -1), (-1, 1), (1, 1), (0, -1), (0, 1), (-1, 0), (1, 0), (0, -2), (1, -2), (2, -1), (-2, 1), (-1, 2), (0, 0), (-1, -1), (2, -2), (-2, 2)]
if __name__ == "__main__":
    t0 = time.time(); raw = hits = 0; seen = {}
    with budget("S2-round", "wave2 scanD: trinomial-coefficient determinants with index-tied power") as bud, open("out/scanD%s.jsonl" % SUF, "w") as fo:
        for (b, d) in BD:
            R = rows(b, d, 4 * 13 + 4)
            def tri(m, p):
                if m < 0 or p < 0 or p > 2 * m: return 0
                return R[m][p]
            for (al, be) in AB:
                for (g1, g2) in G:
                    for s in (0, 1, -1):
                        for e0 in (0, 1, 2):
                            raw += 1
                            f = lambda i, j: tri(al * i + be * j + e0, al * i + be * j + e0 + g1 * i + g2 * j + s)
                            ok = True
                            for n in (5, 6, 7):
                                v = det(f, n)
                                if v == 0 or not is_smooth(v, sb(n)): ok = False; break
                            if not ok: continue
                            vals = detseq(f, 12)
                            if not round_seq(vals): continue
                            key = tuple(abs(v) for v in vals); dup = seen.get(key); seen.setdefault(key, 1)
                            hits += 1
                            fo.write(json.dumps({"b": b, "d": d, "al": al, "be": be, "g1": g1, "g2": g2, "s": s, "e0": e0, "dup": dup is not None, "vals": [str(v) for v in vals]}) + "\n")
        bud["raw_hypotheses"] = raw
    print(f"scanD raw {raw} hits {hits} distinct {len(seen)} {time.time()-t0:.0f}s")
