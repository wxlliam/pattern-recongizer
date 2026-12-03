"""Standalone check of the wave-2 Toeplitz+-Hankel cluster (S2-0035 .. S2-0038).  Exact arithmetic (python-flint fmpq).

Notation: for a sequence a(0), a(1), ... and a number a0,
    TH(a; a0; eps, c)_n = det[ a(|i-j|) + eps * a(i+j+c) ]_{0 <= i,j < n},   with a(0) replaced by a0 wherever index 0 occurs.
Sequences:  cb(k) = C(2k,k)/4^k;   D(k) = central Delannoy numbers 1,3,13,63,...;   R(k) = large Schroeder numbers 1,2,6,22,90,...;
            FH(k) = [z^k] sqrt((1+z)/(1-z)) = 1, 1, 1/2, 1/2, 3/8, 3/8, ...;   P0(k) = Legendre P_k(0).
Claims checked for 1 <= n <= NMAX (ratio formulas q(n) = v(n+2) v(n) / v(n+1)^2):
 [0035] atoms: TH(cb; a0; eps, c) for a0 in {1,3}, (eps,c) in {(+,0),(+,1),(-,1),(-,2)}
 [0036] TH(D; 3; ...), [0037] TH(R; 0; ...)
 [0038] identities: every TH(D;1|3;..) and TH(R;0;..) equals +-2^e(n) times a product of two atom determinants of sizes
        ceil(n/2), floor(n/2), or one TH(FH; 2; ..) determinant; closed forms for wave 1's S_m and X_n.
Usage: .venv/bin/python areas/round/wave2/check_cluster.py [NMAX=40]
"""
import sys, time
from fractions import Fraction as F
from math import comb
import flint
fq = flint.fmpq
def Q(v):
    v = F(v); return fq(v.numerator, v.denominator)
def toF(v): return F(int(v.p), int(v.q))
def th(a, a0, eps, c, n):
    if n == 0: return F(1)
    a = list(a); a[0] = Q(a0)
    return toF(flint.fmpq_mat(n, n, [a[abs(i - j)] + eps * a[i + j + c] for i in range(n) for j in range(n)]).det())
