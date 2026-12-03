"""Trinomial determinants with index-tied power: top families from scan D, fitted and held out.
G_n(s, e) = det[ [z^(2i+e+s)] (1+2z+2z^2)^(i+j+e) ]_{0<=i,j<n}.   Usage: trinom.py [NMAX=40]"""
import sys, json
from w2lib import *
from families import ratfit, nn
from scanD import rows
import sympy as sp
from fractions import Fraction as F
def fam(b, d, al, be, g1, g2, s, e0, NMAX):
    R = rows(b, d, (al + be) * NMAX + e0 + 2)
    def tri(m, p):
        if m < 0 or p < 0 or p > 2 * m: return 0
        return R[m][p]
    return [det(lambda i, j: tri(al * i + be * j + e0, al * i + be * j + e0 + g1 * i + g2 * j + s), n) for n in range(1, NMAX + 1)]
if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    from hunter import budget
    out = {}
    with budget("S2-round", f"wave2 trinom.py: fit + holdout to n={NMAX} of trinomial determinant families") as bud:
        for name, par in {"G(0,0): [z^(2i)](1+2z+2z^2)^(i+j)": (2, 2, 1, 1, 1, -1, 0, 0), "G(1,1): [z^(2i+2)](1+2z+2z^2)^(i+j+1)": (2, 2, 1, 1, 1, -1, 1, 1),
                          "G(-1,1): [z^(2i)](1+2z+2z^2)^(i+j+1)": (2, 2, 1, 1, 1, -1, -1, 1),
                          "H(1,1): [z^(2i-2j+1)](1+z+z^2)^(2i+1)": (1, 1, 2, 0, 0, -2, 0, 1), "H(4,1): [z^(2i-2j+1)](1+4z+z^2)^(2i+1)": (4, 1, 2, 0, 0, -2, 0, 1),
                          "H(3,2): [z^(2i-2j+1)](1+3z+2z^2)^(2i+1)": (3, 2, 2, 0, 0, -2, 0, 1), "H(2,2)": (2, 2, 2, 0, 0, -2, 0, 1), "H(5,3) control": (5, 3, 2, 0, 0, -2, 0, 1), "H(1,5) control": (1, 5, 2, 0, 0, -2, 0, 1)}.items():
            v = fam(*par, NMAX)
            sm = max([n for n in range(1, NMAX + 1) if all(v[k - 1] != 0 and is_smooth(v[k - 1], 4 * k + 12) for k in range(1, n + 1))] or [0])
            qq = [(n, F(v[n + 1] * v[n - 1], v[n] ** 2)) for n in range(1, NMAX - 1) if v[n] != 0]
            f = ratfit([p for p in qq if p[0] <= 20], maxdeg=6)
            ok = f is not None and all(sp.Rational(x.numerator, x.denominator) == f.subs(nn, m) for m, x in qq)
            out[name] = {"first": [str(x) for x in v[:8]], "smooth_to": sm, "q": str(f), "q_holds_to": NMAX if ok else None, "digits": len(str(abs(v[-1])))}
            print(name, "|", v[:6], "| 4n+12-smooth to", sm, "| q(n) =", f, "| holds to NMAX:", ok, "| digits", out[name]["digits"], flush=True)
        bud["raw_hypotheses"] = len(out)
    json.dump(out, open("out/trinom.json", "w"), indent=1)
