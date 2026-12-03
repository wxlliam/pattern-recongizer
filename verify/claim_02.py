"""Claim 2: four determinants built from central Delannoy numbers have product formulas.
                                                   .venv/bin/python verify/claim_02.py [N]

D(k) = sum_j C(k,j) C(k+j,j) = 1, 3, 13, 63, 321, ...   For n x n matrices, indices 0..n-1:
  a: det[D(|i-j|) - D(i+j+1)]     b: det[D(|i-j|) + D(i+j)]
  c: det[D(|i-j|) + D(i+j+1)]     d: det[D(|i-j|) - D(i+j+2)]
Exact integer determinants (FLINT) for n = 1..N are compared with the closed forms, and
each determinant is factored by trial division to show that only small primes occur.
Writes evidence/claim_02.json.
"""
import json
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

from flint import fmpz_mat

M1, M2 = 1_000_000_007, 998_244_353
FACTOR_N = 24                      # factorisations are recorded for n <= FACTOR_N
PRIMES = [p for p in range(2, 400) if all(p % q for q in range(2, int(p ** 0.5) + 1))]


def delannoy(K: int) -> list[int]:
    return [sum(comb(k, j) * comb(k + j, j) for j in range(k + 1)) for k in range(K + 1)]


def dfact(m: int) -> int:           # double factorial, (-1)!! = 1
    r = 1
    while m > 1:
        r *= m
        m -= 2
    return r


def formulas(N: int) -> dict[str, list[int]]:
    a, b = [], []
    for n in range(1, N + 1):
        v = Fraction((-1) ** n * 2 ** (2 * n - 1))
        for k in range(1, n):
            v *= Fraction(comb(4 * k, 2 * k), comb(2 * k, k))
        a.append(v)
        w = Fraction((-1) ** (n // 2) * 2)
        for m in range(1, n):
            w *= Fraction(4 * dfact(4 * m - 3), dfact(2 * m - 3) * dfact(2 * m - 1))
        b.append(w)
    S = [Fraction(2), Fraction(40)]
    for m in range(N):
        S.append(S[m + 1] ** 2 / S[m] * Fraction((8 * m + 7) * (8 * m + 9) * (8 * m + 11) * (8 * m + 13),
                                                  (4 * m + 3) * (4 * m + 5) ** 2 * (4 * m + 7)))
    c = [Fraction(0) if n % 2 == 0 else (-1) ** (n // 2) * S[n // 2] ** 2 for n in range(1, N + 1)]
    X = [Fraction(-12), Fraction(240)]
    for n in range(1, N):
        e = 3 if n % 2 else 1
        X.append(X[n] ** 2 / X[n - 1] * Fraction((4 * n + e) * (4 * n + e + 4), (2 * n + 1) * (2 * n + 3)))
    out = {}
    for name, vals in (("a", a), ("b", b), ("c", c), ("d", X[:N])):
        assert all(v.denominator == 1 for v in vals), name
        out[name] = [int(v) for v in vals]
    return out


def factor(v: int):
    v = abs(v)
    if v == 0:
        return [], True
    f = []
    for p in PRIMES:
        e = 0
        while v % p == 0:
            v //= p
            e += 1
        if e:
            f.append([p, e])
    return f, v == 1


def main(N: int = 40) -> None:
    D = delannoy(2 * N + 2)
    entry = {"a": lambda i, j: D[abs(i - j)] - D[i + j + 1], "b": lambda i, j: D[abs(i - j)] + D[i + j],
             "c": lambda i, j: D[abs(i - j)] + D[i + j + 1], "d": lambda i, j: D[abs(i - j)] - D[i + j + 2]}
    F = formulas(N)
    fam, total_mism = {}, 0
    for name, e in entry.items():
        dets = [int(fmpz_mat(n, n, [e(i, j) for i in range(n) for j in range(n)]).det()) for n in range(1, N + 1)]
        mism = sum(1 for x, y in zip(dets, F[name]) if x != y)
        total_mism += mism
        facs = [factor(v) for v in dets[:FACTOR_N]]
        fam[name] = {"small": [str(v) for v in dets[:8]], "digits": [len(str(abs(v))) for v in dets],
                     "mod1": [v % M1 for v in dets], "mod2": [v % M2 for v in dets], "mismatches": mism,
                     "factors": [f for f, _ in facs], "smooth": all(ok for _, ok in facs)}
        print(f"claim 2{name}: n = 1..{N}: {mism} mismatches; first values {dets[:5]}; "
              f"largest prime factor at n = {FACTOR_N}: {facs[-1][0][-1][0] if facs[-1][0] else 0}; |det| has {fam[name]['digits'][-1]} digits at n = {N}")
    data = {"N": N, "factor_N": FACTOR_N, "families": fam}
    out = Path(__file__).resolve().parent.parent / "evidence" / "claim_02.json"
    out.write_text(json.dumps({"claim": 2, "data": data}, sort_keys=True) + "\n")
    if total_mism or not all(f["smooth"] for f in fam.values()):
        raise SystemExit("MISMATCH")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
