"""Detectors over the zoo on the discovery range.  Writes data/detect_<name>.json.

    python areas/congruences/detect.py super|resid|val|lucas
"""
from __future__ import annotations

import json
import sys
from math import gcd
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
from hunter import budget
from hunter.detect import congr
from hunter.detect.match import is_boring
import zoo

STRAT = "S5-congruences"
PRIMES = congr.primes_upto(2000)
PSUM_M = (1, -1, 2, 4, -4, 8, 16)


def leg(a):
    return lambda p: congr.legendre(a, p)


def targets_for(a1=None):
    T = {"0": lambda p: 0, "1": lambda p: 1, "-1": lambda p: -1, "2": lambda p: 2,
         "(-1|p)": leg(-1), "(2|p)": leg(2), "(-2|p)": leg(-2), "(3|p)": leg(3),
         "(-3|p)": leg(-3), "(5|p)": leg(5), "p": lambda p: p}
    if a1 is not None and str(a1) not in T:
        T[f"a(1)={a1}"] = lambda p: a1
    return T


def super_detect():
    Z = zoo.build()
    hits, tried = [], 0
    for name, rec in Z.items():
        s = rec["terms"]
        if is_boring(s[:40]):
            continue
        N = len(s) - 1
        ps = [p for p in PRIMES if 5 <= p <= N]
        if len(ps) < 12:
            continue
        T = targets_for(s[1])
        forms = {
            "a(p)": (lambda p: s[p], ps),
            "a(p-1)": (lambda p: s[p - 1], ps),
        }
        ps2 = [p for p in ps if 2 * p <= N]
        if len(ps2) >= 12:
            forms["a(2p)-a(2)"] = (lambda p: s[2 * p] - s[2], ps2)
            forms["a(2p-1)"] = (lambda p: s[2 * p - 1], ps2)
        for m in PSUM_M:
            def f(p, m=m):
                M = p ** 4
                inv = pow(m, -1, M)
                t, w = 0, 1
                for k in range(p):
                    t = (t + s[k] * w) % M
                    w = w * inv % M
                return t
            forms[f"sum_(k<p) a(k)/({m})^k"] = (f, [p for p in ps if p <= min(N, 300)])
        for fname, (f, pl) in forms.items():
            tried += len(T)
            h = congr.prime_congruence(f, pl, max_k=4, targets=T)
            if h:
                # all hits, not only the best: rerun per target to list every target at its best k
                vals = {p: f(p) for p in pl}
                for tn, tf in T.items():
                    for k in range(4, 0, -1):
                        bad = [p for p in pl if (vals[p] - tf(p)) % p ** k]
                        if not bad:
                            if tn == "p" and k == 1:
                                break
                            hits.append({"seq": name, "form": fname, "target": tn, "k": k,
                                         "primes": [pl[0], pl[-1], len(pl)]})
                            break
    return hits, tried


PP = [2, 4, 8, 16, 32, 64, 3, 9, 27, 5, 25, 7, 49, 11, 13, 17, 19, 23, 29, 31]


def resid_detect():
    Z = zoo.build()
    hits, tried = [], 0
    for name, rec in Z.items():
        s = rec["terms"]
        if is_boring(s[:40]):
            continue
        n0 = 4
        N = len(s) - n0
        for m in PP:
            tried += 1
            seen = set(x % m for x in s[n0:])
            miss = sorted(set(range(m)) - seen)
            if not miss:
                continue
            # chance that a uniform random sequence misses these residues
            import math
            logp = N * math.log(1 - len(miss) / m) + math.log(math.comb(m, len(miss)))
            if logp < math.log(1e-9) or (len(miss) / m > 0.2 and logp < math.log(1e-6)):
                hits.append({"seq": name, "m": m, "missing": miss, "seen": sorted(seen), "N": len(s) - 1,
                             "log2p": round(logp / math.log(2), 1)})
    return hits, tried


def digits(n, p):
    d = []
    while n:
        d.append(n % p)
        n //= p
    return d


