"""Theorem B in its general form (u, v, D not necessarily in Q_p):
in Z[zeta_2N]/p^2, p not dividing 2N,   S_p(u+v,uv) * s == sigma_p(s),   s = 2i sin(th1) sin(th2)/sin(g) (s^2 = D).
All primes above p are tested at once (the ring is the product of the completions mod p^2)."""
import sys
sys.path.insert(0, 'debunk/trinomial/audit')
from math import gcd
from fractions import Fraction
from flint import nmod_poly, fmpq_poly
from check_B import Cyc
from sympy import primerange

def to_nmod(el, M):
    return nmod_poly([int(q.p) * pow(int(q.q), -1, M) % M for q in el.coeffs()], M)

tot = bad = 0; nonconst = 0; seen = set()
for N in [3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 16, 20, 21, 24]:
    K = Cyc(N); Mz = K.M
    for k1 in range(1, N):
        for k2 in range(k1, N):
            if k1 + k2 >= N: break
            tri = tuple(sorted((Fraction(k1, N), Fraction(k2, N)))) + (Fraction(N - k1 - k2, N),)
            if tri in seen: continue
            seen.add(tri)
            kg = N - k1 - k2
            u, v, b, c, D = K.triangle(k1, k2)
            w = lambda k: K.z(k) - K.z(-k)                       # 2i sin(k pi/N)
            s = K.mul(K.mul(w(k1), w(k2)), K.inv(w(kg)))         # 2i sin sin / sin
            assert K.mul(s, s) == D                              # s^2 = D exactly
            # the proof's identities, exactly, in Q(zeta):  a = (b-1+s)/2, (a-u)^2 = u e^{-2i th1}, (a-v)^2 = v e^{-2i th2}
            a = (b - 1 + s) / 2
            assert K.mul(a - u, a - u) == K.mul(u, K.z(-2 * k1)) and K.mul(a - v, a - v) == K.mul(v, K.z(-2 * k2))
            for p in primerange(3, 80):
                if Mz % p == 0: continue
                M = p * p
                phi = to_nmod(K.phi, M)
                bb, cc, ss = to_nmod(b, M), to_nmod(c, M), to_nmod(s, M)
                sig = to_nmod(K.sigma(p, s), M)
                red = lambda x: divmod(x, phi)[1]
                d = red(bb * bb - cc * 4)
                t0, t1 = nmod_poly([1], M), bb
                S = t0 + t1
                for n in range(1, p - 1):
                    t0, t1 = t1, red((bb * t1) * (2 * n + 1) - (d * t0) * n) * pow(n + 1, -1, M)
                    S += t1
                tot += 1
                if red(S * ss) != sig:
                    bad += 1; print("MISMATCH", N, k1, k2, p)
                if S.degree() > 0: nonconst += 1
print(f"cases {tot}, mismatches {bad}; cases where S_p mod p^2 is not a rational integer (D not in Q_p): {nonconst}")
