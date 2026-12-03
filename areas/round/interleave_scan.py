"""Scan det[a(2i+j+r)] for interleaved products a(n) = b(floor((n+s)/2)) * c(floor((n+t)/2)),  b, c hypergeometric zoo members."""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from zoo import ZOO
from detscan import lpf
import flint
NAMES = ["catalan", "cbinom", "cbinom_odd", "fact", "dfact", "tern", "binom3", "quat", "binom4", "trinomcoef", "motzkin", "schroeder", "delannoy", "bell", "invol"]
N = 12
res = []; cnt = 0; seen = {}
for bi, bn in enumerate(NAMES):
    b = ZOO[bn](2 * N + 10)
    for cn in NAMES[bi:]:
        c = ZOO[cn](2 * N + 10)
        for s in (0, 1, 2):
            for t in (0, 1, 2):
                a = [b[(n + s) // 2] * c[(n + t) // 2] for n in range(3 * N + 4)]
                for r in (0, 1):
                    cnt += 1
                    d = [int(flint.fmpz_mat(n, n, [a[2 * i + j + r] for i in range(n) for j in range(n)]).det()) for n in range(1, N + 1)]
                    if not all(d) or abs(d[-1]).bit_length() < 40: continue
                    lps = [lpf(x) for x in d]
                    if all(l is not None and l <= 4 * n + 12 for n, l in enumerate(lps, 1)):
                        key = tuple(abs(x) for x in d[:8])
                        first = key not in seen
                        seen.setdefault(key, (bn, cn, s, t, r))
                        res.append({"b": bn, "c": cn, "s": s, "t": t, "r": r, "d": [str(x) for x in d]})
                        print(f"{bn:10} {cn:10} s={s} t={t} r={r} maxlp={max(lps)}", d[:6], "" if first else "(dup)", flush=True)
print("screened", cnt, "hits", len(res), "distinct", len(seen))
(Path(__file__).parent / "out/interleave_scan.json").write_text(json.dumps({"screened": cnt, "hits": res}))
