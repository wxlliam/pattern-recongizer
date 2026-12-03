"""Sequence pools for the wave-2 Toeplitz+-Hankel scans.  Every sequence is a list of Fractions/ints a(0..N-1)."""
from w2lib import *
from fractions import Fraction as F
from math import comb

def binomg(r, k):
    """generalised binomial C(r,k), r rational, k >= 0 integer."""
    r = F(r); out = F(1)
    for i in range(k): out = out * (r - i) / (i + 1)
    return out

def legtype(b, d, N):          # [z^k] (1 + b z + d z^2)^k
    return [sum(comb(k, 2 * j) * comb(2 * j, j) * b ** (k - 2 * j) * d ** j for j in range(k // 2 + 1)) for k in range(N)]

def narayana_poly(t, N):       # N_0 = 1, N_k(t) = sum_{j=1..k} (1/k) C(k,j) C(k,j-1) t^(j-1)   (t=1 Catalan, t=2 large Schroeder)
    return [1] + [sum(comb(k, j) * comb(k, j - 1) // k * t ** (j - 1) for j in range(1, k + 1)) for k in range(1, N)]

def schroeder_poly(t, N):      # sum_j C(k+j, 2j) Cat(j) t^j   (t=1 large Schroeder)
    return [sum(comb(k + j, 2 * j) * (comb(2 * j, j) // (j + 1)) * t ** j for j in range(k + 1)) for k in range(N)]

def delannoy_off(s, t, N):     # weighted Delannoy D_t(k, k+s) = sum_j C(k,j) C(k+s+j, j) ... = sum_j C(k,j) C(k+s,j) t^j (1)^(..)  [standard: sum_j C(k,j)C(k+s,j) 2^j at t=2]
    return [sum(comb(k, j) * comb(k + s, j) * t ** j for j in range(k + 1)) for k in range(N)]

def onesided(r, s, a, b, N):   # [z^k] (1 + a z)^r (1 - b z)^(-s)
    return [sum(binomg(r, j) * a ** j * binomg(-F(s), k - j) * (-b) ** (k - j) for j in range(k + 1)) for k in range(N)]

def qbin_m1(n, k):             # Gaussian binomial [n,k]_q at q = -1
    if k < 0 or k > n: return 0
    if n % 2 == 0 and k % 2 == 1: return 0
    return comb(n // 2, k // 2)

def qdel_m1(c, e, N):          # sum_j [k,j]_q [k+j,j]_q q^(c*C(j,2)+e*j) at q = -1
    return [sum(qbin_m1(k, j) * qbin_m1(k + j, j) * (-1) ** (c * (j * (j - 1) // 2) + e * j) for j in range(k + 1)) for k in range(N)]

def sym_pool(N):
    P = {}
    for al in ["1/2", "3/2", "5/2", "-1/2", "-3/2", "1/4", "3/4", "1/3", "2/3", "1", "2"]:
        for x in ["3", "2", "5", "7", "3/2", "5/3", "5/4", "17", "9", "4", "6", "0", "1", "17/15", "13/5"]:
            P[f"geg[{al}]({x})"] = gegenbauer(F(al), F(x), N)
    for a in range(4):
        for b in range(4):
            if a == b == 0: continue
            for x in ["3", "2", "5", "5/3", "7", "3/2"]:
                P[f"jac[{a},{b}]({x})"] = jacobi(a, b, F(x), N)
    for b in range(0, 7):
        for d in range(-3, 7):
            if d == 0: continue
            P[f"leg[{b},{d}]"] = legtype(b, d, N)
    for t in [1, 2, 3, 4, 5, 6, -1, -2]:
        P[f"nar({t})"] = narayana_poly(t, N)
    for t in [1, 2, 3, 4, -1]:
        P[f"schr({t})"] = schroeder_poly(t, N)
    for s in [1, 2, 3]:
        for t in [1, 2, 3, 4]:
            P[f"deloff[s={s},t={t}]"] = delannoy_off(s, t, N)
    for c in [0, 1, 2]:
        for e in [0, 1]:
            P[f"qdel-1[{c},{e}]"] = qdel_m1(c, e, N)
    P["qcb-1"] = [qbin_m1(2 * k, k) for k in range(N)]
    for r in ["0", "1", "2", "3", "1/2"]:
        for s in ["0", "1", "2", "3", "1/2", "3/2"]:
            if r == s == "0": continue
            for (a, b) in [(1, 1), (1, 2), (2, 1), (1, -1)]:
                P[f"os[{r},{s},{a},{b}]"] = onesided(F(r), F(s), a, b, N)
    return P

def twosided(r, s, a, b, N):
    """a(k), k = -(N-1)..N-1, coefficients of (1+a z)^r (1+b/z)^s with s a nonnegative integer (finite sum)."""
    return {k: sum(binomg(r, k + j) * F(a) ** (k + j) * comb(s, j) * F(b) ** j for j in range(max(0, -k), s + 1)) for k in range(-(N - 1), N)}
