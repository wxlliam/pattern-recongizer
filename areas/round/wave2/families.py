"""The 'quarter-Jacobi' cluster: Toeplitz+-Hankel determinants TH(a; a0; eps, c)_n = det[a(|i-j|) + eps*a(i+j+c)]_{0<=i,j<n}
with a(0) := a0 (in both parts), for a = Delannoy D_k, large Schroeder r_k, Legendre P_k(0), and the Fisher-Hartwig coefficients
[z^k] sqrt((1+z)/(1-z)).  Fits q(n) = v(n+2) v(n) / v(n+1)^2 as a rational function of n (split by parity of n if needed) on
n <= NFIT and verifies it up to NMAX.   Usage: families.py [NFIT=24] [NMAX=60]"""
import sys, json
from w2lib import *
from pools import *
import sympy as sp
import flint
fq = flint.fmpq
def Q(v):
    v = F(v); return fq(v.numerator, v.denominator)
def th(a, a0, eps, c, n):
    a = list(a); a[0] = a0
    return flint.fmpq_mat(n, n, [a[abs(i - j)] + eps * a[i + j + c] for i in range(n) for j in range(n)]).det()
def toF(v): return F(int(v.p), int(v.q))
nn = sp.symbols('n')
def ratfit(pts, maxdeg=4, spare=3):
    """pts = [(n, value)], fit value = p(n)/q(n); needs 2*deg+2+spare points; returns factored sympy expr or None."""
    for dg in range(0, maxdeg + 1):
        if len(pts) < 2 * dg + 2 + spare: return None
        M = sp.Matrix([[sp.Integer(m) ** e for e in range(dg + 1)] + [-sp.Rational(v.numerator, v.denominator) * sp.Integer(m) ** e for e in range(dg + 1)] for m, v in pts])
        ns = M.nullspace()
        if ns:
            v = ns[0]
            return sp.factor(sum(v[e] * nn ** e for e in range(dg + 1)) / sum(v[dg + 1 + e] * nn ** e for e in range(dg + 1)))
    return None
def cluster(N):
    D = [Q(v) for v in delannoy(N)]; R = [Q(v) for v in schroeder_poly(1, N)]
    P0 = [Q(v) for v in gegenbauer(F(1, 2), 0, N)]; FH = [Q(v) for v in onesided(F(1, 2), F(1, 2), 1, 1, N)]
    zR = [Q(2)] + R[:-1]
    out = []
    for nm, a, a0s in [("D", D, [1, 3]), ("R", R, [0]), ("P0", P0, [1, 3]), ("FH", FH, [2])]:
        for a0 in a0s:
            for eps, c in [(1, 0), (1, 1), (-1, 1), (-1, 2)]:
                out.append((f"{nm}|a0={a0}|{'+' if eps > 0 else '-'}H{c}", a, Q(a0), eps, c))
    return out
def analyse(name, a, a0, eps, c, NFIT, NMAX):
    vals = {n: toF(th(a, a0, eps, c, n)) for n in range(1, NMAX + 1)}
    zeros = [n for n in vals if vals[n] == 0]
    res = {"name": name, "first": [str(vals[n]) for n in range(1, 9)], "zeros": zeros[:6]}
    if zeros:
        par = 1 - zeros[0] % 2
        if any(n % 2 != zeros[0] % 2 for n in zeros) or any(vals[n] == 0 for n in vals if n % 2 == par): res["fit"] = "irregular zeros"; return res, vals
        sub = [(m, vals[2 * m + par]) for m in range(1 - par, (NMAX - par) // 2 + 1) if 2 * m + par in vals]
        res["sub"] = f"v(2m+{par}), zero for the other parity"
    else:
        sub = [(n, vals[n]) for n in range(1, NMAX + 1)]
    qq = [(sub[k][0], sub[k + 2][1] * sub[k][1] / sub[k + 1][1] ** 2) for k in range(len(sub) - 2)]
    fitpts = [p for p in qq if p[0] <= (NFIT if not zeros else NFIT // 2)]
    f = ratfit(fitpts)
    if f is not None:
        ok = all(sp.Rational(v.numerator, v.denominator) == f.subs(nn, m) for m, v in qq)
        res["fit"] = str(f); res["fit_holds_to"] = sub[-1][0] if ok else "FAILS"; res["parity_split"] = False
    else:
        fs = []
        for par in (0, 1):
            g = ratfit([p for p in fitpts if p[0] % 2 == par])
            fs.append(g)
        if all(g is not None for g in fs):
            ok = all(sp.Rational(v.numerator, v.denominator) == fs[m % 2].subs(nn, m) for m, v in qq)
            res["fit"] = {"n even": str(fs[0]), "n odd": str(fs[1])}; res["fit_holds_to"] = sub[-1][0] if ok else "FAILS"; res["parity_split"] = True
        else: res["fit"] = None
    res["smooth_to"] = max(n for n in vals if all(vals[k] == 0 or is_smooth(vals[k], 4 * k + 12) for k in range(1, n + 1)))
    return res, vals
if __name__ == "__main__":
    NFIT = int(sys.argv[1]) if len(sys.argv) > 1 else 24; NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    from hunter import budget
    with budget("S2-round", f"wave2 families.py: fit + holdout of the quarter-Jacobi T+-H cluster to n={NMAX}") as b:
        allres = []
        for (name, a, a0, eps, c) in cluster(2 * NMAX + 6):
            res, vals = analyse(name, a, a0, eps, c, NFIT, NMAX)
            res["digits_at_NMAX"] = len(str(abs(vals[NMAX].numerator))) + len(str(vals[NMAX].denominator))
            allres.append(res)
            print(name, "| first:", res["first"][:5], "| zeros", res["zeros"][:3], "| q(n) =", res.get("fit"), "| holds to", res.get("fit_holds_to"), "| smooth to", res["smooth_to"], "| digits", res["digits_at_NMAX"], flush=True)
        json.dump(allres, open("out/families.json", "w"), indent=1)
        b["raw_hypotheses"] = len(allres)
