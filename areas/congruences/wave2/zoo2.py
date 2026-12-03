"""Wave-2 zoo for the valuation hunt (strategy S5-congruences, wave 2).

Builds the spec for seqgen.c, runs it, and loads residues modulo 2^64, 3^39, 5^27, 7^22.

    .venv/bin/python areas/congruences/wave2/zoo2.py 2047        # builds data/zoo_2047.bin (about 2-4 CPU-minutes)

names()            -> list of (name, desc) for base sequences (each has 5 variants)
load(N)            -> dict p -> numpy uint64 array [n_base, 5, N+1] of least residues mod MOD[p]
exact_small(name, n) -> exact integer by an independent, slow Python implementation (for calibration)
"""
from __future__ import annotations

import itertools
import subprocess
import sys
from math import comb, factorial
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
PRIMES = (2, 3, 5, 7)
KCAP = {2: 64, 3: 39, 5: 27, 7: 22}
MOD = {p: p ** KCAP[p] for p in PRIMES}
FNAMES = ["C(n,k)", "C(n+k,k)", "C(2k,k)", "C(2n-2k,n-k)", "C(n,2k)", "Cat(k)", "C(n+k,2k)", "C(n,3k)(3k)!/k!^3"]
VARIANTS = ["base", "psum", "altpsum", "binom", "invbinom"]
VARDESC = ["a(n)", "sum_{k<=n} a(k)", "sum_{k<=n} (-1)^k a(k)", "sum_k C(n,k) a(k)", "sum_k (-1)^(n-k) C(n,k) a(k)"]
TRI = ["binomial C(n,k)", "Eulerian A(n,k), k=0..n-1", "Stirling2 S(n,k)", "unsigned Stirling1 c(n,k)",
       "Delannoy antidiagonal D(n-k,k)", "Gaussian binomial [n,k]_2", "Gaussian binomial [n,k]_3",
       "Narayana N(n,k), k=1..n", "trinomial [x^k](1+x+x^2)^n, k=0..2n", "ballot C(n+k,k)-C(n+k,k-1), k=0..n",
       "unsigned Lah L(n,k)"]


