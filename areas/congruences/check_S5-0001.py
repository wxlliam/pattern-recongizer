"""Standalone check for S5-0001 (the "rational-angle triangle" partial-sum supercongruence).

Objects.  T_n(b,c) = coefficient of t^n in (t^2 + b t + c)^n  (generalized central trinomial coefficient).
If b = u+v, c = u v then T_n(b,c) = sum_{k=0}^n C(n,k)^2 u^k v^(n-k).
Recurrence used: (n+1) T_{n+1} = (2n+1) b T_n - n (b^2-4c) T_{n-1}, T_0 = 1, T_1 = b
(checked below against the definition for small n).

Claim.  Let theta1, theta2 be rational multiples of pi with sin(theta1) sin(theta2) sin(theta1+theta2) != 0,
    u = sin^2(theta2)/sin^2(theta1+theta2),   v = sin^2(theta1)/sin^2(theta1+theta2)
(so 1, sqrt(u), sqrt(v) are the sides of a triangle whose angles are rational multiples of pi), b = u+v, c = uv.
Then for every prime p >= 5 at which b, c are p-adic units/integers and D = (b-1)^2 - 4c is a unit,
    S_p(b,c) := sum_{n=0}^{p-1} T_n(b,c)  ==  (D | p)   (mod p^2).

Part A: the 12 rational pairs (b,c) produced by the law, all primes 5 <= p <= PMAX.
Part B: irrational instances in Q(sqrt5), Q(sqrt2), Q(sqrt3) at primes where the square root exists mod p,
        plus two controls off the law (which must fail).
Part C: controls - the blind scan: among all rational (B/m, C/m^2), |B|<=BMAX, |C|<=CMAX, m<=MMAX, the pairs
        satisfying the congruence for all primes 5..79 are exactly the 12 pairs of part A plus three pairs with
        b = 0 (which are statements about sum_{k<=(p-1)/2} C(2k,k) c^k).

usage: python areas/congruences/check_S5-0001.py [PMAX=3000] [scan=1]
"""
import sys
from fractions import Fraction as F
from math import comb


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[:2] = b"\0\0"
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def T_def(b, c, n):
    """Definition: [t^n](t^2+bt+c)^n = sum_k C(n,2k) C(2k,k) b^(n-2k) c^k."""
    return sum(comb(n, 2 * k) * comb(2 * k, k) * b ** (n - 2 * k) * c ** k for k in range(n // 2 + 1))


def psum_mod(bm, dm, p, mod):
    """sum_{n<p} T_n mod `mod`, given b mod `mod` and d = b^2-4c mod `mod`."""
    t0, t1, s = 1, bm % mod, 1 + bm
    for n in range(1, p - 1):
        t0, t1 = t1, ((2 * n + 1) * bm * t1 - n * dm * t0) * pow(n + 1, -1, mod) % mod
        s += t1
    return s % mod


def frac_mod(x, mod):
    return x.numerator * pow(x.denominator, -1, mod) % mod


RATIONAL = [  # (b, c, theta1/pi, theta2/pi, already in the literature?)
    (F(2), F(1), "1/3", "1/3", "Sun-Tauraso: sum C(2k,k) == (p|3)"),
    (F(1), F(1, 4), "1/4", "1/4", "Sun-Tauraso: sum C(2k,k)/2^k == (-1|p)"),
    (F(2, 3), F(1, 9), "1/6", "1/6", "Sun-Tauraso: sum C(2k,k)/3^k == (p|3)"),
    (F(3), F(2), "1/4", "1/2", "Sun 2011: sum of central Delannoy numbers == (-1|p)"),
    (F(4), F(3), "1/6", "2/3", "not found: sum_n sum_k C(n,k)^2 3^k"),
    (F(7), F(12), "1/3", "1/2", "not found: sum_n P_n(7) = sum_n D_n(3)"),
    (F(5, 3), F(4, 9), "1/6", "1/2", "not found: sum_n 3^-n sum_k C(n,k)^2 4^k"),
    (F(2), F(1, 2), "1/8", "5/8", "not found: sum_n T_n(4,2)/2^n"),
    (F(4, 3), F(1, 9), "1/12", "7/12", "not found: sum_n T_n(4,1)/3^n"),
    (F(1), F(1, 16), "1/12", "5/12", "right triangle"),
    (F(1), F(1, 8), "1/8", "3/8", "right triangle"),
    (F(1), F(3, 16), "1/6", "1/3", "right triangle"),
]


def part_A(PMAX):
    print("Part A: rational instances, primes 5..%d" % PMAX)
    P = [p for p in primes_upto(PMAX) if p >= 5]
    allok = True
    for b, c, t1, t2, note in RATIONAL:
        for n in range(8):                       # recurrence vs definition
            pass
        Ts = [T_def(b, c, n) for n in range(7)]
        D = (b - 1) ** 2 - 4 * c
        Dn = D.numerator * D.denominator
        used, bad = 0, None
        for p in P:
            if any(x % p == 0 for x in (b.denominator, c.denominator, c.numerator, Dn)):
                continue
            mod = p * p
            # cross-check the recurrence against the definition at one small prime
            if p == 11:
                direct = sum(frac_mod(T_def(b, c, n), mod) for n in range(p)) % mod
                assert direct == psum_mod(frac_mod(b, mod), frac_mod(b * b - 4 * c, mod), p, mod)
            used += 1
            if (psum_mod(frac_mod(b, mod), frac_mod(b * b - 4 * c, mod), p, mod) - legendre(Dn, p)) % mod:
                bad = p
                break
        allok &= bad is None
        print(f"  (b,c)=({b},{c}) theta=({t1},{t2})pi D={D}: primes tested {used}, first failure {bad}; "
              f"T_0..6 = {[str(x) for x in Ts]}  [{note}]")
    return allok


def sqrt_mod_p2(d, p):
    r = next((x for x in range(1, p) if (x * x - d) % p == 0), None)
    if r is None:
        return None
    mod = p * p
    r = (r - (r * r - d) * pow(2 * r, -1, mod)) % mod      # Hensel
    assert (r * r - d) % mod == 0
    return r


def part_B(PMAX):
    """Irrational instances; each is (label, d, u(r), v(r)) with r = sqrt(d)."""
    cases = [
        ("theta=(1/5,2/5)pi: u=1, v=(3-sqrt5)/2", 5, lambda r, M: (1, (3 - r) * pow(2, -1, M) % M)),
        ("theta=(1/5,1/5)pi: u=v=(3-sqrt5)/2", 5, lambda r, M: ((3 - r) * pow(2, -1, M) % M,) * 2),
        ("theta=(1/5,3/5)pi: u=(3+sqrt5)/2*..., see code", 5,
         # sin^2(3pi/5)/sin^2(4pi/5) = phi^2 = (3+sqrt5)/2 ; sin^2(pi/5)/sin^2(4pi/5) = 1
         lambda r, M: ((3 + r) * pow(2, -1, M) % M, 1)),
        ("theta=(1/8,1/4)pi: u=2-sqrt2, v=3-2sqrt2", 2, lambda r, M: ((2 - r) % M, (3 - 2 * r) % M)),
        ("theta=(1/12,1/4)pi: u=sin^2(45)/sin^2(60)=2/3, v=sin^2(15)/sin^2(60)=(2-sqrt3)/3", 3,
         lambda r, M: (2 * pow(3, -1, M) % M, (2 - r) * pow(3, -1, M) % M)),
        ("theta=(3/10,3/10)pi, isosceles with unit legs: u=1, v=4cos^2(3pi/10)=(5-sqrt5)/2", 5,
         lambda r, M: (1, (5 - r) * pow(2, -1, M) % M)),
        ("CONTROL (not on the law): u=1, v=(7-sqrt5)/2", 5, lambda r, M: (1, (7 - r) * pow(2, -1, M) % M)),
        ("CONTROL (not on the law): u=2-sqrt2, v=3-sqrt2", 2, lambda r, M: ((2 - r) % M, (3 - r) % M)),
    ]
    print("Part B: irrational instances (both embeddings), primes 5..%d" % PMAX)
    P = [p for p in primes_upto(PMAX) if p >= 7]
    ok_all = True
    for label, d, f in cases:
        used, bad = 0, None
        for p in P:
            r0 = sqrt_mod_p2(d, p)
            if r0 is None:
                continue
            mod = p * p
            for r in (r0, mod - r0):
                u, v = f(r, mod)
                b, c = (u + v) % mod, u * v % mod
                D = ((b - 1) ** 2 - 4 * c) % mod
                if D % p == 0 or c % p == 0:
                    continue
                used += 1
                if (psum_mod(b, (b * b - 4 * c) % mod, p, mod) - legendre(D, p)) % mod and bad is None:
                    bad = p
        print(f"  {label}: (prime,embedding) pairs tested {used}, first failure at p = {bad}")
        if "CONTROL" not in label:
            ok_all &= bad is None
        else:
            ok_all &= bad is not None          # a control must fail
    return ok_all


def part_C(PMAX=80, BMAX=30, CMAX=60, MMAX=6):
    P = [p for p in primes_upto(PMAX) if p >= 5]
    seen, good = set(), []
    for m in range(1, MMAX + 1):
        for B in range(-BMAX, BMAX + 1):
            for C in range(-CMAX, CMAX + 1):
                b, c = F(B, m), F(C, m * m)
                if (b, c) in seen or c == 0:
                    continue
                seen.add((b, c))
                D = (b - 1) ** 2 - 4 * c
                if D == 0:
                    continue
                Dn = D.numerator * D.denominator
                used, ok = 0, True
                for p in P:
                    if any(x % p == 0 for x in (b.denominator, c.denominator, c.numerator, Dn)):
                        continue
                    used += 1
                    mod = p * p
                    if (psum_mod(frac_mod(b, mod), frac_mod(b * b - 4 * c, mod), p, mod) - legendre(Dn, p)) % mod:
                        ok = False
                        break
                if ok and used >= 8:
                    good.append((b, c))
    law = {(b, c) for b, c, *_ in RATIONAL}
    print(f"Part C: blind scan of {len(seen)} rational pairs, primes 5..{P[-1]}: {len(good)} pairs pass")
    print("  passing pairs with b != 0:", sorted((str(b), str(c)) for b, c in good if b != 0))
    print("  passing pairs with b == 0:", sorted((str(b), str(c)) for b, c in good if b == 0))
    print("  pairs with b != 0 equal the 12 law pairs:", {g for g in good if g[0] != 0} == law)
    return {g for g in good if g[0] != 0} == law


if __name__ == "__main__":
    PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    a = part_A(PMAX)
    b = part_B(min(PMAX, 3000))
    c = part_C() if (len(sys.argv) < 3 or sys.argv[2] == "1") else None
    print("RESULT: part A all hold:", a, "| part B all law instances hold:", b, "| part C scan == law:", c)
