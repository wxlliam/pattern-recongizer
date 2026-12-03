"""Exact algebra behind proof.md, checked with sympy, plus cross-checks of the resulting
generating functions against (a) the OEIS equations for A135307 and A102403 and (b) the
independent letter-by-letter DP in dp.py."""
import sys, re
import sympy as sp
sys.path.insert(0, __file__.rsplit("/", 1)[0])
import dp

x, s, t, A, B, C = sp.symbols("x s t A B C")

# ---- the final step of the proof: from
#   (i)   s = x^2 + s (x + t)            (Lemma 5)
#   (ii)  t = x (s + t) + t (x + t)      (Lemma 6)
#   B = 1/(1 - x - t),  C = 1 + A B,  A = x + s + t   (Lemma 2)
# deduce A = x C.
Bv = 1 / (1 - x - t)
sv = sp.solve(sp.Eq(s, x**2 + s * (x + t)), s)[0]
assert sp.simplify(sv - x**2 * Bv) == 0                      # s = x^2 B
# (ii) with s = x^2 B is one polynomial equation for t:
eq_t = sp.together(t - x * (sv + t) - t * (x + t))
num_t = sp.factor(sp.numer(eq_t))
print("equation for t :", num_t, "= 0")
Av = x + sv + t
Cv = 1 + Av * Bv
gap = sp.together(Av - x * Cv)                                # want: 0 modulo eq for t
num_gap = sp.expand(sp.numer(gap)); den_gap = sp.factor(sp.denom(gap))
q, r = sp.div(sp.Poly(num_gap, t), sp.Poly(sp.expand(sp.numer(eq_t)), t))
print("A - xC = (", sp.factor(q.as_expr()), ") * (equation for t) /", den_gap, "  remainder:", r.as_expr())
assert r.as_expr() == 0
# the same thing without solving anything: A - xC = [ (ii)-defect + (1 - x - t) * 0 ... ] shown symbolically:
#   (1-x-t)(A - xC) = (1-x-t)(x+s+t) - x(1-x-t) - x(x+s+t) = [s(1-x-t) - x^2] + [t(1-x-t) - x(s+t)]
lhs = sp.expand((1 - x - t) * (x + s + t) - x * (1 - x - t) - x * (x + s + t))
rhs = sp.expand((s * (1 - x - t) - x**2) + (t * (1 - x - t) - x * (s + t)))
assert lhs == rhs
print("identity (1-x-t)(A - xC) = [(i) defect] + [(ii) defect]  verified")

# ---- minimal polynomials: C and B versus the OEIS equations
u = sp.symbols("u")                                           # u = 1/B = 1 - x - t
cubic_u = sp.expand(sp.numer(sp.together(eq_t.subs(t, 1 - x - u))))
print("equation for u = 1/B :", sp.factor(cubic_u), "= 0")
Bs = sp.symbols("Bs")
polyB = sp.expand(sp.numer(sp.together(cubic_u.subs(u, 1 / Bs))))
oeisB = x**3 * Bs**3 + x * (1 - x) * Bs**2 - Bs + 1          # A102403: z^3 G^3 + z(1-z) G^2 - G + 1 = 0
assert sp.expand(polyB - oeisB) == 0 or sp.expand(polyB + oeisB) == 0
Cs = sp.symbols("Cs")                                         # C = 1/(1 - xB)  =>  B = (C-1)/(xC)
polyC = sp.factor(sp.numer(sp.together(oeisB.subs(Bs, (Cs - 1) / (x * Cs)))))
oeisC = x * Cs**3 - (x + 1) * Cs**2 + (2 * x + 1) * Cs - x    # A135307 (Rowland): x f^3 - (x+1) f^2 + (2x+1) f - x = 0
print("equation for C :", polyC, "= 0")
assert sp.expand(polyC - oeisC) == 0 or sp.expand(polyC + oeisC) == 0
print("B satisfies the A102403 equation and C the A135307 equation (given C = 1/(1-xB)).")

# ---- series from the cubic, compared with the DP (different method) for all n <= N
N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
b = [1]; B2 = []; B3 = []           # B = 1 + x(1-x)B^2 + x^3 B^3
for n in range(1, N + 1):
    B2.append(sum(b[i] * b[n - 1 - i] for i in range(n)))               # [x^(n-1)] B^2
    if n >= 3:
        m = n - 3
        B3.append(sum(B2[i] * b[m - i] for i in range(m + 1)))          # [x^(n-3)] B^3
    b.append(B2[n - 1] - (B2[n - 2] if n >= 2 else 0) + (B3[n - 3] if n >= 3 else 0))
c = [1]
for n in range(1, N + 1):
    c.append(sum(b[k - 1] * c[n - k] for k in range(1, n + 1)))         # C = 1 + x B C
f = [0] + [sum(c[k - 1] * b[n - k] for k in range(1, n + 1)) for n in range(1, N + 1)]   # F = x C B
print("b:", b[:14]); print("c:", c[:14])
res = dp.run(N)
bad = [n for (n, cn, fn) in res if cn != c[n] or fn != f[n] or cn != fn]
print(f"DP (count, hills) vs series from the cubic, n = 1..{N}: mismatches = {bad}")
assert not bad
# by-position refinement against the definition-level brute force log (n <= 14)
try:
    for line in open(__file__.rsplit("/", 1)[0] + "/brute2.log"):
        m = re.match(r"(\d+) (\d+) (\d+) \w+ \[(.*)\]", line)
        if m:
            n = int(m.group(1)); vec = list(map(int, m.group(4).split(",")))
            assert vec == [c[k - 1] * b[n - k] for k in range(1, n + 1)], n
            assert int(m.group(2)) == c[n] == int(m.group(3))
    print("by-position vectors of brute2.log (n <= 14) equal c_{k-1} b_{n-k}: OK")
except FileNotFoundError:
    print("brute2.log not found; skipped")