def delannoy(N):
    a = [1, 3]
    for n in range(2, N): a.append((3 * (2 * n - 1) * a[n - 1] - (n - 1) * a[n - 2]) // n)
    return a
def schroeder(N):
    return [sum(comb(k + j, 2 * j) * (comb(2 * j, j) // (j + 1)) for j in range(k + 1)) for k in range(N)]
def dfact(m):
    r = 1
    while m > 1: r *= m; m -= 2
    return r
def pow2(v):
    v = abs(v); n, d = v.numerator, v.denominator; e = 0
    while n % 2 == 0: n //= 2; e += 1
    while d % 2 == 0: d //= 2; e -= 1
    return e if n == d == 1 else None
def main(NMAX=40):
    t0 = time.time(); N = 2 * NMAX + 8
    cb = [Q(F(comb(2 * k, k), 4 ** k)) for k in range(N)]
    D = [Q(v) for v in delannoy(N)]; R = [Q(v) for v in schroeder(N)]
    assert delannoy(6) == [1, 3, 13, 63, 321, 1683] and schroeder(6) == [1, 2, 6, 22, 90, 394]
    FH = [Q(F(comb(2 * (k // 2), k // 2), 4 ** (k // 2))) for k in range(N)]         # [z^k] (1+z)(1-z^2)^(-1/2)
    P0 = [Q(F((-1) ** (k // 2) * comb(k, k // 2), 2 ** k)) if k % 2 == 0 else Q(0) for k in range(N)]
    T4 = {"+0": (1, 0), "+1": (1, 1), "-1": (-1, 1), "-2": (-1, 2)}
    V = {}
    for nm, a, a0s in [("cb", cb, (1, 3)), ("D", D, (1, 3)), ("R", R, (0,)), ("FH", FH, (2,)), ("P0", P0, (1, 3))]:
        for a0 in a0s:
            for t, (eps, c) in T4.items():
                V[f"{nm}{a0}{t}"] = [F(1)] + [th(a, a0, eps, c, n) for n in range(1, NMAX + 1)]
    quart = lambda p, q, r, s, u: (lambda n: F((8 * n + p) * (8 * n + q) * (8 * n + r) * (8 * n + s), 16 * (4 * n + u - 2) * (4 * n + u) ** 2 * (4 * n + u + 2)))
    QF = {  # ---- [0035] atoms
        "cb1+0": quart(-3, 1, 3, 7, 1), "cb1+1": quart(1, 5, 7, 11, 3), "cb1-1": quart(3, 5, 7, 9, 3), "cb1-2": quart(7, 9, 11, 13, 5),
        "cb3+0": quart(1, 5, 7, 11, 3), "cb3+1": quart(5, 9, 11, 15, 5), "cb3-1": quart(7, 9, 11, 13, 5), "cb3-2": quart(11, 13, 15, 17, 7),
        # ---- [0036] Delannoy with a(0) = 3
        "D3+0": lambda n: F((4 * n + 1) * (4 * n + 5), (2 * n + 1) * (2 * n + 3)) if n % 2 == 0 else F((4 * n + 3) * (4 * n + 7), (2 * n + 1) * (2 * n + 3)),
        "D3+1": lambda n: F((4 * n + 5) * (4 * n + 7), (2 * n + 3) ** 2),
        "D3-2": lambda n: -F((4 * n + 7) * (4 * n + 9), (2 * n + 3) * (2 * n + 5)),
        # ---- [0037] Schroeder with a(0) = 0
        "R0+1": lambda n: -F((4 * n + 3) * (4 * n + 5), (2 * n + 1) * (2 * n + 3)),
        "R0-1": lambda n: F((4 * n + 3) * (4 * n + 7), (2 * n + 1) * (2 * n + 3)) if n % 2 == 0 else F((4 * n + 1) * (4 * n + 5), (2 * n + 1) * (2 * n + 3)),
        "R0-2": lambda n: F((4 * n + 5) * (4 * n + 7), (2 * n + 3) ** 2),
        # ---- pure Fisher-Hartwig symbol (Known: Jacobi weights)
        "FH2+0": lambda n: F((4 * n + 1) * (4 * n + 3), 4 * (2 * n + 1) ** 2), "FH2+1": lambda n: F((4 * n + 1) * (4 * n + 7), 4 * (2 * n + 1) * (2 * n + 3)),
        "FH2-1": lambda n: F((4 * n + 3) * (4 * n + 5), 4 * (2 * n + 1) * (2 * n + 3)), "FH2-2": lambda n: F((4 * n + 5) * (4 * n + 7), 4 * (2 * n + 3) ** 2)}
    for k, f in QF.items():
        v = V[k]
        for n in range(1, NMAX - 1):
            assert v[n + 1] != 0 and v[n + 2] * v[n] / v[n + 1] ** 2 == f(n), ("ratio formula fails", k, n)
        print(f"{k:6s} v(1..4) = {[str(x) for x in v[1:5]]}   ratio formula holds for n = 1..{NMAX - 2}")
    assert all(V["D3-1"][n] == 0 for n in range(1, NMAX + 1, 2)) and all(V["R0+0"][n] == 0 for n in range(1, NMAX + 1, 2)) and all(V["D1+1"][n] == 0 for n in range(2, NMAX + 1, 2))
    print("zeros: TH(D;3;-,1)_n = 0 and TH(R;0;+,0)_n = 0 for odd n, TH(D;1;+,1)_n = 0 for even n   (n <=", NMAX, ")")
    # ---- [0038] identities
    up = lambda n: (n + 1) // 2; dn = lambda n: n // 2; same = lambda n: n; zero = lambda n: 0; m1 = lambda n: n - 1
    ID = {"D1+0": ("FH2-1", m1, "cb1+0", zero), "D1-1": ("FH2+0", same, "cb1+0", zero), "D1-2": ("cb1+1", up, "cb1-2", dn), "D1+1": ("cb1-2", dn, "cb1-2", dn),
          "D3+0": ("cb1+1", up, "cb1-2", dn), "D3+1": ("FH2-2", same, "cb1+0", zero), "D3-1": ("cb1-2", dn, "cb1-2", dn), "D3-2": ("cb1-2", up, "cb3-2", dn),
          "R0+0": ("cb1-1", dn, "cb1-1", dn), "R0+1": ("cb1-1", up, "cb1-2", dn), "R0-1": ("cb1-1", up, "cb3+1", dn), "R0-2": ("FH2-2", same, "cb1+0", zero),
          "P01+0": ("cb1+0", up, "cb1-1", dn), "P01-2": ("cb1+1", up, "cb1-2", dn), "P03+0": ("cb3+0", up, "cb3-1", dn), "P03-2": ("cb3+1", up, "cb3-2", dn)}   # P0 rows: parity-block lemma, e(n) = 0
    for k, (A, sa, B, sbb) in ID.items():
        es = {}
        for n in range(1, NMAX + 1):
            if V[k][n] == 0:
                assert k in ("D1+1", "D3-1", "R0+0"); continue
            e = pow2(V[k][n] / (V[A][sa(n)] * V[B][sbb(n)]))
            assert e is not None, ("identity fails", k, n)
            es[n] = e
        for par in (0, 1):   # exponent is a quadratic polynomial in n on each parity class
            xs = [n for n in es if n % 2 == par]
            if len(xs) >= 4:
                d2 = {es[xs[i + 2]] - 2 * es[xs[i + 1]] + es[xs[i]] for i in range(len(xs) - 2) if xs[i + 2] - xs[i + 1] == xs[i + 1] - xs[i]}
                assert len(d2) <= 1, ("exponent not quadratic", k)
        sz = lambda f: {same: "n", up: "ceil(n/2)", dn: "floor(n/2)", zero: "0", m1: "n-1"}[f]
        rhs = f"TH[{A}]_{sz(sa)}" + ("" if sbb is zero else f" * TH[{B}]_{sz(sbb)}")
        print(f"|TH[{k}]_n| = 2^e(n) * {rhs:44s} e(n) for the first nonzero n: {[es[n] for n in sorted(es)[:7]]}   (n <= {NMAX})")
    # ---- closed forms for wave 1's S_m and X_n
    s = [F(1)]; J1 = [None, F(3)]
    for k in range(NMAX): s.append(s[-1] * F(dfact(8 * k + 5), dfact(4 * k + 1) * dfact(4 * k + 3)))
    for k in range(NMAX): J1.append(J1[-1] * F(dfact(8 * k + 11), (8 * k + 9) * dfact(4 * k + 5) * dfact(4 * k + 3)))
    for m in range(0, (NMAX - 1) // 2 + 1):
        assert abs(V["D1+1"][2 * m + 1]) == (2 ** (2 * m + 1) * s[m]) ** 2, ("S_m closed form", m)
        assert V["cb1-2"][m] * 2 ** (m * (2 * m + 1)) == s[m]
    for n in range(1, NMAX + 1):
        assert abs(V["D1-2"][n]) == 4 ** n * s[n // 2] * J1[(n + 1) // 2], ("X_n closed form", n)
    print("S_m = sqrt|W_(2m+1)| = 2^(2m+1) s_m,  s_m = prod_{k<m} (8k+5)!!/((4k+1)!!(4k+3)!!) = 2^(m(2m+1)) TH(cb;1;-,2)_m :", [int(x) for x in s[:5]])
    print("|X_n| = 4^n s_floor(n/2) J_ceil(n/2),  J_m = 3 prod_{k<m-1} (8k+11)!!/((8k+9)(4k+5)!!(4k+3)!!) :", [int(x) for x in J1[1:5]])
    print("A059490-type: |TH(D;1;+,0)_n| / 2^(2n-1) =", [int(abs(V['D1+0'][n]) / 2 ** (2 * n - 1)) for n in range(1, 7)], "; TH(D;3;+,1)_n =", [int(V['D3+1'][n]) for n in range(1, 6)], "(= A059488)")
    dig = len(str(V["cb1+0"][NMAX].numerator)) + len(str(V["cb1+0"][NMAX].denominator))
    print(f"all checks passed for n <= {NMAX}; TH(cb;1;+,0)_{NMAX} has {dig} digits (numerator + denominator)   ({time.time() - t0:.1f}s)")
if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
