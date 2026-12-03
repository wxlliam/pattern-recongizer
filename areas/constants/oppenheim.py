"""Oppenheim-type expansions  x = 1/a1 + (1/r(a1)) (1/a2 + (1/r(a2)) (1/a3 + ...)),  digit a = floor(1/x)+1,
T(x) = r(a) (x - 1/a), for several integer multipliers r(a) <= a(a-1).  r = a(a-1) is Lueroth, r = a is Engel."""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from gmpy2 import mpq
import lib, zoo
R = {"a-1": lambda a: a - 1, "(a-1)^2": lambda a: (a - 1) ** 2, "2(a-1)": lambda a: 2 * (a - 1), "a(a-1)/2": lambda a: a * (a - 1) // 2,
     "a+1": lambda a: a + 1 if a >= 3 else None, "a^2-a-1": lambda a: a * a - a - 1, "2a": lambda a: 2 * a if a >= 3 else None,
     "a^2-2a": lambda a: a * a - 2 * a if a >= 3 else None}
def expand(lo, hi, r, max_terms=300):
    out = []
    while len(out) < max_terms:
        if lo <= 0: break
        a, b = lib._floor_inv(lo) + 1, lib._floor_inv(hi) + 1
        if a != b: break
        m = r(a)
        if m is None or m <= 0: return None
        out.append(int(a))
        lo, hi = (lo - mpq(1, a)) * m, (hi - mpq(1, a)) * m
    return out[:-1]
def short(x):
    s = str(x); return s if len(s) <= 10 else s[:4] + '..(' + str(len(s)) + 'd)'
bits = int(sys.argv[1])
targets = {}
for d in range(2, 40):
    if math.isqrt(d) ** 2 != d:
        targets[f"sqrt({d})"] = lambda b, d=d: lib.arb_bracket(lambda f: f.arb(d).sqrt(), b)
        targets[f"(1+sqrt({d}))/2"] = lambda b, d=d: lib.arb_bracket(lambda f: (1 + f.arb(d).sqrt()) / 2, b)
for n, (desc, fn) in zoo.ZOO.items():
    if not n[:2] in ("S+", "S-", "P+", "P-", "QS", "QP"):
        targets[n] = fn
for n in ["S+[2^|2^n]", "S+[F|2^n]", "S+[L|2^n]", "S+[2^+1|2^n]", "QS+[2,1,0]", "QS+[2,0,1]", "S+[2^|n^2]", "S+[2^|T(n)]", "P+[2^|n]", "P-[2^|n]", "S+[2^-1|n]", "S+[F|n]"]:
    targets[n] = zoo.ZOO[n][1]
found = 0
for n, fn in targets.items():
    lo, hi = fn(bits)
    fb = lib.frac_bracket(mpq(lo), mpq(hi))
    if not fb: continue
    for rn, r in R.items():
        e = expand(fb[0], fb[1], r)
        if not e or len(e) < 8: continue
        fl = lib.detect_all(e)
        generic = {"a-1": 60, "a+1": 60, "2(a-1)": 60, "2a": 60}.get(rn, 250)
        sparse = len(e) < 0.4 * generic * (bits / 2000) ** 0.5 and rn not in ("a-1", "a+1", "2(a-1)", "2a")
        if fl and set(fl) - {"palindrome"} or sparse:
            found += 1
            print(n, "| r =", rn, "|", len(e), [short(t) for t in e[:16]], {k: v for k, v in fl.items() if k != "palindrome"} if fl else "SPARSE")
print("flagged", found, "of", len(targets) * len(R))
