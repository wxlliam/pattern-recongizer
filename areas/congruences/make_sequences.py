"""Write areas/congruences/sequences.jsonl: every distinct non-boring integer sequence computed in this area
(<= 60 terms each), for the cross-area matching pass.   usage: .venv/bin/python areas/congruences/make_sequences.py"""
import json
import sys
from fractions import Fraction as F
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
from hunter.detect.match import is_boring
import zoo
import partlike

NT = 60
out, seen = [], set()


def put(name, desc, offset, terms):
    terms = [int(t) for t in terms[:NT]]
    key = tuple(terms)
    if len(terms) < 12 or is_boring(terms) or key in seen:
        return
    seen.add(key)
    out.append({"name": name, "desc": desc, "offset": offset, "terms": terms})


# 1. the zoo
for name, rec in zoo.build().items():
    d = rec["desc"]
    if rec["family"] == "binsum":
        d = "a(n) = " + d.replace("sum_k", "sum_{k=0..n}") + " (binomial-sum family B(a,b,c,x))"
    put("S5:" + name, d, 0, rec["terms"])

# 2. generalized central trinomial coefficients and partial sums from the S5-0001 law
def T(b, c, n):
    return sum(comb(n, 2 * k) * comb(2 * k, k) * b ** (n - 2 * k) * c ** k for k in range(n // 2 + 1))

for b, c, note in [(4, 3, "= sum_k C(n,k)^2 3^k"), (7, 12, "= sum_k C(n,k)^2 3^k 4^(n-k) = P_n(7)"), (5, 4, "= sum_k C(n,k)^2 4^k"),
                   (4, 2, "= sum_k C(n,k)^2 (2+sqrt2)^k (2-sqrt2)^(n-k)"), (4, 1, "= sum_k C(n,k)^2 (2+sqrt3)^k (2-sqrt3)^(n-k)"),
                   (3, 1, "= sum_k C(n,k)^2 phi^(2k) phi^(-2(n-k)), phi golden ratio"), (5, 5, "u,v = (5+-sqrt5)/2"),
                   (6, 7, "u,v = 3+-sqrt2"), (5, 2, ""), (6, 4, "u,v = 3+-sqrt5"), (8, 4, "u,v = 4+-2sqrt3"), (3, 3, ""), (2, 2, ""), (2, 3, "")]:
    ts = [T(b, c, n) for n in range(NT)]
    put(f"S5:T({b},{c})", f"a(n) = [t^n](t^2+{b}t+{c})^n, generalized central trinomial coefficient T_n({b},{c}) {note}".strip(), 0, ts)
    ps, s = [], 0
    for t in ts:
        s += t
        ps.append(s)
    put(f"S5:psumT({b},{c})", f"a(n) = sum_{{m=0..n}} T_m({b},{c}), T_m(b,c) = [t^m](t^2+bt+c)^m", 0, ps)

# 3. sums of even powers of binomial coefficients (S5-0003)
for e in (5, 6, 8, 10):
    put(f"S5:binpow{e}", f"a(n) = sum_{{k=0..n}} C(n,k)^{e}", 0, [sum(comb(n, k) ** e for k in range(n + 1)) for n in range(NT)])

# 4. arithmetic functions
ar = json.loads((HERE / "data" / "arith_terms.json").read_text())
AD = {"phi": "Euler phi(n)", "sigma": "sigma(n), sum of divisors", "d": "d(n), number of divisors", "rad": "rad(n), squarefree kernel",
      "pillai": "Pillai's function sum_{k=1..n} gcd(k,n)", "d*d": "(d*d)(n) Dirichlet square of d = d_4(n)",
      "phi*phi": "(phi*phi)(n) Dirichlet square of phi", "sigma*sigma": "(sigma*sigma)(n) Dirichlet square of sigma",
      "sigma(n^2)-ish: sigma*d": "sigma(n)*d(n) (pointwise product)"}
for k, v in ar.items():
    nm = "sigma_times_d" if k.startswith("sigma(n^2)") else k
    put("S5:arith:" + nm, "a(n) = " + AD.get(k, k + " with phi = Euler phi, sigma = sum of divisors, d = number of divisors, rad = squarefree kernel, "
        "f(g) = composition f(g(n)), * = Dirichlet convolution unless marked pointwise"), 1, v)

# 5. eta quotients (exact integer coefficients, 60 terms)
def mul(a, b):
    c = [0] * NT
    for i, x in enumerate(a):
        if x:
            for j in range(NT - i):
                c[i + j] += x * b[j]
    return c

def fk(k):
    c = [0] * NT
    j = 0
    while k * j * (3 * j - 1) // 2 < NT:
        for e in {k * j * (3 * j - 1) // 2, k * j * (3 * j + 1) // 2}:
            if e < NT:
                c[e] += (-1) ** j
        j += 1
    return c

def inv(a):
    b = [0] * NT
    b[0] = 1
    for n in range(1, NT):
        b[n] = -sum(a[i] * b[n - i] for i in range(1, n + 1))
    return b

Fk, Ik = {}, {}
for nm, ex in partlike.family().items():
    r = [1] + [0] * (NT - 1)
    for k, e in ex.items():
        if k not in Fk:
            Fk[k] = fk(k)
            Ik[k] = inv(Fk[k])
        for _ in range(abs(e)):
            r = mul(r, Fk[k] if e > 0 else Ik[k])
    put("S5:eta:" + nm, "a(n) = [q^n] " + " * ".join(f"f{k}^{e}" for k, e in sorted(ex.items())) + ", f_k = prod_{m>=1} (1 - q^(k m))", 0, r)

with open(HERE / "sequences.jsonl", "w") as f:
    for r in out:
        f.write(json.dumps(r) + "\n")
print(len(out), "sequences written")
