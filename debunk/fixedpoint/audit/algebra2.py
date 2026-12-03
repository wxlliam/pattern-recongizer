"""Referee: redo the generating-function algebra of Sections 4-5 with sympy, from Lemma 6 only."""
import sympy as sp
x, s, t, B, C, A, F = sp.symbols('x s t B C A F')
# Lemma 6 as polynomial relations
e1 = sp.expand(s - (x**2 + s*(x + t)))
e2 = sp.expand(t - (x*(s + t) + t*(x + t)))
# definitions: B = 1/(1-x-t), A = x+s+t, C = 1 + A B (Lemma 2), F = x C B (Lemma 1)
Bx = 1/(1 - x - t); Ax = x + s + t; Cx = 1 + Ax*Bx; Fx = x*Cx*Bx
# (1) claimed identity (1-x-t)(A - xC) = e1 + e2 as polynomials in x,s,t (no relation used)
lhs = sp.simplify((1 - x - t)*(Ax - x*Cx)); print("(1-x-t)(A-xC) - (e1+e2) =", sp.simplify(lhs - (e1 + e2)))
# (2) F - (C-1) = (xC - A) B identically
print("F-(C-1) - (xC-A)B =", sp.simplify(Fx - (Cx - 1) - (x*Cx - Ax)*Bx))
# (3) solve the system as power series and check A = xC, F = C-1 to high order
N = 40
ss = [0]*(N+1); tt = [0]*(N+1)
def mul(a, b): return [sum(a[i]*b[k-i] for i in range(k+1)) for k in range(N+1)]
xs = [0, 1] + [0]*(N-1)
for _ in range(N + 2):
    xt = [xs[i] + tt[i] for i in range(N+1)]
    ns = mul(ss, xt); ns[2] += 1
    st = [ss[i] + tt[i] for i in range(N+1)]
    nt = [a + b for a, b in zip(mul(xs, st), mul(tt, xt))]
    ss, tt = ns, nt
Bs = [1] + [0]*N
xt = [xs[i] + tt[i] for i in range(N+1)]
for _ in range(N + 2):
    Bs = [a + b for a, b in zip([1] + [0]*N, mul(xt, Bs))]
As = [xs[i] + ss[i] + tt[i] for i in range(N+1)]
Cs = [a + b for a, b in zip([1] + [0]*N, mul(As, Bs))]
Fs = mul(xs, mul(Cs, Bs))
print("series A == xC to degree", N, ":", As == mul(xs, Cs))
print("series F == C-1 to degree", N, ":", Fs == [0] + Cs[1:])
print("c_n:", Cs[:12]); print("b_n:", Bs[:12])
# (4) the two cubics of Section 5, as series identities
def pw(a, k):
    r = [1] + [0]*N
    for _ in range(k): r = mul(r, a)
    return r
x1 = [0, 1] + [0]*(N-1); x3 = pw(xs, 3); xomx = [0, 1, -1] + [0]*(N-2)
rhsB = [a + b + c for a, b, c in zip([1] + [0]*N, mul(xomx, pw(Bs, 2)), mul(x3, pw(Bs, 3)))]
print("B = 1 + x(1-x)B^2 + x^3 B^3 :", Bs == rhsB)
cubC = [a - b + c - d for a, b, c, d in zip(mul(xs, pw(Cs, 3)), mul([1, 1] + [0]*(N-1), pw(Cs, 2)), mul([1, 2] + [0]*(N-1), Cs), xs)]
print("xC^3-(x+1)C^2+(2x+1)C-x = 0 :", all(v == 0 for v in cubC))
# (5) symbolic elimination: resultant route for the B cubic
Bsym = sp.symbols('Bsym')
tB = 1 - x - 1/Bsym; sB = x**2*Bsym
print("e1 with s=x^2B, t=1-x-1/B:", sp.simplify(e1.subs({s: sB, t: tB})))
num = sp.together(sp.simplify(e2.subs({s: sB, t: tB})))
print("e2 numerator factor:", sp.factor(sp.numer(num)), " / ", sp.denom(num))
print("cubic for B minus that:", sp.expand(Bsym - (1 + x*(1-x)*Bsym**2 + x**3*Bsym**3)))
# C = 1/(1-xB): eliminate B to get the C cubic
Csym = sp.symbols('Csym')
Bc = (Csym - 1)/(x*Csym)
cub = sp.numer(sp.together(Bc - (1 + x*(1-x)*Bc**2 + x**3*Bc**3)))
print("C cubic from B cubic:", sp.factor(cub))
