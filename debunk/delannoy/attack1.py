"""Attack 1: independent check of the four Delannoy Toeplitz+-Hankel determinant claims.
Written from the formal statement only. Exact (FLINT fmpz_mat.det) + modular (nmod) further out."""
import sys, time
from fractions import Fraction
from math import comb
from flint import fmpz_mat, nmod_mat

N_EXACT = int(sys.argv[1]) if len(sys.argv) > 1 else 150
N_MOD = int(sys.argv[2]) if len(sys.argv) > 2 else 320

M = 2 * max(N_EXACT, N_MOD) + 5
# D via three-term recurrence, cross-checked against the defining binomial sum
D = [1, 3]
for n in range(2, M):
    q, r = divmod(3 * (2 * n - 1) * D[n - 1] - (n - 1) * D[n - 2], n)
    assert r == 0
    D.append(q)
for n in range(0, 80):
    assert D[n] == sum(comb(n, k) * comb(n + k, k) for k in range(n + 1))

def entry(kind, i, j):
    a = D[abs(i - j)]
    if kind == 'U': return a - D[i + j + 1]
    if kind == 'V': return a + D[i + j]
    if kind == 'W': return a + D[i + j + 1]
    if kind == 'X': return a - D[i + j + 2]

def dfact(k):  # double factorial, (-1)!! = 1
    r = 1
    while k > 1:
        r *= k; k -= 2
    return r

def formulas(N):
    U = [None]; V = [None]; W = [None]; X = [None]
    # (a)
    for n in range(1, N + 1):
        p = Fraction((-1) ** n * 2 ** (2 * n - 1))
        for k in range(1, n):
            p *= Fraction(comb(4 * k, 2 * k), comb(2 * k, k))
        U.append(p)
    # (b)
    for n in range(1, N + 1):
        p = Fraction((-1) ** (n // 2) * 2)
        for m in range(1, n):
            p *= Fraction(4 * dfact(4 * m - 3), dfact(2 * m - 3) * dfact(2 * m - 1))
        V.append(p)
    # (c)
    S = [Fraction(2), Fraction(40)]
    for m in range(0, N):
        r = Fraction((8*m+7)*(8*m+9)*(8*m+11)*(8*m+13), (4*m+3)*(4*m+5)**2*(4*m+7))
        S.append(r * S[m + 1] ** 2 / S[m])
    for n in range(1, N + 1):
        if n % 2 == 0: W.append(Fraction(0))
        else:
            m = (n - 1) // 2
            W.append((-1) ** m * S[m] ** 2)
    # (d)
    X = [None, Fraction(-12), Fraction(240)]
    for n in range(1, N - 1):
        e = 3 if n % 2 == 1 else 1
        r = Fraction((4*n+e)*(4*n+e+4), (2*n+1)*(2*n+3))
        X.append(r * X[n + 1] ** 2 / X[n])
    return {'U': U, 'V': V, 'W': W, 'X': X}

F = formulas(max(N_EXACT, N_MOD))
t0 = time.time()
bad = []
for n in range(1, N_EXACT + 1):
    for kind in 'UVWX':
        d = int(fmpz_mat(n, n, [entry(kind, i, j) for i in range(n) for j in range(n)]).det())
        f = F[kind][n]
        if f.denominator != 1 or f.numerator != d:
            bad.append((kind, n)); print('MISMATCH', kind, n, d, f)
    if n % 20 == 0: print('exact through', n, 'mismatches', bad, flush=True)
    if n <= 5: print(n, [int(fmpz_mat(n, n, [entry(k, i, j) for i in range(n) for j in range(n)]).det()) for k in 'UVWX'])
print('exact n<=%d done, mismatches: %s, %.1fs' % (N_EXACT, bad, time.time() - t0))
# modular, three primes
primes = [(1 << 61) - 1, 4611686018427387847, 1000000007]
t0 = time.time()
for n in range(N_EXACT + 1, N_MOD + 1):
    for kind in 'UVWX':
        f = F[kind][n]
        for p in primes:
            d = int(nmod_mat(n, n, [entry(kind, i, j) % p for i in range(n) for j in range(n)], p).det())
            assert f.denominator % p != 0
            fv = f.numerator % p * pow(f.denominator, -1, p) % p
            if d != fv:
                bad.append((kind, n, p)); print('MISMATCH mod', kind, n, p)
    if n % 20 == 0: print('modular through', n, 'mismatches', bad, flush=True)
print('modular %d<n<=%d done, mismatches: %s, %.1fs' % (N_EXACT, N_MOD, bad, time.time() - t0))
