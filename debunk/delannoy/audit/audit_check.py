"""Independent referee checks for debunk/delannoy/proof.md.

Started by a previous auditor (written without reading verify_proof.py); finished by the second referee:
  - the symbolic-(a,b,c) series check of Gauss's continued fraction (the slow part, >3 min) was replaced by
    a gammasimp proof of the contiguous relation for general n plus exact S-fraction extraction at three
    rational parameter triples to order 30;
  - the Step-0 trig-quotient check failed only because sympy did not reduce odd powers of sin; it now
    reduces modulo S^2 + C^2 - 1;
  - ranges raised (direct determinants n <= 50) and a 50-digit numeric check of (2) added.
Exact arithmetic throughout (python ints, fractions, flint fmpz/fmpq, sympy); mpmath only for the one
numeric cross-check.  Runtime about 35 s.  Run from the repo root:
    .venv/bin/python debunk/delannoy/audit/audit_check.py
"""
import sys
from fractions import Fraction as Fr
from math import comb
import sympy as sp
from flint import fmpz_mat, fmpq_mat, fmpq

RES = []
def ok(name, cond, extra=""):
    RES.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + (("   " + str(extra)) if extra else ""))
    sys.stdout.flush()

NMAX = 50
def D(n):
    return sum(comb(n, k) * comb(n + k, k) for k in range(n + 1))
Dl = [D(n) for n in range(300)]
eps = lambda k: -1 if k % 2 else 1
def df(n):  # double factorial, (-1)!! = 1
    r = 1
    while n > 1:
        r *= n; n -= 2
    return r
def idet(M):
    return int(fmpz_mat(M).det())
def qdet(M):
    n = len(M)
    if n == 0:
        return Fr(1)
    d = fmpq_mat(n, n, [fmpq(x.numerator, x.denominator) for row in M for x in row]).det()
    return Fr(int(d.p), int(d.q))

# ---------------------------------------------------------------- 0. sanity on D
t = sp.symbols('t')
ser = sp.series((1 - 6*t + t**2)**sp.Rational(-1, 2), t, 0, 25).removeO()
ok("D(k) = [t^k](1-6t+t^2)^(-1/2), k<25", all(ser.coeff(t, k) == Dl[k] for k in range(25)))
ok("D(k) = P_k(3), k<25", all(sp.legendre(k, 3) == Dl[k] for k in range(25)))

# ---------------------------------------------------------------- A. direct determinants vs the four claims
def mat(kind, n):
    f = {'a': lambda i, j: Dl[abs(i-j)] - Dl[i+j+1], 'b': lambda i, j: Dl[abs(i-j)] + Dl[i+j],
         'c': lambda i, j: Dl[abs(i-j)] + Dl[i+j+1], 'd': lambda i, j: Dl[abs(i-j)] - Dl[i+j+2]}[kind]
    return [[f(i, j) for j in range(n)] for i in range(n)]
DET = {k: [None] + [idet(mat(k, n)) for n in range(1, NMAX + 1)] for k in 'abcd'}

def claim_a(n):
    p = Fr((-1)**n * 2**(2*n - 1))
    for k in range(1, n):
        p *= Fr(comb(4*k, 2*k), comb(2*k, k))
    return p