def specs():
    """Return list of (name, desc, specline)."""
    out = []
    xs = (1, -1, 2, -2, 3, -3, 4)
    for size in range(1, 5):
        for ms in itertools.combinations_with_replacement(range(5), size):
            e = [ms.count(t) for t in range(8)]
            if e[0] + e[1] + e[3] + e[4] == 0:
                continue            # only C(2k,k)^c x^k: a plain partial sum, no n in the summand
            for x in xs:
                nm = "B[" + ",".join(map(str, e[:5])) + f";{x}]"
                d = "sum_{k=0}^n (%d)^k %s" % (x, " ".join(f"{FNAMES[t]}^{e[t]}" for t in range(5) if e[t]))
                out.append((nm, d, f"S {x} 0 1 " + " ".join(map(str, e))))
    extra = [
        ("motzkin", "Motzkin A001006: sum_k C(n,2k) Cat(k)", 1, 0, 1, [0, 0, 0, 0, 1, 1, 0, 0]),
        ("schroeder", "large Schroeder A006318: sum_k C(n+k,2k) Cat(k)", 1, 0, 1, [0, 0, 0, 0, 0, 1, 1, 0]),
        ("catalan", "Catalan A000108 as sum_k C(n,k)... = sum_k (-1)^(n-k)... here: sum_k Cat(k) C(n,k) = A007317(n+1)", 1, 0, 1, [1, 0, 0, 0, 0, 1, 0, 0]),
        ("cat2bin", "sum_k C(n,k)^2 Cat(k)", 1, 0, 1, [2, 0, 0, 0, 0, 1, 0, 0]),
        ("catconv", "sum_k Cat(k) C(2n-2k,n-k)", 1, 0, 1, [0, 0, 0, 1, 0, 1, 0, 0]),
        ("catcat", "sum_k Cat(k)^2 C(n,2k)", 1, 0, 1, [0, 0, 0, 0, 1, 2, 0, 0]),
        ("catsq_bin", "sum_k Cat(k)^2 C(n,k)", 1, 0, 1, [1, 0, 0, 0, 0, 2, 0, 0]),
        ("AZ", "Almkvist-Zudilin A125143 up to sign: sum_k (-1)^k 3^(n-3k) C(n,3k) C(n+k,k) (3k)!/k!^3", -3, 1, -3, [0, 1, 0, 0, 0, 0, 0, 1]),
        ("zagierB", "Zagier B, A006077-type: sum_k (-1)^k 3^(n-3k) C(n,3k) (3k)!/k!^3", -3, 1, -3, [0, 0, 0, 0, 0, 0, 0, 1]),
        ("CLF", "Catalan-Larcombe-French A053175: sum_k C(n,2k) C(2k,k)^2 4^(n-2k)", 4, 1, -2, [0, 0, 2, 0, 1, 0, 0, 0]),
        ("trinomial", "central trinomial A002426: sum_k C(n,2k) C(2k,k)", 1, 0, 1, [0, 0, 1, 0, 1, 0, 0, 0]),
        ("delannoy6", "central Delannoy A001850 as sum_k C(n+k,2k) C(2k,k)", 1, 0, 1, [0, 0, 1, 0, 0, 0, 1, 0]),
        ("tri2", "sum_k C(n,2k) C(2k,k) 2^(n-2k) = A000984-type [x^n](1+2x+x^2)^n", 2, 1, -2, [0, 0, 1, 0, 1, 0, 0, 0]),
        ("tri3", "[x^n](1+3x+x^2)^n = sum_k C(n,2k) C(2k,k) 3^(n-2k) (A026375)", 3, 1, -2, [0, 0, 1, 0, 1, 0, 0, 0]),
        ("tri3b", "[x^n](1+x+3x^2)^n-type: sum_k C(n,2k) C(2k,k) 3^k", 3, 0, 1, [0, 0, 1, 0, 1, 0, 0, 0]),
        ("tri2b", "[x^n](1+x+2x^2)^n: sum_k C(n,2k) C(2k,k) 2^k", 2, 0, 1, [0, 0, 1, 0, 1, 0, 0, 0]),
        ("trim1", "[x^n](1+x-x^2)^n: sum_k C(n,2k) C(2k,k) (-1)^k", -1, 0, 1, [0, 0, 1, 0, 1, 0, 0, 0]),
        ("motz2", "sum_k C(n,2k) Cat(k) 2^(n-2k) = Catalan(n+1)", 2, 1, -2, [0, 0, 0, 0, 1, 1, 0, 0]),
        ("motz3", "sum_k C(n,2k) Cat(k) 3^(n-2k) (A002212)", 3, 1, -2, [0, 0, 0, 0, 1, 1, 0, 0]),
        ("schr2", "sum_k C(n+k,2k) Cat(k) 2^k (A047891)", 2, 0, 1, [0, 0, 0, 0, 0, 1, 1, 0]),
        ("schrm1", "sum_k C(n+k,2k) Cat(k) (-1)^k", -1, 0, 1, [0, 0, 0, 0, 0, 1, 1, 0]),
        ("nk2k_sq", "sum_k C(n+k,2k)^2", 1, 0, 1, [0, 0, 0, 0, 0, 0, 2, 0]),
        ("nk2k_cb", "sum_k C(n+k,2k)^3", 1, 0, 1, [0, 0, 0, 0, 0, 0, 3, 0]),
        ("nk2k_sq_alt", "sum_k (-1)^k C(n+k,2k)^2", -1, 0, 1, [0, 0, 0, 0, 0, 0, 2, 0]),
        ("multi3", "sum_k C(n,3k) (3k)!/k!^3 (A002426-like, [x^n] of (1+x+..)?)", 1, 0, 1, [0, 0, 0, 0, 0, 0, 0, 1]),
    ]
    for nm, d, x, wa, wb, e in extra:
        out.append((nm, d, f"S {x} {wa} {wb} " + " ".join(map(str, e))))
    for tid, tn in enumerate(TRI):
        for j in range(1, 9):
            for alt in (0, 1):
                if tid == 0 and j <= 4:
                    continue        # already in the B grid
                if tid == 0 and alt and j % 2:
                    continue        # zero by symmetry
                out.append((f"T{tid}^{j}{'a' if alt else ''}",
                            f"sum_k {'(-1)^k ' if alt else ''}T(n,k)^{j}, T = {tn}", f"T {tid} {j} {alt}"))
    return out


def names():
    return [(n, d) for n, d, _ in specs()]


def binpath(N, tag="zoo"):
    return DATA / f"{tag}_{N}.bin"


def run(N, tag="zoo", sp=None, mask=15):
    sp = sp or specs()
    DATA.mkdir(exist_ok=True)
    exe = DATA / "seqgen"
    if not exe.exists() or exe.stat().st_mtime < (HERE / "seqgen.c").stat().st_mtime:
        subprocess.check_call(["gcc", "-O2", "-march=native", "-o", str(exe), str(HERE / "seqgen.c")])
    specfile = DATA / f"{tag}_{N}.spec"
    specfile.write_text("\n".join(s for _, _, s in sp) + "\n")
    subprocess.check_call([str(exe), str(specfile), str(N), str(binpath(N, tag)), str(mask)])


def load(N, tag="zoo", nbase=None, mask=15):
    nbase = nbase or len(specs())
    raw = np.fromfile(binpath(N, tag), dtype=np.uint64)
    ps = [p for i, p in enumerate(PRIMES) if (mask >> i) & 1]
    raw = raw.reshape(len(ps), nbase, 5, N + 1)
    return {p: raw[i] for i, p in enumerate(ps)}


