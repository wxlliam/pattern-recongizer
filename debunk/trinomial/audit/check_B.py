"""Referee checks for Theorem B, the Corollary and the Lemma (written without reading the author's scripts).

part 1: the 12 rational pairs, all primes 5 <= p < 500 (and p = 3 for information); side claims of the proof.
part 2: exact enumeration (arithmetic in Q(zeta_2N)) of all rational-angle triangles with b, c rational,
        for every N <= NMAX and for N = 120.
part 3: triangles with irrational (b,c): every embedding Q(b,c) -> Q_p found via a primitive element,
        S_p(b,c) mod p^2 against the Legendre symbol (D|p); classified by where u, v live.
"""
import sys
from fractions import Fraction
from math import gcd
from flint import fmpq_poly, fmpz_poly, fmpq_mat, fmpq
from sympy import primerange, legendre_symbol

PAIRS = [(2, 1), (1, Fraction(1, 4)), (Fraction(2, 3), Fraction(1, 9)), (3, 2), (4, 3), (7, 12),
         (Fraction(5, 3), Fraction(4, 9)), (2, Fraction(1, 2)), (Fraction(4, 3), Fraction(1, 9)),
         (1, Fraction(1, 16)), (1, Fraction(1, 8)), (1, Fraction(3, 16))]


def S_mod(p, b, c, M):
    """sum_{n<p} T_n(b,c) mod M (M a power of p), b, c integers mod M; three-term recurrence (checked in check_A)."""
    t0, t1 = 1, b % M
    S = (t0 + t1) % M
    d = (b * b - 4 * c) % M
    for n in range(1, p - 1):
        t0, t1 = t1, ((2 * n + 1) * b * t1 - n * d * t0) * pow(n + 1, -1, M) % M
        S += t1
    return S % M


