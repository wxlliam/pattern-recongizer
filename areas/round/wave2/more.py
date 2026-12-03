"""Follow-ups: (1) one-sided Fisher-Hartwig family with symbolic exponent; (2) atoms: central-binomial T+-H determinants;
(3) identities between Delannoy / Schroeder determinants and the atoms; (4) wave-1 leads S2-0010."""
import sys, itertools
from families import *
import sympy as sp
r = sp.symbols('r')
def sym_onesided(rexp, sexp, N):
    z = sp.symbols('z')
    ser = sp.series((1 + z) ** rexp * (1 - z) ** (-sexp), z, 0, N).removeO()
    return [sp.expand(ser.coeff(z, k)) for k in range(N)]
if "sym" in sys.argv:
    for nm, (re_, se_) in {"((1+z)/(1-z))^r": (r, r), "(1+z)^r (1-z)^(r-1)": (r, 1 - r), "(1+z)^r": (r, 0), "(1+z)^r (1-z)^(-r-1)": (r, r + 1)}.items():
        a = sym_onesided(re_, se_, 14)
        for eps, c in [(1, 0), (1, 1), (-1, 1), (-1, 2)]:
            outs = []
            for n in (2, 3, 4, 5):
                M = sp.Matrix(n, n, lambda i, j: (a[i - j] if i >= j else 0) + eps * a[i + j + c])
                outs.append(sp.factor(M.det()))
            lin = all(all(sp.degree(f, r) <= 1 for f, e in sp.factor_list(o)[1]) for o in outs)
            print(nm, f"{'+' if eps > 0 else '-'}H{c}", "| all factors linear in r:", lin, "| n=4:", outs[2], flush=True)
if "atoms" in sys.argv:
    NMAX = 60
    b = [Q(v) for v in onesided(F(-1, 2), 0, 1, 1, 2 * NMAX + 6)]      # (-1)^k C(2k,k)/4^k
    cb = [abs(v) for v in b]                                             # C(2k,k)/4^k
    res = []
    for a0 in (1, 3):
        for eps, c in [(1, 0), (1, 1), (-1, 1), (-1, 2)]:
            rr, vals = analyse(f"cbin|a0={a0}|{'+' if eps > 0 else '-'}H{c}", cb, Q(a0), eps, c, 24, NMAX)
            rr["largest_prime_bound_8n+12_holds_to"] = max(n for n in vals if all(vals[k] == 0 or is_smooth(vals[k], 8 * k + 12) for k in range(1, n + 1)))
            rr["digits"] = len(str(vals[NMAX].numerator)) + len(str(vals[NMAX].denominator))
            res.append(rr); print(rr["name"], rr["first"][:4], "| q(n) =", rr.get("fit"), "| holds to", rr.get("fit_holds_to"), "| 8n+12-smooth to", rr["largest_prime_bound_8n+12_holds_to"], "| digits", rr["digits"], flush=True)
    json.dump(res, open("out/atoms.json", "w"), indent=1)
if "ident" in sys.argv:
    N = 16
    D = [Q(v) for v in delannoy(2 * N + 6)]; R = [Q(v) for v in schroeder_poly(1, 2 * N + 6)]
    cb = [Q(F(comb(2 * k, k), 4 ** k)) for k in range(2 * N + 6)]
    FH = [Q(v) for v in onesided(F(1, 2), F(1, 2), 1, 1, 2 * N + 6)]
    T4 = [(1, 0), (1, 1), (-1, 1), (-1, 2)]
    atoms = {}
    for a0 in (1, 3):
        for eps, c in T4: atoms[f"cb{a0}{'+' if eps > 0 else '-'}{c}"] = [F(1)] + [toF(th(cb, Q(a0), eps, c, n)) for n in range(1, N + 2)]
    for eps, c in T4: atoms[f"FH{'+' if eps > 0 else '-'}{c}"] = [F(1)] + [toF(th(FH, Q(2), eps, c, n)) for n in range(1, N + 2)]
    def pow2(v):
        if v == 0: return None
        v = abs(v); n, d = v.numerator, v.denominator
        e = 0
        while n % 2 == 0: n //= 2; e += 1
        while d % 2 == 0: d //= 2; e -= 1
        return e if n == d == 1 else None
    targets = {}
    for nm, a, a0s in [("D", D, [1, 3]), ("R", R, [0])]:
        for a0 in a0s:
            for eps, c in T4: targets[f"{nm}|a0={a0}|{'+' if eps > 0 else '-'}H{c}"] = [toF(th(a, Q(a0), eps, c, n)) for n in range(1, N + 1)]
    for tn, tv in targets.items():
        found = []
        nz = [n for n in range(1, N + 1) if tv[n - 1] != 0]
        for (an, av), (bn, bv) in itertools.product(atoms.items(), atoms.items()):
            for (sa, sbb) in [((lambda n: (n + 1) // 2), (lambda n: n // 2)), ((lambda n: n // 2), (lambda n: (n + 1) // 2)), ((lambda n: (n + 1) // 2), (lambda n: (n + 1) // 2)), ((lambda n: n // 2), (lambda n: n // 2)), ((lambda n: n), (lambda n: 0))]:
                es = []
                for n in nz:
                    den = av[sa(n)] * bv[sbb(n)]
                    e = pow2(tv[n - 1] / den) if den != 0 else None
                    if e is None: break
                    es.append(e)
                else:
                    found.append((an, bn, [sa(n) for n in (1, 2, 3, 4)], [sbb(n) for n in (1, 2, 3, 4)], es[:8]))
        print(tn, "zeros at", [n for n in range(1, 9) if tv[n - 1] == 0], "->", found[:3], flush=True)
if "lead" in sys.argv:
    D = delannoy(200)
    vals = [det(lambda i, j: D[abs(i - j)] + D[i + j + 1] + 2, n) for n in range(1, 41)]
    bad = [(n, fstr(v, 4 * n + 12)[-40:]) for n, v in zip(range(1, 41), vals) if v != 0 and not is_smooth(v, 4 * n + 12)]
    print("S2-0010 lead det[D|i-j| + D(i+j+1) + 2]: first", vals[:6], "non-smooth n:", bad[:3])
