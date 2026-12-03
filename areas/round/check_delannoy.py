"""Standalone check: Toeplitz +- Hankel determinants of central Delannoy numbers are explicit products.

D(n) = sum_k C(n,k) C(n+k,k) = 1, 3, 13, 63, 321, ...   (OEIS A001850).  Matrices are n x n, indices 0..n-1.
  U_n = det[ D(|i-j|) - D(i+j+1) ]   claim (F1): U_n = (-1)^n 2^(2n-1) prod_{k=1}^{n-1} C(4k,2k)/C(2k,k)
  V_n = det[ D(|i-j|) + D(i+j)   ]   claim (F2): V_n = (-1)^floor(n/2) 2 prod_{m=1}^{n-1} r(m),  r(m) = 4 (4m-3)!!/((2m-3)!!(2m-1)!!)
  W_n = det[ D(|i-j|) + D(i+j+1) ]   claim (F3): W_n = 0 for even n;  W_{2m+1} = (-1)^m S_m^2, S_0=2, S_1=40,
                                       S_{m+2} S_m / S_{m+1}^2 = (8m+7)(8m+9)(8m+11)(8m+13)/((4m+3)(4m+5)^2(4m+7))  (m>=0)
  X_n = det[ D(|i-j|) - D(i+j+2) ]   claim (F4): X_1=-12, X_2=240, X_{n+2} X_n / X_{n+1}^2 = (4n+e)(4n+e+4)/((2n+1)(2n+3)), e=3 (n odd), e=1 (n even)
  T_n = det[ D(|i-j|) ]              (general lemma for symmetric Toeplitz) T_{2n} = U_n W_n,  T_{2n+1} = V_{n+1} X_n / 2;  hence T_n = 0 iff 4 | n.
Usage:  .venv/bin/python areas/round/check_delannoy.py [NMAX=40]
"""
import sys, time
from fractions import Fraction
from math import comb
import flint

def delannoy(N):
    a = [1, 3]
    for n in range(2, N): a.append((3 * (2 * n - 1) * a[n - 1] - (n - 1) * a[n - 2]) // n)
    return a

def dfact(m):           # double factorial of an odd number, (-1)!! = 1
    r = 1
    while m > 1: r *= m; m -= 2
    return r

def det(f, n):
    return int(flint.fmpz_mat(n, n, [f(i, j) for i in range(n) for j in range(n)]).det())

def main(NMAX=40):
    D = delannoy(2 * NMAX + 4)
    assert D[:6] == [1, 3, 13, 63, 321, 1683] and all(D[n] == sum(comb(n, k) * comb(n + k, k) for k in range(n + 1)) for n in range(30))
    t0 = time.time()
    U = {}; V = {}; W = {}; X = {}; T = {}
    for n in range(1, NMAX + 1):
        U[n] = det(lambda i, j: D[abs(i - j)] - D[i + j + 1], n)
        V[n] = det(lambda i, j: D[abs(i - j)] + D[i + j], n)
        W[n] = det(lambda i, j: D[abs(i - j)] + D[i + j + 1], n)
        X[n] = det(lambda i, j: D[abs(i - j)] - D[i + j + 2], n)
    # F1
    pred = Fraction(-2)
    for n in range(1, NMAX + 1):
        assert U[n] == pred, ("F1 fails", n)
        pred = -pred * 4 * Fraction(comb(4 * n, 2 * n), comb(2 * n, n))
    # F2
    pred = Fraction(2)
    for n in range(1, NMAX + 1):
        assert V[n] == pred * (-1) ** (n // 2), ("F2 fails", n)
        pred = pred * 4 * Fraction(dfact(4 * n - 3), dfact(2 * n - 3) * dfact(2 * n - 1))
    # F3
    S = [Fraction(2), Fraction(40)]
    M = (NMAX - 1) // 2
    for m in range(0, M):
        q = Fraction((8 * m + 7) * (8 * m + 9) * (8 * m + 11) * (8 * m + 13), (4 * m + 3) * (4 * m + 5) ** 2 * (4 * m + 7))
        S.append(q * S[m + 1] ** 2 / S[m])
    for n in range(1, NMAX + 1):
        if n % 2 == 0: assert W[n] == 0, ("F3 fails (even)", n)
        else:
            m = (n - 1) // 2
            assert W[n] == (-1) ** m * S[m] ** 2, ("F3 fails", n)
    # F4
    for n in range(1, NMAX - 1):
        e = 3 if n % 2 else 1
        assert Fraction(X[n + 2] * X[n], X[n + 1] ** 2) == Fraction((4 * n + e) * (4 * n + e + 4), (2 * n + 1) * (2 * n + 3)), ("F4 fails", n)
    assert X[1] == -12 and X[2] == 240
    # Toeplitz
    for n in range(1, NMAX + 1):
        T[n] = det(lambda i, j: D[abs(i - j)], n)
    for n in range(1, NMAX // 2 + 1):
        assert T[2 * n] == U[n] * W[n]
        if 2 * n + 1 <= NMAX: assert 2 * T[2 * n + 1] == V[n + 1] * X[n]
    print("U_n :", [U[n] for n in range(1, 9)])
    print("V_n :", [V[n] for n in range(1, 9)])
    print("W_n :", [W[n] for n in range(1, 9)])
    print("X_n :", [X[n] for n in range(1, 9)])
    print("T_n :", [T[n] for n in range(1, 13)])
    print("|U_n|/2^n     :", [abs(U[n]) // 2 ** n for n in range(1, 9)], " (= OEIS A059488, Kuperberg A_UU^(2)(4n;2,1,1), shifted)")
    print("|V_n|/2^(2n-1):", [abs(V[n]) // 2 ** (2 * n - 1) for n in range(1, 9)], " (= OEIS A059490, Kuperberg A_QT^(1)(4n;2), shifted)")
    print(f"all of F1-F4 and the Toeplitz factorisation verified for 1 <= n <= {NMAX}  ({time.time() - t0:.1f}s)")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
