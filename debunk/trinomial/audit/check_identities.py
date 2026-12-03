"""Exact (symbolic) verification of the algebraic identities used in Theorem B and in the referee's Lemma R,
in the ring Z[u,v][a]/(a^2-(b-1)a+c), and of the trigonometric identities in Q(zeta_2N)."""
import sys
sys.path.insert(0, 'debunk/trinomial/audit')
from sympy import symbols, rem, expand, Poly
u, v, a = symbols('u v a')
b, c = u + v, u * v
f = a**2 - (b - 1) * a + c
ap = b - 1 - a
d = a - ap
D = (b - 1)**2 - 4 * c
R = lambda e: rem(Poly(expand(e), a, u, v), Poly(f, a, u, v)).as_expr()
checks = {
    "a a' = c": a * ap - c,
    "d^2 = D": d**2 - D,
    "(a-u)(a'-u) = u": (a - u) * (ap - u) - u,
    "(a-v)(a'-v) = v": (a - v) * (ap - v) - v,
    "(a-u)(a-v) = -a": (a - u) * (a - v) + a,
    "(a'-u)(a'-v) = -a'": (ap - u) * (ap - v) + ap,
    "(a-u)+(a'-u) = v-u-1": (a - u) + (ap - u) - (v - u - 1),
    "Lemma R: (a-u)^2 v - (a-v)^2 u = (v-u) a d": (a - u)**2 * v - (a - v)**2 * u - (v - u) * a * d,
    "D as a polynomial in u has discriminant 16 v": Poly(expand(D), u).discriminant() - 16 * v,
}
for k, e in checks.items():
    r = R(e)
    print(("OK   " if r == 0 else "FAIL ") + k)
    assert r == 0

# trigonometric identities, exactly in Q(zeta_2N), all triangles with angles in (pi/N)Z
from check_B import Cyc
n = 0
for N in range(3, 31):
    K = Cyc(N)
    for k1 in range(1, N):
        for k2 in range(1, N):
            kg = N - k1 - k2
            if kg % N == 0:
                continue                        # sin g = 0 excluded; kg < 0 allowed (not a genuine triangle)
            w = lambda k: K.z(k) - K.z(-k)      # 2i sin(k pi/N)
            ig = K.inv(K.m4sin2(kg))
            uu = K.mul(K.m4sin2(k2), ig); vv = K.mul(K.m4sin2(k1), ig)
            bb = uu + vv; cc = K.mul(uu, vv); DD = K.mul(bb - 1, bb - 1) - 4 * cc
            s = K.mul(K.mul(w(k1), w(k2)), K.inv(w(kg)))
            aa = (bb - 1 + s) / 2
            assert K.mul(s, s) == DD
            assert K.mul(aa, aa) - K.mul(bb - 1, aa) + cc == 0
            assert K.mul(aa - uu, aa - uu) == K.mul(uu, K.z(-2 * k1))
            assert K.mul(aa - vv, aa - vv) == K.mul(vv, K.z(-2 * k2))
            assert K.mul(aa, aa) == K.mul(cc, K.z(2 * kg))                   # a^2/(uv) = e^{2ig}
            assert DD == K.mul(cc, K.m4sin2(kg))                             # D = c * (-4 sin^2 g), i.e. c/D = -1/(4 sin^2 g)
            # (u-v)^2 = sin^2(th2-th1)/sin^2 g
            assert K.mul(uu - vv, uu - vv) == K.mul(K.m4sin2(k2 - k1), ig)
            n += 1
print(f"trigonometric identities of the Corollary verified exactly in Q(zeta_2N) for {n} angle pairs (N<=30, including non-genuine triangles)")