# ---------------------------------------------------------------- slow exact reference (independent of seqgen.c)
def _cat(k):
    return comb(2 * k, k) // (k + 1)


def _F(t, n, k):
    if t == 0: return comb(n, k)
    if t == 1: return comb(n + k, k)
    if t == 2: return comb(2 * k, k)
    if t == 3: return comb(2 * n - 2 * k, n - k)
    if t == 4: return comb(n, 2 * k)
    if t == 5: return _cat(k)
    if t == 6: return comb(n + k, 2 * k)
    if t == 7: return comb(n, 3 * k) * factorial(3 * k) // factorial(k) ** 3 if 3 * k <= n else 0


def _tri_row(tid, n):
    from sympy.functions.combinatorial.numbers import stirling
    if tid == 0: return [comb(n, k) for k in range(n + 1)]
    if tid == 1:
        if n == 0: return [1]
        return [sum((-1) ** j * comb(n + 1, j) * (k + 1 - j) ** n for j in range(k + 2)) for k in range(n)]
    if tid == 2: return [int(stirling(n, k, kind=2)) for k in range(n + 1)]
    if tid == 3: return [int(stirling(n, k, kind=1)) for k in range(n + 1)]
    if tid == 4:
        D = lambda i, j: sum(comb(i, d) * comb(j, d) * 2 ** d for d in range(min(i, j) + 1))
        return [D(n - k, k) for k in range(n + 1)]
    if tid in (5, 6):
        q = 2 if tid == 5 else 3
        def g(n, k):
            num = den = 1
            for i in range(k):
                num *= q ** (n - i) - 1; den *= q ** (i + 1) - 1
            return num // den
        return [g(n, k) for k in range(n + 1)]
    if tid == 7:
        if n == 0: return [1]
        return [0] + [comb(n, k) * comb(n, k - 1) // n for k in range(1, n + 1)]
    if tid == 8:
        row = [1]
        for _ in range(n):
            new = [0] * (len(row) + 2)
            for i, v in enumerate(row):
                new[i] += v; new[i + 1] += v; new[i + 2] += v
            row = new
        return row
    if tid == 9: return [comb(n + k, k) - (comb(n + k, k - 1) if k else 0) for k in range(n + 1)]
    if tid == 10:
        if n == 0: return [1]
        return [0] + [comb(n - 1, k - 1) * factorial(n) // factorial(k) for k in range(1, n + 1)]


def exact_base(spec, n):
    parts = spec.split()
    if parts[0] == "S":
        x, wa, wb = int(parts[1]), int(parts[2]), int(parts[3])
        e = list(map(int, parts[4:]))
        s = 0
        for k in range(n + 1):
            ex = wa * n + wb * k
            if ex < 0:
                break
            t = x ** ex
            for i, m in enumerate(e):
                if m:
                    t *= _F(i, n, k) ** m
            s += t
        return s
    tid, j, alt = int(parts[1]), int(parts[2]), int(parts[3])
    return sum(((-1) ** k if alt else 1) * v ** j for k, v in enumerate(_tri_row(tid, n)))


def exact_variant(spec, var, n):
    a = [exact_base(spec, k) for k in range(n + 1)]
    if var == 0: return a[n]
    if var == 1: return sum(a)
    if var == 2: return sum((-1) ** k * v for k, v in enumerate(a))
    if var == 3: return sum(comb(n, k) * v for k, v in enumerate(a))
    return sum((-1) ** (n - k) * comb(n, k) * v for k, v in enumerate(a))


def calibrate(N, tag="zoo", sp=None, ns=(0, 1, 2, 3, 5, 8, 13, 21, 30)):
    """Compare seqgen output with the slow exact implementation on a few n for every base and variant."""
    sp = sp or specs()
    R = load(N, tag, len(sp))
    bad = 0
    for i, (nm, d, s) in enumerate(sp):
        for n in ns:
            if n > N:
                continue
            for var in range(5):
                ex = exact_variant(s, var, n)
                for p in PRIMES:
                    if int(R[p][i, var, n]) != ex % MOD[p]:
                        bad += 1
                        if bad < 20:
                            print("MISMATCH", nm, VARIANTS[var], n, p)
    print("calibration: %d base sequences x 5 variants x %d n x 4 moduli, mismatches: %d" % (len(sp), len(ns), bad))
    return bad


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parents[2]))
    from hunter import budget
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 2047
    sp = specs()
    print(len(sp), "base sequences,", 5 * len(sp), "with variants")
    with budget("S5-congruences", f"wave2 zoo: seqgen residues mod 2^64,3^39,5^27,7^22 to n={N}"):
        run(N)
    if "--cal" in sys.argv:
        calibrate(N)
