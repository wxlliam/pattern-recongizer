"""Machine check of every step of debunk/delannoy/proof.md (exact arithmetic / symbolic)."""
from fractions import Fraction as Fr
from math import comb
import sympy as sp
from flint import fmpq_mat, fmpq, fmpz_mat

K = 140
D = [1, 3]
for n in range(2, K + 4): D.append((3 * (2 * n - 1) * D[n - 1] - (n - 1) * D[n - 2]) // n)

# --- Step 1: moments of L in xi = x-1 -------------------------------------------------
def Lx(k):  # L(x^k) from L(T_m) = D(m)
    s = Fr(0)
    for j in range(k // 2 + 1):
        m = k - 2 * j
        s += (Fr(comb(k, j), 2 ** (k - 1)) if m else Fr(comb(k, j), 2 ** k)) * D[m]
    return s
mx = [Lx(k) for k in range(K)]
m = [sum(comb(k, j) * (-1) ** (k - j) * mx[j] for j in range(k + 1)) for k in range(K)]
assert all(m[k] == (comb(k, k // 2) if k % 2 == 0 else Fr(2 * comb(2 * k, k), 2 ** k)) for k in range(K))
print('step 1 ok: moments of L in xi, k <', K)

def hank(mom, n):
    if n == 0: return Fr(1)
    M = fmpq_mat(n, n, [fmpq(mom[i + j].numerator, mom[i + j].denominator) for i in range(n) for j in range(n)])
    d = M.det(); return Fr(int(d.p), int(d.q))
def shift(mom, poly): return [sum(c * mom[k + i] for i, c in enumerate(poly)) for k in range(len(mom) - len(poly) + 1)]
kap = shift(m, [0, 1]); mu = shift(m, [2, 1]); nu = shift(m, [0, 2, 1])

# --- Step 0: Toeplitz+-Hankel = Hankel -------------------------------------------------
def tdet(kind, n):
    def e(i, j):
        a = D[abs(i - j)]
        return {'U': a - D[i+j+1], 'V': a + D[i+j], 'W': a + D[i+j+1], 'X': a - D[i+j+2]}[kind]
    return int(fmpz_mat(n, n, [e(i, j) for i in range(n) for j in range(n)]).det())
N0 = 40
for n in range(1, N0 + 1):
    assert tdet('V', n) == 2 ** (n + (n - 1) * (n - 2)) * hank(m, n)
    assert tdet('U', n) == (-1) ** n * 2 ** (n * (n - 1)) * hank(kap, n)
    assert tdet('W', n) == 2 ** (n * (n - 1)) * hank(mu, n)
    assert tdet('X', n) == (-1) ** n * 2 ** (n * n) * hank(nu, n)
print('step 0 ok: Chebyshev-Gram reductions, n <=', N0)

# --- Step 2: algebraic identity G_nu = 6T/(1-3T/2) on c^2+s^2=1 ------------------------
c, s = sp.symbols('c s')
sig = 1 / (s * c)
F = s * c * (1 + 2 * s) / (c ** 2 - s ** 2)
Gnu = sig * (sig + 2) * F - sig - 4
T = sp.Rational(2, 3) * s * (1 + 2 * c) / (1 + c)
diff = sp.together(Gnu - 6 * T / (1 - sp.Rational(3, 2) * T))
num = sp.expand(sp.numer(diff))
rem = sp.rem(num, s ** 2 + c ** 2 - 1, s)
assert sp.expand(rem) == 0
# sin(3p/4)/cos(p/4) = s(1+2c)/(1+c) with c = cos(p/2), s = sin(p/2)
p = sp.symbols('p')
assert sp.simplify(sp.expand_trig(sp.sin(3*p) / sp.cos(p) - sp.sin(2*p) * (1 + 2 * sp.cos(2*p)) / (1 + sp.cos(2*p)))) == 0
print('step 2 ok: G_nu = 6T/(1-3T/2) (polynomial identity mod c^2+s^2-1)')

# --- Step 2': the J-fraction of nu, checked independently on moments -------------------
def b(k): e = (-1) ** k; return Fr((4*k-2+e) * (4*k+2+e), (4*k-2) * (4*k+2))
def jfrac_moments(m0, a, bb, nmom):
    # moments of the functional with Jacobi coefficients a_k, b_k: m_j = m0 * (J^j)_{00}
    n = nmom // 2 + 2
    v = [Fr(0)] * n; v[0] = Fr(1); out = []
    for j in range(nmom):
        out.append(m0 * v[0])
        w = [Fr(0)] * n
        for i in range(n):
            if v[i] == 0: continue
            w[i] += a(i) * v[i]
            if i + 1 < n: w[i + 1] += v[i]          # monic recurrence: x p_i = p_{i+1} + a_i p_i + b_i p_{i-1}
            if i >= 1: w[i - 1] += bb(i) * v[i]
        v = w
    return out
NM = 120
assert jfrac_moments(Fr(6), lambda k: Fr(3, 2) if k == 0 else Fr(0), b, NM) == nu[:NM]
print('step 2\' ok: nu has a_0=3/2, a_k=0, b_k as stated, through moment', NM - 1)

# --- Step 3-5: the recursions ----------------------------------------------------------
k = sp.symbols('k', positive=True, integer=True)
for par in (0, 1):
    kk = 2 * k + par; e = (-1) ** par
    th = lambda j, ej: 1 - sp.Rational(ej) / (4 * j - 2)
    bk = (4*kk-2+e) * (4*kk+2+e) / ((4*kk-2) * (4*kk+2))
    assert sp.simplify(th(kk + 1, -e) * (2 - th(kk, e)) - bk) == 0                       # b_k = theta_{k+1}(2-theta_k)
    cp = lambda j, ej: ej * (4*j-1) / (4*j-2)
    ak = lambda j, ej: ej * 2 * j / (4 * j**2 - 1)
    bkap = (4*kk-3) * (4*kk-1) / (4*kk-2) ** 2
    assert sp.simplify(th(kk, e) * (2 - th(kk, e)) - bkap) == 0
    assert sp.simplify(th(kk + 1, -e) - th(kk, e) - ak(kk, e)) == 0
    assert sp.simplify(cp(kk, e) * (ak(kk - 1, -e) - cp(kk - 1, -e)) - bkap) == 0
print('steps 3-5 ok: rational-function identities for both parities')

# --- Final: assembled formulas vs direct determinants and vs the claim -----------------
N = 60
h = [Fr(6)]
for j in range(1, N + 2): h.append(h[-1] * b(j))
def dfact(q):
    r = 1
    while q > 1: r *= q; q -= 2
    return r
for n in range(1, N + 1):
    Xn = (-1) ** n * 2 ** (n * n)
    for j in range(n): Xn *= h[j]
    if n % 2 == 0: Wn = 0
    else:
        mm = (n - 1) // 2; S = Fr(2 ** (mm * (2 * mm + 1) + 1))
        for i in range(1, mm + 1): S *= h[2 * i - 1]
        Wn = (-1) ** mm * S * S
    Un = Fr((-1) ** n * 2 ** (2 * n - 1))
    for j in range(1, n): Un *= Fr(comb(4 * j, 2 * j), comb(2 * j, j))
    Vn = Fr((-1) ** (n // 2) * 2)
    for j in range(1, n): Vn *= Fr(4 * dfact(4 * j - 3), dfact(2 * j - 3) * dfact(2 * j - 1))
    assert (Un, Vn, Wn, Xn) == tuple(tdet(q, n) for q in 'UVWX'), n
print('final ok: assembled closed forms equal direct determinants, n <=', N)
