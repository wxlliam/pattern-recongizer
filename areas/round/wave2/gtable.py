"""Table of G_n(t, e) = det[ [z^(2i+t)] (1+2z+2z^2)^(i+j+e) ]_{0<=i,j<n} for small shifts, classified by odd part
(A = A059490, B = odd part of A059488, powers of 2, others) and by smoothness up to n = NMAX."""
import sys, json
from w2lib import *
from scanD import rows
from tilings2 import targets, odd
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14
R = rows(2, 2, 2 * NMAX + 12)
def tri(m, p):
    if m < 0 or p < 0 or p > 2 * m: return 0
    return R[m][p]
T = targets(NMAX + 2)
res = {}
for e in range(0, 6):
    for t in range(-3, 6):
        v = [det(lambda i, j: tri(i + j + e, 2 * i + t), n) for n in range(1, NMAX + 1)]
        if any(x == 0 for x in v): cls = "has zeros"
        elif not all(is_smooth(x, 4 * n + 12) for n, x in zip(range(1, 99), v)): cls = "not smooth (first bad n=%d)" % next(n for n, x in zip(range(1, 99), v) if not is_smooth(x, 4 * n + 12))
        else:
            o = [odd(x) for x in v]
            cls = "smooth, unclassified " + str(o[:5])
            if all(x == 1 for x in o): cls = "power of 2"
            for k, tv in T.items():
                for sh in (0, 1, 2):
                    if o[:8] == tv[sh:sh + 8]: cls = f"2^? * {k}(n+{sh})" if sh else f"2^? * {k}(n)"
        res[f"e={e},t={t}"] = {"class": cls, "vals": [str(x) for x in v[:8]]}
        print(f"e={e} t={t:+d}: {cls}   {v[:4]}")
json.dump(res, open("out/gtable.json", "w"), indent=1)
