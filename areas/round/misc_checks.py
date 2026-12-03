"""Holdout / kill runs for the smaller candidates.  Usage: .venv/bin/python areas/round/misc_checks.py"""
import sys, math
from fractions import Fraction as F
from math import comb, factorial
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).parent))
import flint
from zoo import ZOO
from detscan import detseq, DERIVED, MATS, NEED, lpf
from toeplitz_hankel import legendre_type, th_det, fac
from tilings import matchings, aztec

def det(f, n): return int(flint.fmpz_mat(n, n, [f(i, j) for i in range(n) for j in range(n)]).det())
def first_unround(d, slope=4, const=12):
    for n, x in enumerate(d, 1):
        if x == 0: continue
        l = lpf(x, 10 ** 4)
        if l is None or l > slope * n + const: return n, (fac(x) if abs(x) < 10 ** 60 else "cofactor has a prime > 10^4 or > %d" % (slope * n + const))
    return None

print("a. P_n(5) (cdel3) T-H1:")
a = legendre_type(5, 1, 80)
d = [th_det(a, "T-H1", n) for n in range(1, 9)]
for n, x in enumerate(d, 1): print("   ", n, fac(x))
print("b. borderline round hits pushed to N=40")
for s in ["ctrinom/(n+1)a/H0", "danimals/n*a/H1", "riordan/(n+1)a/H0", "tern/n*a/T2", "quat/n*a/T2", "catalan/psum/T2", "ctrinom/id/H3", "cbinom/psum/H2", "midbinom/(n+1)a/H3", "catalan/(n+1)a/T2", "zigzag/a+a++/H1", "bell/a+-a/H0", "narayana3/id/Hij"]:
    seq, der, mat = s.split("/")
    N = 40
    dd = detseq(DERIVED[der](ZOO[seq](2 * NEED(N) + 8)), mat, N)
    print("   ", s, "first non-round n:", first_unround(dd), "| maxlp:", max((lpf(x, 10**4) or 10**9) for x in dd if x))
print("g. involutions: det[I(2i+j)] = prod_{k<n} 2^k k!")
I = ZOO["invol"](130)
p = 1
for n in range(1, 41):
    p *= 2 ** (n - 1) * factorial(n - 1)
    assert det(lambda i, j: I[2 * i + j], n) == p
print("    verified n <= 40")
print("f. Krattenthaler: det[C(a_i+j)] = prod_{i<j}(a_j-a_i) prod_i (i+n)!(2a_i)!/((2i)! a_i! (a_i+n)!), a_i = 2i and a_i = 3i+1")
C = ZOO["catalan"](200)
for al in (lambda i: 2 * i, lambda i: 3 * i + 1, lambda i: i * i):
    for n in range(1, 13):
        v = F(1)
        for i in range(n):
            for j in range(i + 1, n): v *= al(j) - al(i)
            v *= F(factorial(i + n) * factorial(2 * al(i)), factorial(2 * i) * factorial(al(i)) * factorial(al(i) + n))
        assert det(lambda i, j: C[al(i) + j], n) == v
print("    verified n <= 12 for three choices of a_i")
print("e. Fubini: det[Fub(2i+j+1)], ratio-of-ratios = 12 (n+1)^2 (2n+3)")
Fb = ZOO["fubini"](100)
d = [det(lambda i, j: Fb[2 * i + j + 1], n) for n in range(1, 31)]
assert all(F(d[n + 1] * d[n - 1], d[n] ** 2) == 12 * (n + 1) ** 2 * (2 * n + 3) for n in range(1, 29)); print("    verified n <= 28; d =", d[:4])
print("l. secant: det[(2i+2j+1) E_{2i+2j}] = 4^(n(n-1)) prod_{k<n} k!^4")
S = ZOO["secant"](70)
for n in range(1, 31):
    assert det(lambda i, j: (2 * i + 2 * j + 1) * S[i + j], n) == 4 ** (n * (n - 1)) * math.prod(factorial(k) ** 4 for k in range(n))
print("    verified n <= 30")
print("h. interleaved catalan x binom(3k,k): a(n) = Cat(floor((n+1)/2)) * C(3 floor(n/2), floor(n/2)), det[a(2i+j)]")
b3 = ZOO["binom3"](80)
aa = [C[(n + 1) // 2] * b3[n // 2] for n in range(130)]
dd = [det(lambda i, j: aa[2 * i + j], n) for n in range(1, 36)]
print("    first non-round n (bound 4n+12):", first_unround(dd), " d =", dd[:5])
print("i. zigzag b(n)=E(n)+E(n+2): det[b(i+j+1)] ratio-of-ratios = (n+1)(n+4)/2")
E = ZOO["zigzag"](120); b = [E[n] + E[n + 2] for n in range(110)]
d = [det(lambda i, j: b[i + j + 1], n) for n in range(1, 41)]
assert all(F(d[n + 1] * d[n - 1], d[n] ** 2) == F((n + 1) * (n + 4), 2) for n in range(1, 39)); print("    verified n <= 38; d =", d[:5])
print("j. Delannoy+1: Toeplitz det[D(|i-j|)+1] and det[D(|i-j|)+D(i+j+1)+2]")
D = legendre_type(3, 1, 140)
t = [det(lambda i, j: D[abs(i - j)] + 1, n) for n in range(1, 41)]
w2 = [det(lambda i, j: D[abs(i - j)] + D[i + j + 1] + 2, n) for n in range(1, 41)]
print("    Toeplitz(D+1) first non-round:", first_unround(t), t[:8]); print("    T+H1+2J first non-round:", first_unround(w2), w2[:6])
print("k. Hankel det[D(i+j)+1] / 2^(n(n+1)/2-1):", [F(det(lambda i, j: D[i + j] + 1, n), 2 ** (n * (n + 1) // 2 - 1)) for n in range(1, 25)])
print("c. core region with (n+1) 2^(n(n+1)/2) tilings (grammar: L=[-1^n,0,-1^(n-1)], R=[+1^(n-1),0,-1^(n-1),0], w0=2)")
from domino_scan import region
lw = ((-1, 'n'), (0, '1'), (-1, 'n-1')); rw = ((1, 'n-1'), (0, '1'), (-1, 'n-1'), (0, '1'))
for n in range(2, 15):
    assert matchings(region(lw, rw, '2', n)) == (n + 1) * 2 ** (n * (n + 1) // 2), n
print("    verified n <= 14")
print("d. centre domino of AD(n): P = M(AD(n) - {(-1,-1),(0,-1)}) / 2^(n(n+1)/2)")
for n in range(3, 31):
    P = F(matchings(aztec(n) - {(-1, -1), (0, -1)}), 2 ** (n * (n + 1) // 2))
    k = n // 4
    e = F(comb(2 * k, k), 2 ** (2 * k + 1)) ** 2
    want = F(1, 4) if n % 4 in (2, 3) else (F(1, 4) - e if n % 4 == 0 else F(1, 4) + e)
    assert P == want, (n, P, want)
    if n <= 28:
        Q = F(matchings(aztec(n) - {(-1, -1), (0, -1), (-1, 0), (0, 0)}), 2 ** (n * (n + 1) // 2))
        assert Q == 2 * P * P
print("    placement formula verified n <= 30; holey identity M(AD)M(AD-2x2) = 2 M(AD-domino)^2 verified n <= 28")
