"""Prong 2: polynomial continued fractions with positive coefficients.
   x = a(0) + b(1)/(a(1) + b(2)/(a(2) + ...)),  a(n) = a1 n + a0,  b(n) = b2 n^2 + b1 n + b0, all >= 0.
   Exploration (mpmath PSLQ) then rigorous check: with a, b > 0 consecutive convergents bracket the limit, so two exact
   rational convergents give a rigorous bracket, compared with a python-flint arb ball of the closed form.
       python areas/constants/pcf.py explore   -> data/pcf_hits.json
       python areas/constants/pcf.py verify    -> data/pcf_verified.json (>= 200 digits each)
"""
import sys, json, math, itertools, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from fractions import Fraction
import mpmath as mp
from hunter import constants
HERE = Path(__file__).resolve().parent

BASIS = {
    "pi": lambda: mp.pi, "e": lambda: mp.e, "e^2": lambda: mp.e ** 2, "sqrt(e)": lambda: mp.sqrt(mp.e), "log2": lambda: mp.log(2), "log3": lambda: mp.log(3),
    "zeta3": lambda: mp.zeta(3), "catalan": lambda: mp.catalan, "pi^2": lambda: mp.pi ** 2, "pi*sqrt3": lambda: mp.pi * mp.sqrt(3),
    "pi*sqrt2": lambda: mp.pi * mp.sqrt(2), "log(1+sqrt2)*sqrt2": lambda: mp.log(1 + mp.sqrt(2)) * mp.sqrt(2), "sqrt5*log(phi)": lambda: mp.sqrt(5) * mp.log((1 + mp.sqrt(5)) / 2),
    "sqrt3*log(2+sqrt3)": lambda: mp.sqrt(3) * mp.log(2 + mp.sqrt(3)),
    "I1(2)/I0(2)": lambda: mp.besseli(1, 2) / mp.besseli(0, 2), "I1(1)/I0(1)": lambda: mp.besseli(1, 1) / mp.besseli(0, 1),
    "I1(2sqrt2)/I0(2sqrt2)*sqrt2": lambda: mp.sqrt(2) * mp.besseli(1, 2 * mp.sqrt(2)) / mp.besseli(0, 2 * mp.sqrt(2)),
    "I1(2sqrt3)/I0(2sqrt3)*sqrt3": lambda: mp.sqrt(3) * mp.besseli(1, 2 * mp.sqrt(3)) / mp.besseli(0, 2 * mp.sqrt(3)),
    "I1(4)/I0(4)": lambda: mp.besseli(1, 4) / mp.besseli(0, 4),
    "sqrt(pi e/2) erfc(1/sqrt2)": lambda: mp.sqrt(mp.pi * mp.e / 2) * mp.erfc(1 / mp.sqrt(2)),
    "sqrt(pi) e erfc(1)": lambda: mp.sqrt(mp.pi) * mp.e * mp.erfc(1),
    "sqrt(pi) e^(1/4) erfc(1/2)": lambda: mp.sqrt(mp.pi) * mp.exp(mp.mpf(1) / 4) * mp.erfc(mp.mpf(1) / 2),
    "sqrt(2pi) e^2 erfc(sqrt2)": lambda: mp.sqrt(2 * mp.pi) * mp.e ** 2 * mp.erfc(mp.sqrt(2)),
    "e E1(1)": lambda: mp.e * mp.e1(1), "e^2 E1(2)": lambda: mp.e ** 2 * mp.e1(2), "sqrt(e) E1(1/2)": lambda: mp.sqrt(mp.e) * mp.e1(0.5),
    "Gamma(1/4)^2/sqrt(pi)": lambda: mp.gamma(0.25) ** 2 / mp.sqrt(mp.pi), "Gamma(1/3)^3/pi": lambda: mp.gamma(mp.mpf(1) / 3) ** 3 / mp.pi,
    "Gamma(1/4)^4/pi^2": lambda: mp.gamma(0.25) ** 4 / mp.pi ** 2, "tanh(1/2)^-1 dummy e": lambda: mp.e ** 3,
    "e^4": lambda: mp.e ** 4, "tan(1)": lambda: mp.tan(1), "tanh(sqrt2)*sqrt2": lambda: mp.sqrt(2) * mp.tanh(mp.sqrt(2)), "tanh(sqrt3)*sqrt3": lambda: mp.sqrt(3) * mp.tanh(mp.sqrt(3)),
    "tan(sqrt2)*sqrt2": lambda: mp.sqrt(2) * mp.tan(mp.sqrt(2)), "atan(1/2)": lambda: mp.atan(0.5), "atan(1/3)": lambda: mp.atan(mp.mpf(1) / 3),
    "log(3/2)": lambda: mp.log(1.5), "atan(sqrt2)*sqrt2": lambda: mp.sqrt(2) * mp.atan(mp.sqrt(2)), "atan(1/sqrt2)*sqrt2": lambda: mp.sqrt(2) * mp.atan(1 / mp.sqrt(2)),
}


