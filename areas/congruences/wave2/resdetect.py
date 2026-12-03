"""Wave-2 residue detector: a(n) mod p^k is a function of a few digit statistics of n.

    .venv/bin/python areas/congruences/wave2/resdetect.py 2047

For each sequence, prime p and key function t(n), find the largest k <= KMAX[p] such that, on the discovery
range n < DISC, a(n) mod p^k depends only on t(n) and is not constant; then test the same on the holdout.
Also the parameter-free 'digit product' law a(n) == prod_i a(n_i) (mod p^k) over the base-p digits n_i.
Writes data/hits_res.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2]))
import zoo2
from analyze import digits, sp, vp_int, DISC

KMAX = {2: 16, 3: 9, 5: 6, 7: 5}
KMIN = {2: 3, 3: 2, 5: 2, 7: 2}


def keys(p, N):
    ns = range(N + 1)
    dg = [digits(n, p) for n in ns]
    K = {}
    K[f"s{p}(n) mod 2"] = [sum(d) % 2 for d in dg]
    K[f"s{p}(n)"] = [sum(d) for d in dg]
    K[f"v{p}(n) (n>=1)"] = [vp_int(n, p) if n else -1 for n in ns]
    K[f"v{p}(n+1)"] = [vp_int(n + 1, p) for n in ns]
    if p == 2:
        e11 = [sum(1 for i in range(len(d) - 1) if d[i] == 1 and d[i + 1] == 1) for d in dg]
        K["#11(n) mod 2 (Rudin-Shapiro)"] = [x % 2 for x in e11]
        K["(s2 mod 2, #11 mod 2)"] = [2 * (sum(d) % 2) + x % 2 for d, x in zip(dg, e11)]
        K["s2(n) mod 4"] = [sum(d) % 4 for d in dg]
        K["blocks of 1s"] = [sum(1 for i, x in enumerate(d) if x and (i == 0 or d[i - 1] == 0)) for d in dg]
        K["(s2(n), n mod 2)"] = [2 * sum(d) + n % 2 for d, n in zip(dg, ns)]
    else:
        K["#nonzero digits"] = [sum(1 for x in d if x) for d in dg]
        K["#digit1"] = [d.count(1) for d in dg]
        K[f"s{p}(n) mod {p - 1}"] = [sum(d) % (p - 1) for d in dg]
        for dd in range(1, p):
            K[f"#digit{dd} mod 2"] = [d.count(dd) % 2 for d in dg]
    return {k: np.array(v, dtype=np.int64) for k, v in K.items()}


def is_function(key, r, lo, hi):
    """True iff r is a function of key on [lo, hi); returns (ok, table) with the table from [0, hi)."""
    tab = {}
    for n in range(lo, hi):
        k = int(key[n])
        if k < 0:
            continue
        v = int(r[n])
        if tab.setdefault(k, v) != v:
            return False, None
    return True, tab


def main():
    from hunter import budget
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2047
    spc = zoo2.specs()
    R = zoo2.load(N)
    hits, raw = [], 0
    with budget("S5-congruences", f"wave2 residue detector: digit-statistic keys, n<{DISC} discovery, holdout to {N}") as b:
        for p in zoo2.PRIMES:
            KS = keys(p, N)
            dig = [digits(n, p) for n in range(N + 1)]
            seen = set()
            for i in range(len(spc)):
                for var in range(5):
                    a = R[p][i, var]
                    red = {k: (a % np.uint64(p ** k)).astype(np.int64) for k in range(1, KMAX[p] + 1)}
                    h = red[KMAX[p]][:DISC].tobytes()
                    if h in seen:
                        continue
                    seen.add(h)
                    name = f"{spc[i][0]}/{zoo2.VARIANTS[var]}"
                    # periodic sequences mod p^KMIN are boring: skip if period <= 64
                    base = red[KMIN[p]]
                    if any((base[q:DISC] == base[:DISC - q]).all() for q in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 16, 25, 27, 32, 49, 64)):
                        continue
                    for kn, key in KS.items():
                        raw += 1
                        best = None
                        for k in range(KMIN[p], KMAX[p] + 1):
                            ok, tab = is_function(key, red[k], 0, DISC)
                            if not ok:
                                break
                            best = (k, tab)
                        if best is None:
                            continue
                        k, tab = best
                        if len(set(tab.values())) < 2 or len(tab) > 40:
                            continue
                        okh, tabh = is_function(key, red[k], 0, N + 1)
                        hits.append({"p": p, "k": k, "name": name, "desc": spc[i][1], "var": zoo2.VARDESC[var], "key": kn,
                                     "table": {str(a_): int(b_) for a_, b_ in sorted(tab.items())}, "holdout_ok": bool(okh),
                                     "saturated": k == KMAX[p], "head": [int(x) for x in red[k][:24]]})
                    # digit product law
                    raw += 1
                    best = None
                    for k in range(KMIN[p], KMAX[p] + 1):
                        m = p ** k
                        d0 = [int(red[k][d]) for d in range(p)]
                        ok = True
                        for n in range(p, DISC):
                            t = 1
                            for d in dig[n]:
                                t = t * d0[d] % m
                            if t != int(red[k][n]):
                                ok = False
                                break
                        if not ok:
                            break
                        best = k
                    if best:
                        k = best
                        m = p ** k
                        d0 = [int(red[k][d]) for d in range(p)]
                        okh = True
                        for n in range(DISC, N + 1):
                            t = 1
                            for d in dig[n]:
                                t = t * d0[d] % m
                            if t != int(red[k][n]):
                                okh = False
                                break
                        if len(set(d0)) > 1:
                            hits.append({"p": p, "k": k, "name": name, "desc": spc[i][1], "var": zoo2.VARDESC[var], "key": "digit product",
                                         "table": {str(d): d0[d] for d in range(p)}, "holdout_ok": okh, "saturated": k == KMAX[p],
                                         "head": [int(x) for x in red[k][:24]]})
            print("p", p, "hits so far", len(hits), flush=True)
        b["raw_hypotheses"] = raw
    (zoo2.DATA / "hits_res.json").write_text(json.dumps(hits, indent=0))
    print("raw", raw, "hits", len(hits), "holdout ok", sum(1 for h in hits if h["holdout_ok"]))


if __name__ == "__main__":
    main()