def claim_b(n):
    p = Fr((-1)**(n // 2) * 2)
    for m in range(1, n):
        p *= Fr(4 * df(4*m - 3), df(2*m - 3) * df(2*m - 1))
    return p
S = [Fr(2), Fr(40)]
for m in range(0, NMAX):
    S.append(S[m+1]**2 / S[m] * Fr((8*m+7)*(8*m+9)*(8*m+11)*(8*m+13), (4*m+3)*(4*m+5)**2*(4*m+7)))
def claim_c(n):
    return Fr(0) if n % 2 == 0 else (-1)**((n-1)//2) * S[(n-1)//2]**2
X = [None, Fr(-12), Fr(240)]
for n in range(1, NMAX):
    e = 3 if n % 2 else 1
    X.append(X[n+1]**2 / X[n] * Fr((4*n+e)*(4*n+e+4), (2*n+1)*(2*n+3)))
ok("claim (a) direct det, n=1..%d" % NMAX, all(DET['a'][n] == claim_a(n) for n in range(1, NMAX+1)))
ok("claim (b) direct det, n=1..%d" % NMAX, all(DET['b'][n] == claim_b(n) for n in range(1, NMAX+1)))
ok("claim (c) direct det, n=1..%d" % NMAX, all(DET['c'][n] == claim_c(n) for n in range(1, NMAX+1)))
ok("claim (d) direct det, n=1..%d" % NMAX, all(DET['d'][n] == X[n] for n in range(1, NMAX+1)))
print("   first values a:", DET['a'][1:5], " b:", DET['b'][1:5], " c:", DET['c'][1:6], " d:", DET['d'][1:5])

# ---------------------------------------------------------------- B. moments of L from L(T_k)=D(k) (my own route)
KM = 150
# x^k in the Chebyshev-T basis by x*T_0=T_1, x*T_j=(T_{j+1}+T_{j-1})/2
vec = [Fr(1)]
Lx = []
for k in range(KM + 1):
    Lx.append(sum(c * Dl[j] for j, c in enumerate(vec)))
    new = [Fr(0)] * (len(vec) + 1)
    for j, c in enumerate(vec):
        if c == 0: continue
        if j == 0:
            new[1] += c
        else:
            new[j+1] += c / 2; new[j-1] += c / 2
    vec = new
Lxi = [sum(comb(k, i) * (-1)**(k-i) * Lx[i] for i in range(k + 1)) for k in range(KM + 1)]
form = [Fr(comb(k, k//2)) if k % 2 == 0 else Fr(2 * comb(2*k, k), 2**k) for k in range(KM + 1)]
ok("Step1: L(xi^k) = C(k,k/2) (k even), 2C(2k,k)/2^k (k odd), k<=%d" % KM, Lxi == form, Lxi[:8])

mom = {'L': Lxi,
       'kappa': [Lxi[k+1] for k in range(KM)],
       'mu': [Lxi[k+1] + 2*Lxi[k] for k in range(KM)],
       'nu': [Lxi[k+2] + 2*Lxi[k+1] for k in range(KM - 1)]}
def H(m, n):
    return qdet([[m[i+j] for j in range(n)] for i in range(n)])
HK = {key: [H(mom[key], n) for n in range(NMAX + 1)] for key in mom}
ok("Step0: det(b) = 2^(n+(n-1)(n-2)) H_n(L), n<=%d" % NMAX,
   all(DET['b'][n] == 2**(n + (n-1)*(n-2)) * HK['L'][n] for n in range(1, NMAX+1)))
ok("Step0: det(a) = (-1)^n 2^(n(n-1)) H_n(kappa)",
   all(DET['a'][n] == (-1)**n * 2**(n*(n-1)) * HK['kappa'][n] for n in range(1, NMAX+1)))
ok("Step0: det(c) = 2^(n(n-1)) H_n(mu)",
   all(DET['c'][n] == 2**(n*(n-1)) * HK['mu'][n] for n in range(1, NMAX+1)))
ok("Step0: det(d) = (-1)^n 2^(n^2) H_n(nu)",
   all(DET['d'][n] == (-1)**n * 2**(n*n) * HK['nu'][n] for n in range(1, NMAX+1)))

# Step 0 trig product identities and leading coefficients
th = sp.symbols('theta')
x = sp.symbols('x')
def Vp(j): return sp.chebyshevu(j, x) - sp.chebyshevu(j-1, x) if j > 0 else sp.Integer(1)
def Wp(j): return sp.chebyshevu(j, x) + sp.chebyshevu(j-1, x) if j > 0 else sp.Integer(1)
good = True
uu = sp.symbols('u')   # theta = 2u
for j in range(7):
    v = sp.expand_trig(Vp(j).subs(x, sp.cos(2*uu)) * sp.cos(uu) - sp.cos((2*j + 1)*uu))
    w = sp.expand_trig(Wp(j).subs(x, sp.cos(2*uu)) * sp.sin(uu) - sp.sin((2*j + 1)*uu))
    S_, C_ = sp.symbols('S_ C_')   # reduce modulo S^2 + C^2 - 1 (odd powers of sin included)
    v = sp.rem(sp.expand(v).subs({sp.sin(uu): S_, sp.cos(uu): C_}), S_**2 + C_**2 - 1, S_)
    w = sp.rem(sp.expand(w).subs({sp.sin(uu): S_, sp.cos(uu): C_}), S_**2 + C_**2 - 1, S_)
    v, w = sp.expand(v), sp.expand(w)
    good &= (v == 0 and w == 0 and sp.Poly(Vp(j), x).LC() == 2**j and sp.Poly(Wp(j), x).LC() == 2**j
             and sp.Poly(sp.chebyshevu(j, x), x).LC() == 2**j
             and (j == 0 or sp.Poly(sp.chebyshevt(j, x), x).LC() == 2**(j-1)))
ok("Step0: V_j=U_j-U_{j-1}, W_j=U_j+U_{j-1} are the stated trig quotients; leading coeffs 2^j (T_j: 2^(j-1)), j<7", good)
# Gram identities as polynomial identities (in the T basis), checked by applying L exactly:
def Lpoly(p):
    p = sp.Poly(p, x)
    return sum(Fr(int(c.p), int(c.q)) * Lx[m[0]] for m, c in zip(p.monoms(), p.coeffs()))
good = True
for i in range(6):
    for j in range(6):
        good &= Lpoly(2*sp.chebyshevt(i, x)*sp.chebyshevt(j, x)) == Dl[abs(i-j)] + Dl[i+j]
        good &= Lpoly(2*(1-x**2)*sp.chebyshevu(i, x)*sp.chebyshevu(j, x)) == Dl[abs(i-j)] - Dl[i+j+2]
        good &= Lpoly((1+x)*Vp(i)*Vp(j)) == Dl[abs(i-j)] + Dl[i+j+1]
        good &= Lpoly((1-x)*Wp(i)*Wp(j)) == Dl[abs(i-j)] - Dl[i+j+1]
ok("Step0: the four matrices are the stated Gram matrices (entries i,j<6)", good)

# ---------------------------------------------------------------- C. Step 1 closed forms in c,s
c, s = sp.symbols('c s')
def red(e):
    """reduce a polynomial in c,s modulo s^2 = 1 - c^2"""
    e = sp.expand(e)
    return sp.expand(sp.rem(sp.Poly(e, s), sp.Poly(s**2 + c**2 - 1, s)).as_expr())
def iszero(e):
    num, den = sp.fraction(sp.together(e))
    return red(num) == 0
sig = 1/(s*c)
ok("Step1: sigma^2-4 = ((c^2-s^2)/(sc))^2", iszero(sig**2 - 4 - ((c**2-s**2)/(s*c))**2))
ok("Step1: sigma(sigma-2) = ((c-s)/(sc))^2", iszero(sig*(sig-2) - ((c-s)/(s*c))**2))
ok("Step1: sigma(sigma+2) = ((c+s)/(sc))^2", iszero(sig*(sig+2) - ((c+s)/(s*c))**2))
Fcs = s*c/(c**2-s**2) + s*c/(c-s) - s*c/(c+s)
ok("Step1: F = sc(1+2s)/(c^2-s^2)", iszero(Fcs - s*c*(1+2*s)/(c**2-s**2)))
Gcs = sig*(sig+2)*Fcs - (sig+4)
ok("Step1 (1): G_nu = 2(1+c+s-2c^2+2sc)/(c(c-s))", iszero(Gcs - 2*(1+c+s-2*c**2+2*s*c)/(c*(c-s))))
# series check of F against the moments
y = sp.symbols('y')  # y = 1/sigma
Fy = y/sp.sqrt(1-4*y**2) + y/sp.sqrt(1-2*y) - y/sp.sqrt(1+2*y)
serF = sp.series(Fy, y, 0, 42).removeO()
ok("Step1: F(sigma) expansion = sum L(xi^k) sigma^(-k-1), k<=40", all(serF.coeff(y, k+1) == sp.Rational(Lxi[k].numerator, Lxi[k].denominator) for k in range(41)))

# ---------------------------------------------------------------- D. Gauss continued fraction (formal), my own derivation
a, b, cc, z = sp.symbols('a b c_ z')
def g(k, a=a, b=b, c=cc):
    if k % 2:
        j = (k-1)//2
        return (a+j)*(c-b+j)/((c+2*j)*(c+2*j+1))
    j = k//2
    return (b+j)*(c-a+j)/((c+2*j-1)*(c+2*j))
# contiguous relation F(a,b;c) - F(a,b+1;c+1) = -g_1 z F(a+1,b+1;c+2), coefficientwise, symbolic n
n = sp.symbols('n', integer=True, positive=True)
lhs = sp.rf(a, n)/sp.factorial(n) * (sp.rf(b, n)/sp.rf(cc, n) - sp.rf(b+1, n)/sp.rf(cc+1, n))
rhs = -g(1) * sp.rf(a+1, n-1)*sp.rf(b+1, n-1)/(sp.rf(cc+2, n-1)*sp.factorial(n-1))
okk = all(sp.simplify((lhs - rhs).subs(n, m)) == 0 for m in range(1, 9))
ok("Gauss: contiguous relation f0 - f1 = -g1 z f2 (coeffs n=1..8, symbolic a,b,c)", okk)
ok("Gauss: g_2(a,b,c) = g_1(b+1,a,c+1) and g_{k+2}(a,b,c)=g_k(a+1,b+1,c+2), k<=6",
   sp.simplify(g(2) - g(1, b+1, a, cc+1)) == 0 and all(sp.simplify(g(k+2) - g(k, a+1, b+1, cc+2)) == 0 for k in range(1, 7)))
# contiguous relation for general n (closed-form ratio of Pochhammers, gammasimp)
okk = sp.simplify(sp.gammasimp((lhs/rhs).rewrite(sp.gamma))) == 1
ok("Gauss: contiguous relation coefficientwise for symbolic n (gammasimp)", okk)
# brute force moved below (needs sfrac): S-fraction of F(a,b+1;c+1)/F(a,b;c) for several rational (a,b,c)
# specific parameters: S-fraction coefficients of the ratio extracted from its power series (exact), k <= 60
def bk(k):
    return Fr((4*k-2+eps(k))*(4*k+2+eps(k)), (4*k-2)*(4*k+2))
def poch(q, m):
    r = Fr(1)
    for i in range(m): r *= q + i
    return r
def hyp_coeffs(A, B, C, N):
    return [poch(A, m)*poch(B, m)/(poch(C, m)*poch(Fr(1), m)) for m in range(N)]
def ser_div(p, q, N):
    r = []
    for m in range(N):
        v = p[m] - sum(r[i]*q[m-i] for i in range(m))
        r.append(v / q[0])
    return r
NG = 64
num = hyp_coeffs(Fr(1, 8), Fr(7, 8), Fr(3, 2), NG)
den = hyp_coeffs(Fr(1, 8), Fr(-1, 8), Fr(1, 2), NG)
R = ser_div(num, den, NG)       # R(z) = 1/(1 - g1 z/(1 - g2 z/...))
def sfrac(R, K):
    """extract g_1..g_K from R = 1/(1 - g1 z R1), R1 = 1/(1 - g2 z R2), ..."""
    out = []
    cur = R[:]
    for k in range(K):
        N = len(cur)
        inv = ser_div([Fr(1)] + [Fr(0)]*(N-1), cur, N)   # 1/cur = 1 - g z nxt
        gk = -inv[1]
        out.append(gk)
        if gk == 0: break
        cur = [-inv[m+1]/gk for m in range(N-1)]
    return out
def gF(k, A_, B_, C_):   # the proof's g_k with exact Fractions
    if k % 2:
        j = (k-1)//2; return (A_+j)*(C_-B_+j)/((C_+2*j)*(C_+2*j+1))
    j = k//2; return (B_+j)*(C_-A_+j)/((C_+2*j-1)*(C_+2*j))
for (A_, B_, C_) in [(Fr(1,3), Fr(2,7), Fr(5,4)), (Fr(-3,5), Fr(1,9), Fr(7,3)), (Fr(2), Fr(-1,4), Fr(1,6))]:
    Rt = ser_div(hyp_coeffs(A_, B_+1, C_+1, 32), hyp_coeffs(A_, B_, C_, 32), 32)
    gt = sfrac(Rt, 30)
    ok("Gauss: S-fraction of F(a,b+1;c+1)/F(a,b;c) = proof's g_k, k<=30, (a,b,c)=(%s,%s,%s)" % (A_, B_, C_),
       all(gt[k-1] == gF(k, A_, B_, C_) for k in range(1, 31)))
gs = sfrac(R, 60)
ok("Gauss, (a,b,c)=(1/8,-1/8,1/2): extracted S-fraction coeffs g_k = formula, k<=60",
   all(gs[k-1] == gF(k, Fr(1, 8), Fr(-1, 8), Fr(1, 2)) for k in range(1, 61)))
ok("Step2: 4 g_k = b_k = (4k-2+eps)(4k+2+eps)/((4k-2)(4k+2)), k<=60", all(4*gs[k-1] == bk(k) for k in range(1, 61)), [str(bk(k)) for k in range(1, 5)])
jj = sp.symbols('j', integer=True, nonnegative=True)
q8 = (sp.Rational(1, 8), sp.Rational(-1, 8), sp.Rational(1, 2))
godd = (q8[0]+jj)*(q8[2]-q8[1]+jj)/((q8[2]+2*jj)*(q8[2]+2*jj+1))
geven = (q8[1]+jj)*(q8[2]-q8[0]+jj)/((q8[2]+2*jj-1)*(q8[2]+2*jj))
kk = 2*jj+1
ok("Step2: 4 g_{2j+1} = b_{2j+1} symbolically", sp.simplify(4*godd - (4*kk-3)*(4*kk+1)/((4*kk-2)*(4*kk+2))) == 0)
kk = 2*jj
ok("Step2: 4 g_{2j} = b_{2j} symbolically", sp.simplify(4*geven - (4*kk-1)*(4*kk+3)/((4*kk-2)*(4*kk+2))) == 0)

# ---------------------------------------------------------------- E. the two 2F1 closed forms, derived via the ODE
zz, al = sp.symbols('zeta alpha')
def hyp_ode_in_angle(f, A, B, C):
    """w(1-w) f_ww + (C-(A+B+1)w) f_w - AB f with w = sin^2(zeta), f given as function of zeta"""
    w = sp.sin(zz)**2
    dw = sp.diff(w, zz)
    fw = sp.diff(f, zz)/dw
    fww = sp.diff(fw, zz)/dw
    return sp.simplify(w*(1-w)*fww + (C-(A+B+1)*w)*fw - A*B*f)
f1 = sp.cos(2*al*zz)
ok("15.4.12: cos(2 a z) satisfies the 2F1(-a,a;1/2;sin^2 z) ODE", hyp_ode_in_angle(f1, -al, al, sp.Rational(1, 2)) == 0)
f2 = sp.sin((2*al-1)*zz)/((2*al-1)*sp.sin(zz))
ok("15.4.16: sin((2a-1)z)/((2a-1) sin z) satisfies the 2F1(a,1-a;3/2;sin^2 z) ODE", hyp_ode_in_angle(f2, al, 1-al, sp.Rational(3, 2)) == 0)
# both are even in zeta and analytic at 0 hence power series in w=sin^2; value 1 at 0. Series confirmation:
w_ = sp.symbols('w')
NE = 9
def ser_in_w(f):
    # expand f(zeta) with zeta = asin(sqrt(w)) as a series in w (f even in zeta)
    u = sp.symbols('u')  # u = sqrt(w)
    e = sp.series(f.subs(zz, sp.asin(u)), u, 0, 2*NE).removeO()
    return [sp.simplify(e.coeff(u, 2*m)) for m in range(NE)]
c1 = ser_in_w(f1)
ok("15.4.12 series in w=sin^2 z to w^%d, symbolic a" % (NE-1),
   all(sp.simplify(c1[m] - sp.rf(-al, m)*sp.rf(al, m)/(sp.rf(sp.Rational(1, 2), m)*sp.factorial(m))) == 0 for m in range(NE)))
c2 = ser_in_w(f2)
ok("15.4.16 series in w=sin^2 z to w^%d, symbolic a" % (NE-1),
   all(sp.simplify(c2[m] - sp.rf(al, m)*sp.rf(1-al, m)/(sp.rf(sp.Rational(3, 2), m)*sp.factorial(m))) == 0 for m in range(NE)))

# ---------------------------------------------------------------- F. formula (2) and the key trig identity
u = sp.symbols('u')  # u = phi/4
ok("Step2 (2): sin(3u)/cos(u) = s(1+2c)/(1+c) with c=cos 2u, s=sin 2u",
   sp.simplify(sp.sin(3*u)/sp.cos(u) - sp.sin(2*u)*(1+2*sp.cos(2*u))/(1+sp.cos(2*u))) == 0)
Tcs = sp.Rational(2, 3)*s*(1+2*c)/(1+c)
ok("Step2: G_nu = 6T/(1-3T/2) as rational functions of (c,s) mod c^2+s^2=1", iszero(Gcs - 6*Tcs/(1 - sp.Rational(3, 2)*Tcs)))
lhs_ = red(2*s*c*(1+2*c)*(c-s)); rhs_ = red((1+c+s-2*c**2+2*s*c)*(1+c-s-2*s*c))
quoted = sp.expand(2*s*c**2 + 4*s*c**3 - 2*c - 4*c**2 + 2*c**3 + 4*c**4)
ok("Step2: both sides reduce to the quoted normal form", lhs_ == quoted and rhs_ == quoted, (lhs_, rhs_))
# T as a series in y=1/sigma: from the 2F1 ratio, vs the trig closed form expanded in y
NT = 40
Tser = [Fr(0)] * (NT + 2)
for m in range(NT // 2):
    Tser[2*m + 1] = R[m] * 4**m        # T = y * R(4 y^2)
phi = sp.asin(2*y)
Ttrig = sp.series(sp.Rational(2, 3)*sp.sin(3*phi/4)/sp.cos(phi/4), y, 0, 22).removeO()
ok("Step2 (2): (2/3) sin(3phi/4)/cos(phi/4), sin phi = 2/sigma, expands to the 2F1 ratio series, to sigma^-21",
   all(sp.nsimplify(Ttrig.coeff(y, m)) == sp.Rational(Tser[m].numerator, Tser[m].denominator) for m in range(22)))

# numeric (independent of the series route): CF evaluated by backward recursion vs closed form vs mpmath 2F1
import mpmath as mp
mp.mp.dps = 50
okn = True
for sg in (mp.mpf('2.5'), mp.mpf(3), mp.mpf(5), mp.mpf(11)):
    ph = mp.asin(2/sg)
    tail = mp.mpf(0)
    for k_ in range(4000, 0, -1):
        tail = mp.mpf(bk(k_).numerator)/bk(k_).denominator / (sg - tail)
    Tcf = 1/(sg - tail)   # tail = b1/(sigma - b2/(sigma - ...)), so this is T(sigma)
    Tcl = mp.mpf(2)/3*mp.sin(3*ph/4)/mp.cos(ph/4)
    Thyp = mp.hyp2f1(mp.mpf(1)/8, mp.mpf(7)/8, mp.mpf(3)/2, 4/sg**2)/mp.hyp2f1(mp.mpf(1)/8, -mp.mpf(1)/8, mp.mpf(1)/2, 4/sg**2)/sg
    okn &= abs(Tcf - Tcl) < mp.mpf(10)**-35 and abs(Thyp - Tcl) < mp.mpf(10)**-40
    print("   sigma=%s: |CF-closed| = %s, |2F1-closed| = %s" % (mp.nstr(sg, 3), mp.nstr(abs(Tcf - Tcl), 3), mp.nstr(abs(Thyp - Tcl), 3)))
ok("Step2 (2) numeric, 50 dps: CF (depth 4000) = closed form = mpmath 2F1 ratio at sigma = 2.5, 3, 5, 11", okn)

# ---------------------------------------------------------------- G. Jacobi coefficients of nu straight from the moments
def chebyshev_alg(m, n):
    """monic three-term recurrence coefficients a_0..a_{n-1}, b_1..b_{n-1}, norms h_0..h_{n-1} from 2n moments"""
    prev = [Fr(0)] * (2*n)
    cur = [Fr(x_) for x_ in m[:2*n]]
    a_ = [cur[1]/cur[0]]; h_ = [cur[0]]; b_ = [None]
    for k in range(1, n):
        nxt = [Fr(0)] * (2*n)
        for l in range(k, 2*n - k):
            nxt[l] = cur[l+1] - a_[k-1]*cur[l] - (b_[k-1]*prev[l] if k >= 2 else 0)
        if nxt[k] == 0:
            raise ZeroDivisionError("degenerate at %d" % k)
        b_.append(nxt[k]/cur[k-1])
        a_.append(nxt[k+1]/nxt[k] - cur[k]/cur[k-1])
        h_.append(nxt[k])
        prev, cur = cur, nxt
    return a_, b_, h_
NJ = 70
a_nu, b_nu, h_nu = chebyshev_alg(mom['nu'], NJ)
ok("Step2: nu: a_0 = 3/2, a_k = 0 (1<=k<%d) from %d exact moments" % (NJ, 2*NJ), a_nu[0] == Fr(3, 2) and all(v == 0 for v in a_nu[1:]))
ok("Step2: nu: b_k = formula (1<=k<%d), h_0 = 6" % NJ, h_nu[0] == 6 and all(b_nu[k] == bk(k) for k in range(1, NJ)))
hh = [Fr(6)]
for k in range(1, 200):
    hh.append(hh[-1]*bk(k))
ok("Step2: H_n(nu) = h_0...h_{n-1}, n<=%d (direct Hankel dets)" % NMAX,
   all(HK['nu'][n] == sp.prod(hh[:n]) for n in range(NMAX+1)))
ok("claim (d) ratio: 4 b_{n+1} = (4n+e)(4n+e+4)/((2n+1)(2n+3))",
   all(4*bk(n+1) == Fr((4*n+(3 if n % 2 else 1))*(4*n+(3 if n % 2 else 1)+4), (2*n+1)*(2*n+3)) for n in range(1, 200)))

# ---------------------------------------------------------------- H. Steps 3-5: Gram matrices in the stated bases
X_ = sp.symbols('xi')
def apply(m, p):
    p = sp.Poly(p, X_)
    return sum(Fr(int(co.p), int(co.q)) * m[mo[0]] for mo, co in zip(p.monoms(), p.coeffs()))
NB = 16
def rat(f): return sp.Rational(f.numerator, f.denominator)
q = [sp.Integer(1), X_ - sp.Rational(3, 2)]
for k in range(1, NB + 2):
    q.append(sp.expand(X_*q[k] - rat(bk(k))*q[k-1]))
ok("nu: q_k orthogonal with norms h_k (k<%d)" % NB,
   all(apply(mom['nu'], q[i]*q[j]) == (hh[i] if i == j else 0) for i in range(NB) for j in range(NB)))
def gram(m, basis):
    return [[apply(m, sp.expand(p1*p2)) for p2 in basis] for p1 in basis]
def tri(diag, off):
    n_ = len(diag)
    M = [[Fr(0)]*n_ for _ in range(n_)]
    for i in range(n_):
        M[i][i] = Fr(diag[i])
        if i + 1 < n_:
            M[i][i+1] = M[i+1][i] = Fr(off[i])
    return M
basis_mu = [sp.Integer(1)] + [sp.expand(X_*q[k]) for k in range(NB - 1)]
Gmu = gram(mom['mu'], basis_mu)
ok("Step3: Gram of mu in {1, xi q_k} is tridiagonal diag (4,9,0,0,..), off (6,h_1,h_2,..), size %d" % NB,
   Gmu == tri([4, 9] + [0]*(NB-2), [6] + hh[1:NB-1]))
basis_ka = [sp.Integer(1)] + [sp.expand((X_+2)*q[k]) for k in range(NB - 1)]
Gka = gram(mom['kappa'], basis_ka)
ok("Step4: Gram of kappa in {1, (xi+2) q_k} is tridiagonal diag (2,21,2h_1,2h_2,..), off (6,h_1,..), size %d" % NB,
   Gka == tri([2, 21] + [2*hh[k] for k in range(1, NB-1)], [6] + hh[1:NB-1]))

# Step 3 recursion solved
ok("Step3: H_n(mu) = 0 (n even), (-1)^m (2 h_1 h_3...h_{2m-1})^2 (n=2m+1), n<=%d" % NMAX,
   all(HK['mu'][n] == (0 if n % 2 == 0 else (-1)**((n-1)//2) * (2*sp.prod([hh[i] for i in range(1, n-1, 2)]))**2) for n in range(1, NMAX+1)))
Sm = lambda m: 2**(m*(2*m+1)+1) * sp.prod([hh[i] for i in range(1, 2*m, 2)])
ok("Step3: S_m = 2^(m(2m+1)+1) h_1 h_3..h_{2m-1} matches the claimed recurrence (m<=30), S_0=2, S_1=40",
   all(Sm(m) == S[m] for m in range(31)))

# Step 4: theta, rho
theta = lambda k: 1 - Fr(eps(k), 4*k-2)
ok("Step4: b_k = theta_{k+1}(2-theta_k), k<200", all(bk(k) == theta(k+1)*(2-theta(k)) for k in range(1, 200)))
Dk = [None, Fr(2), Fr(6)]            # Delta_1, Delta_2
for k in range(2, 120):
    Dk.append(2*hh[k-1]*Dk[k] - hh[k-1]**2*Dk[k-1])
ok("Step4: Delta_n = H_n(kappa), n<=%d" % NMAX, all(Dk[n] == HK['kappa'][n] for n in range(1, NMAX+1)))
rho = [None] + [Dk[k+1]/Dk[k] for k in range(1, 119)]
ok("Step4: rho_k = h_k/theta_{k+1}, k<119", all(rho[k] == hh[k]/theta(k+1) for k in range(1, 119)))
ok("Step4: rho_k = 4^(1-k) C(4k,2k)/C(2k,k), k<119", all(rho[k] == Fr(comb(4*k, 2*k), comb(2*k, k)*4**(k-1)) for k in range(1, 119)))

# Step 5: kappa's Jacobi coefficients from its moments
a_ka, b_ka, h_ka = chebyshev_alg(mom['kappa'], NJ)
ok("Step5: kappa norms h'_0 = 2, h'_k = rho_k (k<%d)" % NJ, h_ka[0] == 2 and all(h_ka[k] == rho[k] for k in range(1, NJ)))
ok("Step5: a'_0 = 1, a'_k = eps_k 2k/(4k^2-1) (k<%d)" % NJ, a_ka[0] == 1 and all(a_ka[k] == Fr(eps(k)*2*k, 4*k*k-1) for k in range(1, NJ)))
ok("Step5: b'_1 = 3/2, b'_k = (4k-3)(4k-1)/(4k-2)^2 (2<=k<%d)" % NJ, b_ka[1] == Fr(3, 2) and all(b_ka[k] == Fr((4*k-3)*(4*k-1), (4*k-2)**2) for k in range(2, NJ)))
p = [sp.Integer(1), X_ - 1]
for k in range(1, NB + 2):
    p.append(sp.expand((X_ - rat(a_ka[k]))*p[k] - rat(b_ka[k])*p[k-1]))
# Christoffel relations
cK = [hh[k]/h_ka[k] for k in range(NB)]
dK = [None] + [h_ka[k]/hh[k-1] for k in range(1, NB)]
ok("Step5: (xi+2) q_k = p_{k+1} + c_k p_k, c_k = h_k/h'_k; c_0 = 3, c_k = theta_{k+1}",
   all(sp.expand((X_+2)*q[k] - p[k+1] - rat(cK[k])*p[k]) == 0 for k in range(NB)) and cK[0] == 3 and all(cK[k] == theta(k+1) for k in range(1, NB)))
ok("Step5: p_k = q_k + d_k q_{k-1}, d_k = h'_k/h_{k-1}; d_1 = 1/2, d_k = 2 - theta_k",
   all(sp.expand(p[k] - q[k] - rat(dK[k])*q[k-1]) == 0 for k in range(1, NB)) and dK[1] == Fr(1, 2) and all(dK[k] == 2-theta(k) for k in range(1, NB)))
basis_L = [sp.Integer(1)] + [sp.expand(X_*p[k]) for k in range(NB - 1)]
GL = gram(mom['L'], basis_L)
ok("Step5: Gram of L in {1, xi p_k} is tridiagonal diag (1, a'_k h'_k), off (2, h'_1, ..), size %d" % NB,
   GL == tri([1] + [a_ka[k]*h_ka[k] for k in range(NB-1)], [2] + h_ka[1:NB-1]))
hp = [Fr(2)] + rho[1:]
ap = [Fr(1)] + [Fr(eps(k)*2*k, 4*k*k-1) for k in range(1, 119)]
Dp = [None, Fr(1), Fr(-2)]
for k in range(2, 110):
    Dp.append(ap[k-1]*hp[k-1]*Dp[k] - hp[k-1]**2*Dp[k-1])
ok("Step5: Delta'_n = H_n(L), n<=%d" % NMAX, all(Dp[n] == HK['L'][n] for n in range(1, NMAX+1)))
cp = lambda k: Fr(eps(k)*(4*k-1), 4*k-2)
rhop = [None] + [Dp[k+1]/Dp[k] for k in range(1, 109)]
ok("Step5: rho'_k = h'_k/c'_k, k<109", all(rhop[k] == hp[k]/cp(k) for k in range(1, 109)))
ok("Step5: rho'_n/rho'_{n-1} = -(4n-3)(4n-5)/((4n-2)(4n-6)), 2<=n<109",
   all(rhop[n_]/rhop[n_-1] == -Fr((4*n_-3)*(4*n_-5), (4*n_-2)*(4*n_-6)) for n_ in range(2, 109)))
ok("Step5: det(b)_{n+1}/det(b)_n = 2^(2n-1) rho'_n, n<%d" % NMAX, all(Fr(DET['b'][n_+1], DET['b'][n_]) == 2**(2*n_-1)*rhop[n_] for n_ in range(1, NMAX)))

# symbolic induction steps, both parities
k = sp.symbols('k', integer=True, positive=True)
good = True
for e_k in (1, -1):                       # e_k = eps_k, eps_{k+1} = -e_k, eps_{k-1} = -e_k
    th_k = 1 - sp.Rational(e_k)/(4*k-2); th_k1 = 1 + sp.Rational(e_k)/(4*k+2)
    b_k = (4*k-2+e_k)*(4*k+2+e_k)/((4*k-2)*(4*k+2))
    good &= sp.simplify(b_k - th_k1*(2-th_k)) == 0
    good &= sp.simplify(th_k*(2-th_k) - (4*k-3)*(4*k-1)/(4*k-2)**2) == 0
    good &= sp.simplify((th_k1 - th_k) - e_k*2*k/(4*k**2-1)) == 0
    # a'_{k-1} - c'_{k-1} = eps_k (4k-3)/(4k-2)   (k >= 2)
    a_km1 = -e_k*2*(k-1)/(4*(k-1)**2-1); c_km1 = -e_k*(4*k-5)/(4*k-6)
    good &= sp.simplify(a_km1 - c_km1 - e_k*(4*k-3)/(4*k-2)) == 0
    c_k = e_k*(4*k-1)/(4*k-2)
    good &= sp.simplify(c_k*e_k*(4*k-3)/(4*k-2) - (4*k-3)*(4*k-1)/(4*k-2)**2) == 0
ok("Steps4-5: all algebraic identities used in the inductions, symbolic k, both parities", good)
r = sp.binomial(4*k, 2*k)/sp.binomial(2*k, k)/4**(k-1)
ok("Step4: ratio of 4^(1-k)C(4k,2k)/C(2k,k) is (4k-3)(4k-1)/(4k-2)^2 (symbolic)",
   sp.simplify(sp.combsimp(r/r.subs(k, k-1)) - (4*k-3)*(4*k-1)/(4*k-2)**2) == 0)

# ---------------------------------------------------------------- I. remarks
gam = sfrac([Fr(v) for v in Lxi[:130]], 120)   # sum L(xi^k) y^k = 1/(1 - g1 y/(1 - g2 y/...))
def gam_formula(i):
    if i == 1: return Fr(2)
    if i == 2: return Fr(-1)
    kq = i // 2
    return Fr(eps(kq)*(4*kq-3), 4*kq-2) if i % 2 == 0 else Fr(eps(kq)*(4*kq-1), 4*kq-2)
ok("Remark: S-fraction coefficients gamma_i of L, i<=120", all(gam[i-1] == gam_formula(i) for i in range(1, 121)), gam[:6])
good = True
for N in range(1, 41):
    dT = idet([[Dl[abs(i-j)] for j in range(N)] for i in range(N)])
    if N % 2 == 0:
        n_ = N // 2
        pred = claim_a(n_)*claim_c(n_)
    else:
        n_ = (N-1)//2
        pred = claim_b(n_+1) * (X[n_] if n_ >= 1 else 1) / 2
    good &= (dT == pred) and ((dT == 0) == (N % 4 == 0))
ok("Remark: det[D(|i-j|)]_N = U_n W_n (N=2n), V_{n+1} X_n/2 (N=2n+1); zero iff 4|N; N<=40", good)

bad = [nm for nm, v in RES if not v]
print("\n%d checks, %d failed" % (len(RES), len(bad)))
for nm in bad: print("  FAILED:", nm)
sys.exit(1 if bad else 0)