def grid():
    out = []
    for a1 in range(0, 4):
        for a0 in range(1, 5):
            for b2 in range(0, 4):
                for b1 in range(0, 4):
                    for b0 in range(0, 4):
                        if b2 == b1 == b0 == 0:
                            continue
                        g = math.gcd(a1, a0)
                        dup = any(a1 % c == 0 and a0 % c == 0 and b2 % (c * c) == 0 and b1 % (c * c) == 0 and b0 % (c * c) == 0 for c in (2, 3))
                        if dup:
                            continue
                        out.append((a1, a0, b2, b1, b0))
    return out


def value_float(p, dps=70, nmax=6000):
    a1, a0, b2, b1, b0 = p
    with mp.workdps(dps + 10):
        P0, Q0, P1, Q1 = mp.mpf(1), mp.mpf(0), mp.mpf(a0), mp.mpf(1)
        last = None
        for k in range(1, nmax + 1):
            a = a1 * k + a0
            b = b2 * k * k + b1 * k + b0
            P0, Q0, P1, Q1 = P1, Q1, a * P1 + b * P0, a * Q1 + b * Q0
            if k % 64 == 0:
                s = mp.mpf(2) ** (-mp.mag(Q1))
                P0 *= s; Q0 *= s; P1 *= s; Q1 *= s
                v = P1 / Q1
                if abs(P0 / Q0 - v) < mp.mpf(10) ** (-dps):
                    return v
        return None


def explore():
    hits, unidentified, slow, alg = [], [], 0, 0
    G = grid()
    mp.mp.dps = 80
    basis = {k: f() for k, f in BASIS.items()}
    t0 = time.time()
    for p in G:
        x = value_float(p)
        if x is None:
            slow += 1
            continue
        r = mp.pslq([1, x, x * x], maxcoeff=2000, maxsteps=5000)
        if r is not None:
            alg += 1
            hits.append({"pcf": p, "const": "algebraic", "rel": [int(t) for t in r]})
            continue
        found = None
        for name, K in basis.items():
            r = mp.pslq([1, x, K, x * K], maxcoeff=200, maxsteps=5000)
            if r is not None and (r[1] != 0 or r[3] != 0):
                found = (name, [int(t) for t in r])
                break
        if found:
            hits.append({"pcf": p, "const": found[0], "rel": found[1]})
        else:
            unidentified.append({"pcf": p, "x": mp.nstr(x, 30)})
    json.dump({"grid": len(G), "slow": slow, "algebraic": alg, "hits": hits, "unidentified": unidentified},
              open(HERE / "data" / "pcf_hits.json", "w"), indent=0)
    print("grid", len(G), "not converged to 70 digits in 6000 steps", slow, "algebraic", alg, "identified", len(hits) - alg,
          "unidentified", len(unidentified), "sec", round(time.time() - t0, 1))


if __name__ == "__main__":
    if sys.argv[1] == "explore":
        explore()


