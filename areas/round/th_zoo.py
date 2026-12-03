"""Toeplitz +- Hankel scan over the whole zoo (and simple derived sequences, and geometric rescalings a(n) t^n)."""
import sys, json, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
from zoo import ZOO
from detscan import DERIVED, lpf
from toeplitz_hankel import TYPES, th_det, is_round_seq
from hunter.detect import recur
N = 12
res = []; cnt = 0; t0 = time.time()
SC = {"1": lambda n: 1, "(-1)^n": lambda n: (-1) ** n, "2^n": lambda n: 2 ** n, "(-2)^n": lambda n: (-2) ** n, "3^n": lambda n: 3 ** n, "(-3)^n": lambda n: (-3)**n, "4^n": lambda n: 4**n, "(-4)^n": lambda n: (-4)**n}
for sname, sf in ZOO.items():
    base = sf(2 * N + 12)
    for dname in ("id", "a+a+", "a+-a", "(n+1)a", "(2n+1)a", "even", "odd", "a-1", "a+1"):
        a0 = DERIVED[dname](base)
        if len(a0) < 2 * N + 4: continue
        for scn, sc in SC.items():
            if dname != "id" and scn != "1": continue
            a = [x * sc(i) for i, x in enumerate(a0)]
            for typ in TYPES:
                cnt += 1
                d = [th_det(a, typ, n) for n in range(1, N + 1)]
                tag = None
                if is_round_seq(d, minbits=30): tag = "round"
                else:
                    tail = d[2:]
                    if any(tail) and any(all(tail[i] == tail[i + P] for i in range(len(tail) - P)) for P in range(1, 4)): tag = "periodic"
                    elif any(tail):
                        r = recur.cfinite(d, margin=4)
                        if r and r["order"] <= 2: tag = "cfinite%d" % r["order"]
                if tag:
                    res.append({"seq": sname, "der": dname, "scale": scn, "typ": typ, "tag": tag, "d": [str(x) for x in d]})
                    print(f"{sname:10} {dname:8} {scn:7} {typ:5} {tag:9}", d[:7], flush=True)
print("screened", cnt, "hits", len(res), round(time.time() - t0, 1))
(Path(__file__).parent / "out/th_zoo.json").write_text(json.dumps({"screened": cnt, "hits": res}))