def S_exact(p, b, c):
    """exact rational S_p from the definition of T_n (independent of the recurrence)."""
    from math import factorial
    S = Fraction(0)
    for n in range(p):
        for k in range(n // 2 + 1):
            S += Fraction(factorial(n), factorial(k) ** 2 * factorial(n - 2 * k)) * Fraction(b) ** (n - 2 * k) * Fraction(c) ** k
    return S


def red(q, M):
    q = Fraction(q)
    return q.numerator * pow(q.denominator, -1, M) % M


def vp(q, p):
    q = Fraction(q)
    if q == 0:
        return 10 ** 9
    e = 0
    n, d = q.numerator, q.denominator
    while n % p == 0:
        n //= p; e += 1
    while d % p == 0:
        d //= p; e -= 1
    return e


def part1():
    print("== part 1: the 12 rational pairs ==")
    tot = bad = 0
    for (b, c) in PAIRS:
        D = (Fraction(b) - 1) ** 2 - 4 * Fraction(c)
        disc_uv = Fraction(b) ** 2 - 4 * Fraction(c)
        fails = []
        for p in primerange(5, 500):
            assert vp(b, p) >= 0 and vp(c, p) == 0 and vp(D, p) == 0, (b, c, p)
            M = p * p
            s = S_mod(p, red(b, M), red(c, M), M)
            if p < 40:   # cross-check against exact rational arithmetic from the definition
                se = S_exact(p, b, c)
                assert red(se, M) == s
            L = legendre_symbol(red(D, p), p)
            tot += 1
            if (s - L) % M != 0:
                bad += 1; fails.append(p)
        # p = 3, for information
        p = 3
        info3 = "hypotheses fail at 3"
        if vp(b, 3) >= 0 and vp(c, 3) == 0 and vp(D, 3) == 0:
            s = S_mod(3, red(b, 9), red(c, 9), 9)
            L = legendre_symbol(red(D, 3), 3)
            info3 = f"p=3: S={s} mod 9, (D|3)={L}, holds={((s - L) % 9 == 0)}, v_3(b^2-4c)={vp(disc_uv, 3) if disc_uv else 'inf'}"
        print(f"(b,c)=({b},{c}) D={D} b^2-4c={disc_uv}: primes 5..499 failures={fails};  {info3}")
    print(f"total cases {tot}, failures {bad}")
    assert bad == 0
    # side claims
    print("-- side claims --")
    for (b, c) in [(0, Fraction(1, 8)), (0, Fraction(1, 16)), (0, Fraction(3, 16))]:
        D = (Fraction(b) - 1) ** 2 - 4 * Fraction(c)
        f = [p for p in primerange(5, 500) if vp(D, p) == 0 and vp(c, p) == 0 and
             (S_mod(p, red(b, p * p), red(c, p * p), p * p) - legendre_symbol(red(D, p), p)) % (p * p) != 0]
        print(f"(b,c)=({b},{c}) [b=0, not a triangle]: failures for 5<=p<500: {f}")
    b, c = 3, 4
    D = (b - 1) ** 2 - 4 * c
    f = [p for p in primerange(5, 200) if D % p and (S_mod(p, b, c, p * p) - legendre_symbol(D % p, p)) % (p * p) != 0]
    print(f"(b,c)=(3,4), D={D}: failing primes in 5..199: {f[:12]}{'...' if len(f) > 12 else ''} ({len(f)} of {len([p for p in primerange(5,200) if D % p])})")


# ---------- exact arithmetic in Q(zeta_M), M = 2N, zeta = exp(i pi/N) ----------
class Cyc:
    def __init__(self, N):
        self.N = N
        self.M = 2 * N
        self.phi = fmpq_poly([int(x) for x in fmpz_poly.cyclotomic(self.M).coeffs()])
        self.deg = self.phi.degree()
        self.x = fmpq_poly([0, 1])
        self._z = {}

    def z(self, k):
        k %= self.M
        if k not in self._z:
            e = fmpq_poly([0] * k + [1])
            self._z[k] = e % self.phi
        return self._z[k]

    def mul(self, a, b):
        return (a * b) % self.phi

    def inv(self, a):
        g, s, t = a.xgcd(self.phi)
        assert g.degree() == 0
        return (s / g.coeffs()[0]) % self.phi if not g.is_one() else s % self.phi

    def m4sin2(self, k):
        """-4 sin^2(k pi/N) = (zeta^k - zeta^-k)^2"""
        w = self.z(k) - self.z(-k)
        return self.mul(w, w)

    def sigma(self, a, el):
        """Galois automorphism zeta -> zeta^a"""
        r = fmpq_poly([0])
        for j, cf in enumerate(el.coeffs()):
            if cf != 0:
                r += cf * self.z(a * j)
        return r

    def triangle(self, k1, k2):
        """theta1 = k1 pi/N, theta2 = k2 pi/N, g = pi - theta1 - theta2; returns u, v, b, c, D"""
        kg = self.N - k1 - k2
        ig = self.inv(self.m4sin2(kg))
        u = self.mul(self.m4sin2(k2), ig)
        v = self.mul(self.m4sin2(k1), ig)
        b = u + v
        c = self.mul(u, v)
        D = self.mul(b - 1, b - 1) - 4 * c
        return u, v, b, c, D


def is_rat(el):
    return el.degree() <= 0


def rat(el):
    cf = el.coeffs()
    q = cf[0] if cf else fmpq(0)
    return Fraction(int(q.p), int(q.q))


def part2(NMAX):
    print("== part 2: exact enumeration of rational-angle triangles with b, c rational ==")
    found = {}
    ntri = 0
    for N in list(range(3, NMAX + 1)) + [120]:
        K = Cyc(N)
        for k1 in range(1, N):
            for k2 in range(k1, N):
                if k1 + k2 >= N:
                    break
                ntri += 1
                u, v, b, c, D = K.triangle(k1, k2)
                if is_rat(b) and is_rat(c):
                    key = (rat(b), rat(c))
                    g = gcd(gcd(k1, k2), N)
                    ang = (Fraction(k1, N), Fraction(k2, N), Fraction(N - k1 - k2, N))
                    found.setdefault(key, set()).add(ang)
    print(f"triangles examined (theta1<=theta2, any g; N<={NMAX} and N=120): {ntri}")
    for key in sorted(found):
        angs = sorted(found[key])
        print(f"  (b,c)=({key[0]},{key[1]})  angles/pi (theta1,theta2,g): " + "; ".join(f"({a[0]},{a[1]},{a[2]})" for a in angs))
    S1 = set(found)
    S2 = set((Fraction(b), Fraction(c)) for b, c in PAIRS)
    print(f"number of distinct rational pairs found: {len(S1)}; equals the list of 12: {S1 == S2}")
    assert S1 == S2


def part3(Ns, PMAX):
    print("== part 3: triangles with irrational (b,c), all embeddings Q(b,c) -> Q_p ==")
    stats = {}
    diag = {}
    fails = []
    skipped = 0
    ntri = 0
    seen = set()
    for N in Ns:
        K = Cyc(N)
        units = [a for a in range(1, K.M) if gcd(a, K.M) == 1]
        for k1 in range(1, N):
            for k2 in range(k1, N):
                if k1 + k2 >= N:
                    break
                tri = tuple(sorted((Fraction(k1, N), Fraction(k2, N)))) + (Fraction(N - k1 - k2, N),)
                if tri in seen:
                    continue
                seen.add(tri)
                u, v, b, c, D = K.triangle(k1, k2)
                if is_rat(b) and is_rat(c):
                    continue
                ntri += 1
                e_uv = K.mul(b, b) - 4 * c          # (u-v)^2
                conj = set((str(K.sigma(a, b)), str(K.sigma(a, c))) for a in units)
                d = len(conj)
                # primitive elements theta = b + k c
                cands = []
                for k in range(0, 12):
                    th = b + k * c
                    if len(set(str(K.sigma(a, th)) for a in units)) != d:
                        continue
                    # powers of theta, minimal polynomial, b and c as polynomials in theta
                    pw = [fmpq_poly([1])]
                    for _ in range(d):
                        pw.append(K.mul(pw[-1], th))
                    rows = []
                    for i in range(K.deg):
                        def cf(e, i=i):
                            cc = e.coeffs()
                            return cc[i] if i < len(cc) else fmpq(0)
                        rows.append([cf(pw[j]) for j in range(d)] + [cf(pw[d]), cf(b), cf(c), cf(e_uv)])
                    R = fmpq_mat(rows).rref()[0]
                    T = R.tolist()
                    for i in range(d):
                        assert all((T[i][j] == (1 if i == j else 0)) for j in range(d))
                    for i in range(d, K.deg):
                        assert all(x == 0 for x in T[i])
                    minp = [-T[i][d] for i in range(d)] + [fmpq(1)]        # monic, low to high
                    Bc = [T[i][d + 1] for i in range(d)]
                    Cc = [T[i][d + 2] for i in range(d)]
                    Ec = [T[i][d + 3] for i in range(d)]
                    cands.append((minp, Bc, Cc, Ec))
                    if len(cands) == 4:
                        break
                assert cands, "no primitive element"
                for p in primerange(3, PMAX):
                    done = False
                    for (minp, Bc, Cc, Ec) in cands:
                        M3 = p ** 3
                        den = 1
                        for q in minp:
                            den = den * int(q.q) // gcd(den, int(q.q))
                        P = [int(q.p) * (den // int(q.q)) for q in minp]      # primitive up to content
                        g0 = 0
                        for x in P:
                            g0 = gcd(g0, x)
                        P = [x // g0 for x in P]
                        dP = [j * P[j] for j in range(1, len(P))]
                        ev = lambda pol, r, m: sum(cf * pow(r, j, m) for j, cf in enumerate(pol)) % m
                        roots = [r for r in range(p) if ev(P, r, p) == 0]
                        if any(ev(dP, r, p) == 0 for r in roots):
                            continue          # multiple root: try another primitive element
                        if any(int(q.q) % p == 0 for q in Bc + Cc + Ec):
                            continue
                        done = True
                        if roots:
                            diag['(triangle,p) with at least one embedding'] = diag.get('(triangle,p) with at least one embedding', 0) + 1
                        for r in roots:
                            for _ in range(3):
                                r = (r - ev(P, r, M3) * pow(ev(dP, r, M3), -1, M3)) % M3
                            assert ev(P, r, M3) == 0
                            evq = lambda pol, r=r: sum(int(q.p) * pow(int(q.q), -1, M3) * pow(r, j, M3) for j, q in enumerate(pol)) % M3
                            bp, cp, ep = evq(Bc), evq(Cc), evq(Ec)
                            Dp = ((bp - 1) ** 2 - 4 * cp) % M3
                            assert (bp * bp - 4 * cp - ep) % M3 == 0
                            if cp % p == 0 or Dp % p == 0:
                                key = (p if p == 3 else '>=5', 'hypothesis fails (c or D not a unit)')
                                stats[key] = stats.get(key, 0) + 1
                                continue
                            M = p * p
                            s = S_mod(p, bp, cp, M)
                            L = legendre_symbol(Dp % p, p)
                            if e_uv.is_zero():
                                cat = 'u=v'
                            elif ep % p == 0:
                                cat = 'p | (u-v)^2 != 0 (ramified or non-unit)'
                            elif legendre_symbol(ep % p, p) == 1:
                                cat = 'u,v in Q_p'
                            else:
                                cat = 'u,v in unramified quadratic ext'
                            ok = (s - L) % M == 0
                            diag['L=%+d' % L] = diag.get('L=%+d' % L, 0) + 1
                            if (S_mod(p, bp + p, cp, M) - L) % M == 0:
                                assert bp % p == 1, 'control b+p holds although b != 1 mod p'
                                diag['control b+p still holds'] = diag.get('control b+p still holds', 0) + 1
                            if (S_mod(p, bp, cp + p, M) - L) % M == 0:
                                diag['control c+p still holds'] = diag.get('control c+p still holds', 0) + 1
                            key = (p if p == 3 else '>=5', cat, 'holds' if ok else 'FAILS')
                            stats[key] = stats.get(key, 0) + 1
                            if not ok:
                                fails.append((N, k1, k2, p, cat))
                        break
                    if not done:
                        skipped += 1
                        diag['skipped at p=%d' % p] = diag.get('skipped at p=%d' % p, 0) + 1
                        if K.M % p != 0:
                            diag['SKIPPED WITH p NOT DIVIDING 2N'] = diag.get('SKIPPED WITH p NOT DIVIDING 2N', 0) + 1
    print(f"irrational triangles tested: {ntri} (N in {Ns}), primes 3 <= p < {PMAX}")
    for key in sorted(stats, key=str):
        print("  ", key, stats[key])
    print(f"(triangle, prime) combinations skipped because no usable primitive element (p ramified in Q(b,c) or index divisor): {skipped}")
    print("   diagnostics:", {k: diag[k] for k in sorted(diag)})
    f5 = [f for f in fails if f[3] >= 5]
    print(f"failures with p>=5: {len(f5)} {f5[:10]}")
    print(f"failures with p=3: {len(fails) - len(f5)} {[f for f in fails if f[3] == 3][:10]}")
    assert not f5


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("1", "all"):
        part1()
    if which in ("2", "all"):
        part2(48)
    if which in ("3", "all"):
        part3([5, 7, 8, 9, 10, 11, 12, 13, 15, 16, 18, 20, 24, 30], 200)
    print("DONE")
