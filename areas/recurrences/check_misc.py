"""Reproduce the evidence of the smaller S4 candidates.  Usage: python check_misc.py <name> [N]
names: quasilinear rowland2 rowland_shift golden jfamily pow2 deaths gcdkills markov laurent4"""
import sys
from math import gcd, isqrt
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.set_int_max_str_digits(0)

def isprime(n):
    if n < 2: return False
    d = 2
    while d * d <= n:
        if n % d == 0: return False
        d += 1
    return True

def rowland(k, N):
    a = [0, k]
    for n in range(2, N + 1): a.append(a[-1] + gcd(n, a[-1]))
    return a

def main():
    name = sys.argv[1]
    N = int(sys.argv[2]) if len(sys.argv) > 2 else None
    if name in ("quasilinear", "golden", "jfamily", "pow2", "deaths"):
        import numpy as np
        from nd import seq
    if name == "quasilinear":                      # S4-0004
        a, d = seq(N or 10**6, 0, [(0, 3), (3, 3)], [1, 1, 1, 1])
        print(a[:24].tolist(), "death", d, "a(n+6)=a(n)+3 for all n:", bool((a[6:] - a[:-6] == 3).all()))
    elif name == "rowland2":                       # S4-0007
        N = N or 2 * 10**6
        a = [0, 1, 6]
        for n in range(3, N + 1): a.append(a[n - 1] + gcd(n, a[n - 2]))
        R = rowland(7, N // 2)
        bad = [m for m in range(3, N // 2) if a[2 * m] != R[m] + m + 1 or a[2 * m + 1] != R[m] + m + 2]
        print("a(1..20) =", a[1:21]); print("R(1..12) =", R[1:13]); print(f"a(2m)=R(m)+m+1, a(2m+1)=R(m)+m+2 for 3<=m<{N//2}: failures {bad[:5]}")
    elif name == "rowland_shift":                  # S4-0008
        N = N or 10**5
        ok = True
        for k in range(1, 13):
            for c in (1, 2, 3):
                R = rowland(k - 2 * c, N) if k - 2 * c >= 1 else None
                a = [0, k]
                for n in range(2, N + 1): a.append(a[-1] + gcd(n, a[-1]) + c)
                if R: ok &= all(a[n] == R[n] + c * (n + 1) for n in range(1, N + 1))
                b = [0, k]
                for n in range(2, N + 1): b.append(b[-1] + gcd(n, b[-1] + c))
                R2 = rowland(k + c, N); ok &= all(b[n] == R2[n] - c for n in range(1, N + 1))
        for j in range(1, 40): ok &= rowland(2 * j, 2000)[2:] == rowland(2 * j + 1, 2000)[2:]
        print("all three substitutions verified:", ok)
    elif name == "golden":                         # S4-0012
        N = N or 10**7
        a, d = seq(N, 1, [(0, 2), (1, 1)], [1, 1]); n = np.arange(1, N + 1, dtype=np.int64); m = n - a
        print(a[:20].tolist(), "death", d, "a(n) = n - floor(n/phi) for n <=", N, ":", bool((((2*m+n)**2 <= 5*n*n) & (5*n*n < (2*m+n+2)**2)).all()))
    elif name == "jfamily":                        # S4-0013, S4-0014
        N = N or 10**7
        for j in range(1, 8):
            a, d = seq(N, 0, [(0, j), (j, j + 1)], [1] * (j + 1))
            slow = bool(np.isin(np.diff(a), [0, 1]).all())
            fr = np.bincount(a)[1:-1]; v = np.arange(1, len(fr) + 1); big = v > 3 * (j + 1)
            mult = (v % (j + 1) == 0)
            m = v // (j + 1); v2 = np.zeros_like(m)
            mm = m.copy()
            for _ in range(40):
                e = (mm % 2 == 0) & (mm > 0); v2 += e; mm = np.where(e, mm // 2, mm)
            pred = np.where(mult, j + 1 + v2, 1)
            print(f"j={j}: defined to {len(a)} (death {d}), slow {slow}, frequency law holds for 3(j+1) < v < {len(fr)+1}: {bool((fr[big] == pred[big]).all())};"
                  f" a(2^k), k=0..23: {[int(a[2**k-1]) for k in range(24) if 2**k <= len(a)]}")
    elif name == "pow2":                           # S4-0015, S4-0016
        N = N or 10**7
        for terms, ic in (([(1, 2), (3, 4)], [1, 2, 2, 3]), ([(0, 2), (2, 4)], [1, 1, 1, 1])):
            a, d = seq(N, 0, terms, ic)
            print(terms, ic, "death", d, "slow", bool(np.isin(np.diff(a), [0, 1]).all()), "a(2^k):", [int(a[2**k-1]) for k in range(24) if 2**k <= len(a)])
    elif name == "deaths":                         # S4-0017..19
        for terms, ic in (([(1, 1), (1, 2), (2, 1)], [1, 1, 2, 2]), ([(0, 1), (1, 4)], [1, 1, 2, 3]), ([(0, 2), (2, 3)], [1, 1, 2, 2])):
            a, d = seq(10**6, 0, terms, ic)
            print("a(n) = sum a(n-s-a(n-p)) over (s,p) in", terms, "start", ic, ": first undefined n =", d, "; a(n-p) there:", [int(a[d - p - 1]) for s, p in terms], "; first terms", a[:20].tolist())
    elif name == "gcdkills":                       # S4-0026, S4-0027
        for label, f, k, lim in (("gcd(n^2, a)", lambda n: n * n, 9, 20000), ("gcd(2n-1, a)", lambda n: 2 * n - 1, 10, 23000), ("gcd(n^3+2, a)", lambda n: n**3 + 2, 4, 215000)):
            x, steps = k, []
            for n in range(2, lim + 1):
                g = gcd(f(n), x); x += g
                if g != 1: steps.append((n, g))
            i = next(i for i, (n, g) in enumerate(steps) if not isprime(g))
            print(f"a(1)={k}, a(n)=a(n-1)+{label}: {i} prime non-1 steps, then step {steps[i][1]} at n = {steps[i][0]}; last steps before: {steps[max(0,i-5):i+1]}")
    elif name == "markov":                         # S4-0036
        from division import direct_first_fail
        f, x = direct_first_fail(3, lambda u, v: u * u + v * v + 3, [1, 1, 2], 40); print("first non-integer index", f, x)
        for c in range(-3, 6):
            f, x = direct_first_fail(3, lambda u, v, c=c: u * u + v * v + c, [1, 1, 1], 24, maxbits=10**6); print("c", c, "start 1,1,1: first failure", f, "terms", x[:8])
    elif name == "laurent4":                       # S4-0037..39
        from division import direct_first_fail
        for c in range(-4, 9):
            row = []
            for ic in ((1, 1, 1, 1), (1, 1, 1, 2), (2, 1, 1, 1), (1, 1, 2, 1), (1, 2, 1, 1)):
                f, x = direct_first_fail(4, lambda u, v, w, c=c: u * v + v * w + c, list(ic), 40, maxbits=60000); row.append(f)
            print("c =", c, "first failure for starts 1111, 1112, 2111, 1121, 1211:", row)
        for c, ic in ((0, (1, 1, 2, 2)), (0, (1, 1, 3, 3)), (8, (3, 2, 1, 2))):
            f, x = direct_first_fail(4, lambda u, v, w, c=c: u * v + v * w + c, list(ic), 64, maxbits=3 * 10**6)
            print(f"c={c}, start {ic}: integers x(4)..x({f-1}), x({f}) is not an integer; x({f-1}) has {len(str(x[-1]))} decimal digits; first terms {x[:10]}")
    else:
        print(__doc__)

if __name__ == "__main__":
    main()
