"""Miscellaneous verifications behind several ledger entries (prints everything it checks)."""
import sys, json; sys.path.insert(0,'.'); sys.path.insert(0,'areas/automata')
from fractions import Fraction
from common import *
from scan_ring import load
from hunter.detect import recur
from hunter import explain
S = load()
ns = list(range(3, 27))

# (a) GoE counts: order bound from the monoid of boolean 4x4 preimage matrices, and coincidence classes
def goe_monoid(rule):
    # states = (x_{i-1}, x_i) pairs; letter y: (a,b)->(b,c) allowed iff rule(a,b,c) == y
    def mat(y):
        m = 0
        for a in (0,1):
            for b in (0,1):
                for c in (0,1):
                    if (rule >> (4*a+2*b+c)) & 1 == y:
                        m |= 1 << ((2*a+b)*4 + (2*b+c))
        return m
    def mul(A, B):
        C = 0
        for i in range(4):
            rowA = (A >> (4*i)) & 15
            r = 0
            for k in range(4):
                if (rowA >> k) & 1: r |= (B >> (4*k)) & 15
            C |= r << (4*i)
        return C
    gens = [mat(0), mat(1)]
    ident = sum(1 << (5*i) for i in range(4))
    seen = {ident}; fr = [ident]
    while fr:
        nf = []
        for A in fr:
            for g in gens:
                B = mul(A, g)
                if B not in seen: seen.add(B); nf.append(B)
        fr = nf
    return len(seen)
def inp_comp(r):   # rule applied to complemented input
    out = 0
    for p in range(8):
        if (r >> (7-p)) & 1: out |= 1 << p
    return out
def out_comp(r): return 255 - r
def bigclass(r):
    cl = {r}
    while True:
        new = set()
        for x in cl: new |= {refl(x), inp_comp(x), out_comp(x)}
        if new <= cl: return min(cl)
        cl |= new
groups = {}
for r in REPS88: groups.setdefault(tuple(S[f"ring{r}.goe"]), []).append(r)
unexpl = 0
for seq, rs in groups.items():
    if len(rs) > 1 and len({bigclass(r) for r in rs}) > 1:
        unexpl += 1; print("GoE coincidence NOT explained by reflection/input-complement/output-complement:", rs, list(seq[:10]))
print("GoE coincidence groups among the 88 classes:", sum(1 for v in groups.values() if len(v) > 1), "unexplained:", unexpl)
cert = 0
for r in REPS88:
    seq = S[f"ring{r}.goe"]; bound = goe_monoid(r)
    c = recur.cfinite(seq, margin=0)
    if c and 2 * (bound + 1) <= len(seq):
        cert += 1
        if r in (1, 4, 7, 30, 90, 110): print("  rule", r, "GoE: monoid size", bound, "recurrence order", c["order"], [str(x) for x in c["coeffs"]])
    elif r in (22, 30, 110, 54): print("  rule", r, "GoE: monoid size", bound, "(too large to certify with", len(seq), "terms); guessed:", c and c["order"])
print("GoE recurrences certified by order bound for", cert, "of 88 rules")

# (b) rule 15: number of distinct cycle lengths vs number of divisors
d = lambda n: sum(1 for k in range(1, n+1) if n % k == 0)
print("rule 15 ndistinct:", S["ring15.ndistinct"], "d(n):", [d(n) for n in ns], "equal:", S["ring15.ndistinct"] == [d(n) for n in ns])

# (c) rule 18 / 126 / 146 / 122
c18, c126, c146, c122 = (S[f"ring{r}.cyc"] for r in (18, 126, 146, 122))
print("cyc18 == cyc126:", c18 == c126, " ncycles equal:", S["ring18.ncycles"] == S["ring126.ncycles"], " longest equal:", S["ring18.longest"] == S["ring126.longest"])
print("cyc146 == cyc18 + 1:", c146 == [x+1 for x in c18], " cyc122 == cyc18 + 2[n even]:", c122 == [x + (2 if n % 2 == 0 else 0) for x, n in zip(c18, ns)])
print("cyc134 == cyc6 + 1:", S["ring134.cyc"] == [x+1 for x in S["ring6.cyc"]])
print("cyc1 == cyc19 == fixed232:", S["ring1.cyc"] == S["ring19.cyc"] == S["ring232.fixed"])
# rule 164 longest vs rule 90
L90 = dict(zip(ns, S["ring90.longest"])); L90[2] = 1
def P90(m):  # longest cycle of rule 90 on ring m, by brute force for small m
    if m in L90: return L90[m]
    return None
ok = all(S["ring164.longest"][i] == (1 if n % 2 or (n//2 & (n//2 - 1)) == 0 else 2 * P90(n//2)) for i, n in enumerate(ns) if n % 2 or n//2 >= 3)
print("rule 164 longest = 1 (n odd or n/2 a power of 2) else 2*longest90(n/2):", ok, S["ring164.longest"])

# (d) sandpiles
P = json.load(open("areas/automata/data/seqpile.json"))
t, h = P["pile.tree3.topp"], P["pile.honey.topp"]
print("honeycomb vs 3-regular tree total topplings: first difference at n =", next(n for n in range(len(h)) if h[n] != t[n]))
def tree_formula(n):
    k = n // 3; L = (k+1).bit_length() - 1
    w = [(k+1) // 2**i - 1 for i in range(L+1)]            # w_i = u_i - u_{i+1}
    u = [sum(w[i:]) for i in range(L+1)]
    total = u[0] + sum(3 * 2**(r-1) * u[r] for r in range(1, L+1))
    digits = [w[i-1] - 2*w[i] if i <= L else w[i-1] for i in range(1, L+1)] if L >= 1 else []
    supp = (1 if n % 3 else 0) + sum(3 * 2**(r-1) for r in range(1, L+1) if (w[r-1] - 2*(w[r] if r <= L else 0)) > 0)
    return u[0], total, supp
bad = [n for n in range(len(t)) if tree_formula(n) != (P["pile.tree3.otop"][n], t[n], P["pile.tree3.supp"][n])]
print("tree3 sandpile formulas (root topplings, total topplings, support) vs simulation: mismatches", bad[:5], "tested n <=", len(t)-1)