def val_detect():
    Z = zoo.build()
    hits, tried = [], 0
    for name, rec in Z.items():
        s = rec["terms"]
        if is_boring(s[:40]):
            continue
        N = min(len(s) - 1, 600)
        for p in (2, 3, 5):
            vs = [congr.vp(s[n], p) for n in range(N + 1)]
            if any(v is None for v in vs[1:]):
                # zeros: only test the "nonzero mod p iff" rules
                pass
            S = lambda n: sum(digits(n, p))
            menu = {
                "0": lambda n: 0,
                "s_p(n)/(p-1)": lambda n: S(n) / (p - 1),
                "s_p(n)": lambda n: S(n),
                "s_p(n)-1": lambda n: S(n) - 1,
                "s_p(n+1)-1": lambda n: S(n + 1) - 1,
                "s_p(n+1)": lambda n: S(n + 1),
                "v_p(n)": lambda n: congr.vp(n, p),
                "v_p(n+1)": lambda n: congr.vp(n + 1, p),
                "v_p(n+2)": lambda n: congr.vp(n + 2, p),
                "v_p(n)+1": lambda n: congr.vp(n, p) + 1,
                "v_p(n+1)+1": lambda n: congr.vp(n + 1, p) + 1,
                "#carries n+n": lambda n: (2 * S(n) - S(2 * n)) / (p - 1),
                "#carries n+n+n": lambda n: (3 * S(n) - S(3 * n)) / (p - 1),
                "#carries (n+1)+n": lambda n: (S(n) + S(n + 1) - S(2 * n + 1)) / (p - 1),
                "v_p(n!)": lambda n: (n - S(n)) / (p - 1),
                "v_p(floor(n/2)!)": lambda n: (n // 2 - S(n // 2)) / (p - 1),
                "#digits equal 1": lambda n: digits(n, p).count(1),
                "#digits equal p-1": lambda n: digits(n, p).count(p - 1),
            }
            if all(v is not None for v in vs[2:]) and len(set(vs[2:])) > 1:
                for mn, mf in menu.items():
                    tried += 1
                    if all(vs[n] == mf(n) for n in range(2, N + 1)):
                        hits.append({"seq": name, "p": p, "rule": "v_p(a(n)) = " + mn, "N": N,
                                     "nontrivial": len(set(vs[2:]))})
            # non-divisibility set rules
            nz = [n for n in range(N + 1) if s[n] % p]
            sets = {
                "always": lambda n: True,
                "n = p^k - 1": lambda n: all(d == p - 1 for d in digits(n, p)),
                "n = p^k": lambda n: n > 0 and digits(n, p).count(0) == len(digits(n, p)) - 1 and digits(n, p)[-1] == 1,
                "n = p^k - 2": lambda n: all(d == p - 1 for d in digits(n + 1, p)),
                "n = 0 or p^k": lambda n: n == 0 or (digits(n, p).count(0) == len(digits(n, p)) - 1 and digits(n, p)[-1] == 1),
                "all digits < p/2": lambda n: all(2 * d < p for d in digits(n, p)),
                "all digits <= p/2": lambda n: all(2 * d <= p for d in digits(n, p)),
                "all digits of n in {0,1}": lambda n: all(d <= 1 for d in digits(n, p)),
                "no digit p-1": lambda n: all(d != p - 1 for d in digits(n, p)),
                "no two adjacent nonzero digits (base p)": lambda n: all(not (a and b) for a, b in zip(digits(n, p), digits(n, p)[1:])),
                "n even": lambda n: n % 2 == 0,
                "n odd": lambda n: n % 2 == 1,
                "s_p(n) <= 1": lambda n: S(n) <= 1,
                "s_p(n) <= 2": lambda n: S(n) <= 2,
                "s_p(n+1) <= 2": lambda n: S(n + 1) <= 2,
                "p does not divide n": lambda n: n % p != 0,
                "p does not divide n+1": lambda n: (n + 1) % p != 0,
            }
            if 0 < len(nz) < N + 1 or True:
                for sn, sf in sets.items():
                    tried += 1
                    if nz[2 if nz[:2] == [0, 1] else 0:] == [n for n in range(N + 1) if sf(n)][2 if nz[:2] == [0, 1] else 0:] \
                            and all((s[n] % p != 0) == sf(n) for n in range(3, N + 1)):
                        hits.append({"seq": name, "p": p, "rule": f"p does not divide a(n) iff {sn}", "N": N,
                                     "count_nz": len(nz)})
    return hits, tried


def lucas_detect():
    Z = zoo.build()
    hits, tried = [], 0
    for name, rec in Z.items():
        s = rec["terms"]
        if is_boring(s[:40]):
            continue
        N = len(s) - 1
        ok = []
        for p in (2, 3, 5, 7, 11, 13):
            tried += 1
            if s[0] % p != 1 % p:
                continue
            good = True
            for n in range(1, N // p + 1):
                for k in range(p):
                    if p * n + k <= N and (s[p * n + k] - s[n] * s[k]) % p:
                        good = False
                        break
                if not good:
                    break
            if good:
                ok.append(p)
        if ok:
            hits.append({"seq": name, "lucas_primes": ok, "N": N})
    return hits, tried


if __name__ == "__main__":
    which = sys.argv[1]
    fn = {"super": super_detect, "resid": resid_detect, "val": val_detect, "lucas": lucas_detect}[which]
    with budget(STRAT, "detect " + which) as b:
        hits, tried = fn()
        b["raw_hypotheses"] = tried
    (HERE / "data" / f"detect_{which}.json").write_text(json.dumps({"tried": tried, "hits": hits}, indent=0))
    print(which, "tried", tried, "hits", len(hits))