def arb_basis(f):
    A = f.arb
    s2, s3 = A(2).sqrt(), A(3).sqrt()
    return {
        "pi": A.pi(), "e": A(1).exp(), "e^2": A(2).exp(), "sqrt(e)": (A(1) / 2).exp(), "log(3/2)": (A(3) / 2).log(),
        "tanh(1/2)^-1 dummy e": A(3).exp(), "pi*sqrt3": A.pi() * s3,
        "sqrt3*log(2+sqrt3)": s3 * (2 + s3).log(), "atan(sqrt2)*sqrt2": s2 * s2.atan(),
        "I1(2)/I0(2)": A(2).bessel_i(1) / A(2).bessel_i(0), "I1(1)/I0(1)": A(1).bessel_i(1) / A(1).bessel_i(0),
        "I1(2sqrt2)/I0(2sqrt2)*sqrt2": s2 * (2 * s2).bessel_i(1) / (2 * s2).bessel_i(0),
        "I1(2sqrt3)/I0(2sqrt3)*sqrt3": s3 * (2 * s3).bessel_i(1) / (2 * s3).bessel_i(0),
        "tanh(sqrt2)*sqrt2": s2 * s2.tanh(), "tanh(sqrt3)*sqrt3": s3 * s3.tanh(),
        "sqrt(2pi) e^2 erfc(sqrt2)": (2 * A.pi()).sqrt() * A(2).exp() * s2.erfc(),
        "sqrt(pi) e erfc(1)": A.pi().sqrt() * A(1).exp() * A(1).erfc(),
    }


def bracket(p, digits=205, nmax=40000):
    """Exact rational bracket from consecutive convergents (all a(n), b(n) > 0, so the value lies between them)."""
    a1, a0, b2, b1, b0 = p
    P0, Q0, P1, Q1 = 1, 0, a0, 1
    for k in range(1, nmax + 1):
        a = a1 * k + a0
        b = b2 * k * k + b1 * k + b0
        assert a > 0 and b > 0
        P0, Q0, P1, Q1 = P1, Q1, a * P1 + b * P0, a * Q1 + b * Q0
        if k % 50 == 0 and abs(P0 * Q1 - P1 * Q0) * 10 ** digits < Q0 * Q1:
            lo, hi = sorted([Fraction(P0, Q0), Fraction(P1, Q1)])
            return lo, hi, k
    return None


def verify():
    import flint
    flint.ctx.prec = 1200
    d = json.load(open(HERE / "data" / "pcf_hits.json"))
    B = arb_basis(flint)
    out = []
    for h in d["hits"]:
        p = tuple(h["pcf"])
        br = bracket(p)
        if br is None:
            out.append({**h, "digits": 0, "note": "bracket did not reach 205 digits in 40000 steps"})
            continue
        lo, hi, n = br
        if h["const"] == "algebraic":
            r0, r1, r2 = h["rel"]           # r0 + r1 x + r2 x^2 = 0
            if r2 == 0:
                pred = flint.arb(-r0) / r1
            else:
                disc = flint.arb(r1 * r1 - 4 * r2 * r0).sqrt()
                cands = [(-r1 + disc) / (2 * r2), (-r1 - disc) / (2 * r2)]
                mid = flint.arb(lo.numerator) / lo.denominator
                pred = min(cands, key=lambda c: abs(float((c - mid).mid())))
        else:
            r0, r1, r2, r3 = h["rel"]       # r0 + r1 x + r2 K + r3 x K = 0
            K = B[h["const"]]
            pred = -(r0 + r2 * K) / (r1 + r3 * K)
        err = max(abs(pred - flint.arb(lo.numerator) / lo.denominator), abs(pred - flint.arb(hi.numerator) / hi.denominator))
        ub = err.upper()
        digits = int(-float(ub.log() / flint.arb(10).log().mid())) if ub > 0 else 999
        out.append({**h, "digits": digits, "steps": n})
    json.dump(out, open(HERE / "data" / "pcf_verified.json", "w"), indent=0)
    bad = [o for o in out if o["digits"] < 200]
    print("verified", len(out), "hits; min digits", min(o["digits"] for o in out), "; below 200:", [(o["pcf"], o["const"], o["digits"]) for o in bad])


if __name__ == "__main__" and sys.argv[1] == "verify":
    verify()
