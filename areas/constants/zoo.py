"""The zoo: named constants, each with a function bits -> exact rational bracket (lo, hi)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gmpy2 import mpq
import math
import lib
from lib import fib, luc, lucas_seq, series_bracket, product_bracket, arb_bracket

U = {  # linear-recurrence sequences u(k), k >= 0
    "F": fib, "L": luc,
    "P": lambda k: lucas_seq(2, -1, k)[0], "Q": lambda k: lucas_seq(2, -1, k)[1],
    "U31": lambda k: lucas_seq(3, 1, k)[0], "V31": lambda k: lucas_seq(3, 1, k)[1],
    "U41": lambda k: lucas_seq(4, 1, k)[0], "V41": lambda k: lucas_seq(4, 1, k)[1],
    "U3m1": lambda k: lucas_seq(3, -1, k)[0], "V3m1": lambda k: lucas_seq(3, -1, k)[1],
    "J": lambda k: lucas_seq(1, -2, k)[0],          # Jacobsthal
    "2^": lambda k: 2 ** k, "3^": lambda k: 3 ** k,
    "2^+1": lambda k: 2 ** k + 1, "2^-1": lambda k: 2 ** k - 1, "3^-1": lambda k: 3 ** k - 1,  "3^+1": lambda k: 3 ** k + 1,
}
UDESC = {"F": "Fibonacci F(k) (F(1)=F(2)=1)", "L": "Lucas L(k) (L(0)=2, L(1)=1)", "P": "Pell P(k) (0,1,2,5,12,...)",
         "Q": "Pell-Lucas Q(k) (2,2,6,14,...)", "U31": "U(k) of x^2-3x+1 (0,1,3,8,...)", "V31": "V(k) of x^2-3x+1 (2,3,7,18,...)",
         "U41": "U(k) of x^2-4x+1 (0,1,4,15,...)", "V41": "V(k) of x^2-4x+1 (2,4,14,52,...)",
         "U3m1": "U(k) of x^2-3x-1 (0,1,3,10,33,...)", "V3m1": "V(k) of x^2-3x-1 (2,3,11,36,...)",
         "J": "Jacobsthal J(k) (0,1,1,3,5,11,...)", "2^": "2^k", "3^": "3^k", "2^+1": "2^k+1", "2^-1": "2^k-1", "3^-1": "3^k-1", "3^+1": "3^k+1"}
FIDX = {  # index functions f(n), n >= 0
    "2^n": lambda n: 2 ** n, "3^n": lambda n: 3 ** n, "2^n+1": lambda n: 2 ** n + 1, "2^n-1": lambda n: 2 ** n - 1,
    "3*2^n": lambda n: 3 * 2 ** n, "F(n)": fib, "L(n)": luc, "n!": math.factorial, "n^2": lambda n: n * n,
    "T(n)": lambda n: n * (n + 1) // 2, "n": lambda n: n, "2n+1": lambda n: 2 * n + 1, "2n": lambda n: 2 * n,
}

ZOO = {}   # name -> (description, bracket function)


def add(name, desc, fn):
    assert name not in ZOO, name
    ZOO[name] = (desc, fn)


def _n0(u, f):
    n = 0
    while u(f(n)) <= 1:
        n += 1
    return n


for un, u in U.items():
    for fn_, f in FIDX.items():
        n0 = _n0(u, f)
        if fn_ == "F(n)":
            n0 = max(n0, 2)      # F(1)=F(2): avoid the repeated index
        if fn_ == "n!":
            n0 = max(n0, 1)      # 0! = 1!
        base = f"u={UDESC[un]}, index f(n)={fn_}, n>={n0}"
        add(f"S+[{un}|{fn_}]", f"sum_{{n>={n0}}} 1/u(f(n)); {base}",
            lambda bits, u=u, f=f, n0=n0: series_bracket(lambda n: mpq(1, u(f(n))), bits, n0))
        add(f"S-[{un}|{fn_}]", f"sum_{{n>={n0}}} (-1)^(n-{n0})/u(f(n)); {base}",
            lambda bits, u=u, f=f, n0=n0: series_bracket(lambda n: mpq((-1) ** (n - n0), u(f(n))), bits, n0))
        add(f"P+[{un}|{fn_}]", f"prod_{{n>={n0}}} (1 + 1/u(f(n))); {base}",
            lambda bits, u=u, f=f, n0=n0: product_bracket(lambda n: mpq(1, u(f(n))), bits, n0, 1))
        add(f"P-[{un}|{fn_}]", f"prod_{{n>={n0}}} (1 - 1/u(f(n))); {base}",
            lambda bits, u=u, f=f, n0=n0: product_bracket(lambda n: mpq(1, u(f(n))), bits, n0, -1))


def _quad_orbit(x0, a, b):
    cache = [x0]
    def x(n):
        while len(cache) <= n:
            y = cache[-1]
            cache.append(y * y + a * y + b)
        return cache[n]
    return x


for x0 in (2, 3, 4, 5):
    for a in (-2, -1, 0, 1, 2):
        for b in (-2, -1, 0, 1, 2):
            x1 = x0 * x0 + a * x0 + b
            if x1 <= x0 + 1 or (a == 0 and b == 0):
                continue
            base = f"x(0)={x0}, x(n+1)=x(n)^2+({a})x(n)+({b})"
            add(f"QS+[{x0},{a},{b}]", f"sum_{{n>=0}} 1/x(n); {base}",
                lambda bits, x0=x0, a=a, b=b: (lambda x: series_bracket(lambda n: mpq(1, x(n)), bits, 0))(_quad_orbit(x0, a, b)))
            add(f"QS-[{x0},{a},{b}]", f"sum_{{n>=0}} (-1)^n/x(n); {base}",
                lambda bits, x0=x0, a=a, b=b: (lambda x: series_bracket(lambda n: mpq((-1) ** n, x(n)), bits, 0))(_quad_orbit(x0, a, b)))
            add(f"QP+[{x0},{a},{b}]", f"prod_{{n>=0}} (1+1/x(n)); {base}",
                lambda bits, x0=x0, a=a, b=b: (lambda x: product_bracket(lambda n: mpq(1, x(n)), bits, 0, 1))(_quad_orbit(x0, a, b)))
            add(f"QP-[{x0},{a},{b}]", f"prod_{{n>=0}} (1-1/x(n)); {base}",
                lambda bits, x0=x0, a=a, b=b: (lambda x: product_bracket(lambda n: mpq(1, x(n)), bits, 0, -1))(_quad_orbit(x0, a, b)))

# ---- classical constants through arb balls (rigorous)
def A(name, desc, fn):
    add(name, desc, lambda bits, fn=fn: arb_bracket(fn, bits))

for p, q in [(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (2, 1), (2, 3), (2, 5), (2, 7), (3, 1), (3, 2), (3, 4), (4, 1), (4, 3), (5, 1), (3, 5), (5, 2)]:
    A(f"exp({p}/{q})", f"e^({p}/{q})", lambda f, p=p, q=q: (f.arb(p) / q).exp())
for k in range(1, 8):
    A(f"tanh(1/{k})", f"tanh(1/{k})", lambda f, k=k: (f.arb(1) / k).tanh())
    A(f"tan(1/{k})", f"tan(1/{k})", lambda f, k=k: (f.arb(1) / k).tan())
    A(f"sinh(1/{k})", f"sinh(1/{k})", lambda f, k=k: (f.arb(1) / k).sinh())
    A(f"cosh(1/{k})", f"cosh(1/{k})", lambda f, k=k: (f.arb(1) / k).cosh())
    A(f"sin(1/{k})", f"sin(1/{k})", lambda f, k=k: (f.arb(1) / k).sin())
    A(f"cos(1/{k})", f"cos(1/{k})", lambda f, k=k: (f.arb(1) / k).cos())
    A(f"I0(2/{k})", f"BesselI(0, 2/{k}) = sum 1/(k^(2n) n!^2)", lambda f, k=k: f.arb(2 / f.arb(k)).bessel_i(0))
    A(f"I1(2/{k})", f"BesselI(1, 2/{k})", lambda f, k=k: f.arb(2 / f.arb(k)).bessel_i(1))
    A(f"J0(2/{k})", f"BesselJ(0, 2/{k})", lambda f, k=k: f.arb(2 / f.arb(k)).bessel_j(0))
    A(f"J1(2/{k})", f"BesselJ(1, 2/{k})", lambda f, k=k: f.arb(2 / f.arb(k)).bessel_j(1))
    A(f"I1/I0(2/{k})", f"BesselI(1,2/{k})/BesselI(0,2/{k})", lambda f, k=k: f.arb(2 / f.arb(k)).bessel_i(1) / f.arb(2 / f.arb(k)).bessel_i(0))
    A(f"I2/I1(2/{k})", f"BesselI(2,2/{k})/BesselI(1,2/{k})", lambda f, k=k: f.arb(2 / f.arb(k)).bessel_i(2) / f.arb(2 / f.arb(k)).bessel_i(1))
    A(f"J1/J0(2/{k})", f"BesselJ(1,2/{k})/BesselJ(0,2/{k})", lambda f, k=k: f.arb(2 / f.arb(k)).bessel_j(1) / f.arb(2 / f.arb(k)).bessel_j(0))
    A(f"I0(1/{k})", f"BesselI(0, 1/{k})", lambda f, k=k: f.arb(1 / f.arb(k)).bessel_i(0))
    A(f"I1/I0(1/{k})", f"BesselI(1,1/{k})/BesselI(0,1/{k})", lambda f, k=k: f.arb(1 / f.arb(k)).bessel_i(1) / f.arb(1 / f.arb(k)).bessel_i(0))
    A(f"erf(1/{k})", f"erf(1/{k})", lambda f, k=k: (f.arb(1) / k).erf())
    A(f"sqrtpi_erfi(1/{k})", f"sqrt(pi) erfi(1/{k}) / 2 = sum (1/{k})^(2n+1)/(n!(2n+1))", lambda f, k=k: (f.arb(1) / k).erfi() * f.arb.const_sqrt_pi() / 2)
    A(f"Ei-ish(1/{k})", f"sum_{{n>=1}} 1/(n n! {k}^n) = Ei(1/{k}) - gamma - log(1/{k})", lambda f, k=k: (f.arb(1) / k).ei() - f.arb.const_euler() - (f.arb(1) / k).log())
    A(f"0F1(;1/2;1/{k})", f"cosh(2/sqrt({k})) = 0F1(;1/2;1/{k})", lambda f, k=k: (2 / f.arb(k).sqrt()).cosh())
    A(f"0F1(;1/3;1/{k})", f"0F1(;1/3;1/{k})", lambda f, k=k: (f.arb(1) / k).hypgeom_0f1(f.arb(1) / 3))
    A(f"0F1(;2/3;1/{k})", f"0F1(;2/3;1/{k})", lambda f, k=k: (f.arb(1) / k).hypgeom_0f1(f.arb(2) / 3))
    A(f"0F1r(1/3;1/{k})", f"0F1(;4/3;1/{k})/0F1(;1/3;1/{k})", lambda f, k=k: (f.arb(1) / k).hypgeom_0f1(f.arb(4) / 3) / (f.arb(1) / k).hypgeom_0f1(f.arb(1) / 3))
    A(f"0F1r(1/4;1/{k})", f"0F1(;5/4;1/{k})/0F1(;1/4;1/{k})", lambda f, k=k: (f.arb(1) / k).hypgeom_0f1(f.arb(5) / 4) / (f.arb(1) / k).hypgeom_0f1(f.arb(1) / 4))
    A(f"1F1(1;1/2;1/{k})", f"1F1(1;1/2;1/{k})", lambda f, k=k: (f.arb(1) / k).hypgeom_1f1(1, f.arb(1) / 2))
    A(f"1F1(1;3/2;1/{k})", f"1F1(1;3/2;1/{k})", lambda f, k=k: (f.arb(1) / k).hypgeom_1f1(1, f.arb(3) / 2))
    A(f"1F1(1;1/3;1/{k})", f"1F1(1;1/3;1/{k})", lambda f, k=k: (f.arb(1) / k).hypgeom_1f1(1, f.arb(1) / 3))
for (a, b, c, d) in [(1, 1, 1, -1), (1, 0, 0, 2), (2, 1, 1, 1), (1, 2, 2, 1), (3, 1, 1, 2), (1, 1, 0, 3), (2, 0, 0, 3), (1, -1, 1, 1)]:
    A(f"mob_e({a},{b},{c},{d})", f"({a}e+{b})/({c}e+{d})", lambda f, a=a, b=b, c=c, d=d: (a * f.arb(1).exp() + b) / (c * f.arb(1).exp() + d))
A("e^2", "e^2", lambda f: f.arb(2).exp())
A("pi", "pi", lambda f: f.arb.pi())
A("pi^2", "pi^2", lambda f: f.arb.pi() ** 2)
A("log2", "log 2", lambda f: f.arb(2).log())
A("zeta3", "zeta(3)", lambda f: f.arb(3).zeta())
A("catalan", "Catalan's constant", lambda f: f.arb.const_catalan())
A("gamma", "Euler's gamma", lambda f: f.arb.const_euler())
A("e^pi", "e^pi", lambda f: f.arb.pi().exp())
for n in (2, 3, 5, 7):
    A(f"cbrt({n})", f"{n}^(1/3)", lambda f, n=n: f.arb(n).root(3))
    A(f"sqrt({n})", f"sqrt({n})", lambda f, n=n: f.arb(n).sqrt())
    A(f"log({n})", f"log({n})", lambda f, n=n: f.arb(n).log())
for k in range(2, 8):
    A(f"sum1/(n!^2 choose)[{k}]", f"sum_{{n>=0}} 1/(n!)^{k}", lambda f, k=k: sum((1 / f.arb(n).fac() ** k for n in range(0, 2500 // k + 400)), f.arb(0)) + f.arb(0, 1) / f.arb(2500 // k + 399).fac() ** k)

if __name__ == "__main__":
    print(len(ZOO))
