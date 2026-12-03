"""Referee checks for Theorem A (written without reading the author's scripts).

(1) exact, in Z[u,v]: Step 1 identity, Step 2 congruence, Step 3 identity, and the theorem itself,
    coefficient by coefficient, for odd p <= PMAX_EXACT;
(2) exhaustive over all (u,v) in (Z/p^2)^2 for p = 3,5,7,11 (direct definition of T_n);
(3) random (u,v) mod p^2 for larger p (three-term recurrence for T_n, itself checked against the definition);
(4) the multinomial coefficients of (t+b+c/t)^p: valuations, and the congruence that replaces them.
"""
import sys, random
from math import comb, factorial
from flint import fmpz_mpoly_ctx, Ordering, fmpz
from sympy import primerange

ctx = fmpz_mpoly_ctx.get(('u', 'v'), Ordering.lex)
u, v = ctx.gens()
ONE = ctx.from_dict({(0, 0): 1})
ZERO = ctx.from_dict({})


def Tn_poly(n, b, c):
    # definition: [t^n](t^2+bt+c)^n = sum_k n!/(k! k! (n-2k)!) b^(n-2k) c^k
    s = ZERO
    for k in range(n // 2 + 1):
        s += (factorial(n) // (factorial(k) ** 2 * factorial(n - 2 * k))) * b ** (n - 2 * k) * c ** k
    return s


def lucas_poly(n, A, B):
    x0, x1 = ZERO, ONE
    for _ in range(n):
        x0, x1 = x1, A * x1 - B * x0
    return x0


def all_div(poly, m):
    return all(int(cf) % m == 0 for cf in poly.coeffs())


def exact_checks(pmax):
    b, c = u + v, u * v
    for p in primerange(3, pmax + 1):
        S = ZERO
        for n in range(p):
            S += Tn_poly(n, b, c)
        # Step 1: S_p = sum_{n=1}^p g_n [t^n] L^p, g_n = U_n(1-b,c), [t^n]L^p = [t^(p+n)](t+u)^p (t+v)^p
        coefL = {}
        for n in range(1, p + 1):
            s = ZERO
            for i in range(p + 1):
                j = p + n - i
                if 0 <= j <= p:
                    s += comb(p, i) * comb(p, j) * u ** (p - i) * v ** (p - j)
            coefL[n] = s
        # independent computation of [t^n] L^p via the trinomial (multinomial) expansion in b, c
        for n in range(1, p + 1):
            s = ZERO
            for k in range((p - n) // 2 + 1):
                m = factorial(p) // (factorial(n + k) * factorial(k) * factorial(p - n - 2 * k))
                s += m * b ** (p - n - 2 * k) * c ** k
            assert s == coefL[n], ("coef L^p mismatch", p, n)
        g = [lucas_poly(n, ONE - b, c) for n in range(p + 1)]
        step1 = ZERO
        for n in range(1, p + 1):
            step1 += g[n] * coefL[n]
        ok1 = (step1 == S)
        # Step 2
        ok2a = (coefL[p] == ONE)
        ok2b = all(all_div(coefL[n] - comb(p, n) * (u ** (p - n) + v ** (p - n)), p * p) for n in range(1, p))
        Ub = [lucas_poly(n, b - ONE, c) for n in range(p + 1)]
        assert all(g[n] == (-1) ** (n - 1) * Ub[n] for n in range(1, p + 1))
        mid = ZERO
        for n in range(1, p):
            mid += (-1) ** (n - 1) * comb(p, n) * Ub[n] * (u ** (p - n) + v ** (p - n))
        ok2c = all_div(S - Ub[p] - mid, p * p)
        # Step 3 (exact)
        U1 = lucas_poly(p, v - u - ONE, u)
        U2 = lucas_poly(p, u - v - ONE, v)
        ok3 = (mid == U1 + U2 - 2 * Ub[p])
        # Theorem A
        diff = S - (U1 + U2 - Ub[p])
        okA = all_div(diff, p * p)
        # is p^2 sharp?  (is the difference nonzero / not divisible by p^3)
        sharp = not all_div(diff, p ** 3)
        print(f"p={p:3d} step1_exact={ok1} step2(n=p)={ok2a} step2(p^2|other terms)={ok2b} step2_formula={ok2c} "
              f"step3_exact={ok3} TheoremA_mod_p^2={okA} fails_mod_p^3={sharp}")
        assert ok1 and ok2a and ok2b and ok2c and ok3 and okA
    # p = 2 for information only (theorem is stated for odd p)
    S = Tn_poly(0, b, c) + Tn_poly(1, b, c)
    rhs = lucas_poly(2, v - u - ONE, u) + lucas_poly(2, u - v - ONE, v) - lucas_poly(2, b - ONE, c)
    print("p=2 (not claimed): S_2 - RHS =", S - rhs)


def T_direct_mod(n, b, c, M):
    s = 0
    for k in range(n // 2 + 1):
        s += (factorial(n) // (factorial(k) ** 2 * factorial(n - 2 * k))) * pow(b, n - 2 * k, M) * pow(c, k, M)
    return s % M


def lucas_mod(n, A, B, M):
    x0, x1 = 0, 1
    for _ in range(n):
        x0, x1 = x1, (A * x1 - B * x0) % M
    return x0


def rhs_mod(p, uu, vv, M):
    return (lucas_mod(p, vv - uu - 1, uu, M) + lucas_mod(p, uu - vv - 1, vv, M)
            - lucas_mod(p, uu + vv - 1, uu * vv, M)) % M


def exhaustive(p):
    M = p * p
    # coefficient table of T_n
    tab = [[(factorial(n) // (factorial(k) ** 2 * factorial(n - 2 * k))) % M for k in range(n // 2 + 1)] for n in range(p)]
    bad = 0
    for uu in range(M):
        for vv in range(M):
            b, c = (uu + vv) % M, uu * vv % M
            bp = [1] * p
            cp = [1] * p
            for i in range(1, p):
                bp[i] = bp[i - 1] * b % M
                cp[i] = cp[i - 1] * c % M
            S = 0
            for n in range(p):
                row = tab[n]
                for k in range(len(row)):
                    S += row[k] * bp[n - 2 * k] * cp[k]
            if S % M != rhs_mod(p, uu, vv, M):
                bad += 1
    print(f"exhaustive p={p}: {M*M} pairs (u,v) mod p^2, mismatches={bad}")
    assert bad == 0


def S_rec_mod(p, b, c, M):
    # (n+1) T_{n+1} = (2n+1) b T_n - n (b^2-4c) T_{n-1};  n+1 <= p-1 is invertible mod p^2
    t0, t1 = 1, b % M
    S = (t0 + t1) % M if p > 1 else 1
    d = (b * b - 4 * c) % M
    for n in range(1, p - 1):
        t0, t1 = t1, ((2 * n + 1) * b * t1 - n * d * t0) * pow(n + 1, -1, M) % M
        S += t1
    return S % M


def random_checks(seed=20261203):
    rng = random.Random(seed)
    # recurrence vs definition
    for p in primerange(3, 60):
        M = p * p
        for _ in range(20):
            b, c = rng.randrange(M), rng.randrange(M)
            assert S_rec_mod(p, b, c, M) == sum(T_direct_mod(n, b, c, M) for n in range(p)) % M
    print("recurrence for T_n agrees with the definition (p<60, 20 random (b,c) each)")
    ntest = 0
    for p in list(primerange(13, 400)) + [p for p in primerange(400, 6000) if rng.random() < 0.08]:
        M = p * p
        for _ in range(40 if p < 400 else 6):
            uu, vv = rng.randrange(M), rng.randrange(M)
            assert S_rec_mod(p, uu + vv, uu * vv, M) == rhs_mod(p, uu, vv, M), (p, uu, vv)
            ntest += 1
    print(f"random (u,v) mod p^2, primes 13..6000: {ntest} cases, mismatches=0")


def multinomial_report():
    # valuations of the trinomial coefficients p!/(i! j! k!) (i+j+k=p) occurring in L^p
    for p in [3, 5, 7, 11, 13]:
        vals = {}
        for i in range(p + 1):
            for j in range(p + 1 - i):
                k = p - i - j
                m = factorial(p) // (factorial(i) * factorial(j) * factorial(k))
                e = 0
                while m % p == 0:
                    m //= p
                    e += 1
                vals[e] = vals.get(e, 0) + 1
        print(f"p={p}: p-adic valuations of the trinomial coefficients of (t+b+c/t)^p: {vals}"
              "  (valuation 0 only for the three pure powers, 1 otherwise; never >= 2)")
    # congruence that takes the place of 'multinomial coefficient == 0 mod p^2':
    # p!/((n+k)! k! (p-n-2k)!) == (-1)^k C(p,n) (p-n)/(p-n-k) C(p-n-k,k)  (mod p^2), 1<=n<=p-1
    for p in primerange(3, 60):
        for n in range(1, p):
            for k in range((p - n) // 2 + 1):
                lhs = factorial(p) // (factorial(n + k) * factorial(k) * factorial(p - n - 2 * k))
                rhs = (-1) ** k * comb(p, n) * (p - n) * comb(p - n - k, k) // (p - n - k)
                assert (-1) ** k * comb(p, n) * (p - n) * comb(p - n - k, k) % (p - n - k) == 0
                assert (lhs - rhs) % (p * p) == 0
    print("trinomial coefficient == (-1)^k C(p,n) (p-n)/(p-n-k) C(p-n-k,k) mod p^2: verified for p<60")


if __name__ == "__main__":
    pmax = int(sys.argv[1]) if len(sys.argv) > 1 else 23
    multinomial_report()
    exact_checks(pmax)
    for p in (3, 5, 7, 11):
        exhaustive(p)
    random_checks()
    print("ALL THEOREM A CHECKS PASSED")
