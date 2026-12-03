"""Attack 1a: exact big-integer values straight from the definition, small n.

a(n) = sum_{k=0}^n (-1)^k C(n,k)^2 C(2k,k)
Checks a(n) == (-1)^{s_2(n)} (mod 16); looks at what happens mod 32, 64;
finds a P-recursive recurrence by linear algebra over Q (fit, then verified on
further terms -- NOT a proof of the recurrence; it is only used as a generator
and is cross-checked against the definition and against a second method).
"""
import sys
from fractions import Fraction
from gmpy2 import mpz, bincoef

N = int(sys.argv[1]) if len(sys.argv) > 1 else 3000


def a_def(n):
    s = mpz(0)
    for k in range(n + 1):
        t = bincoef(n, k) ** 2 * bincoef(2 * k, k)
        s += -t if k & 1 else t
    return s


def tm(n):
    return -1 if bin(n).count("1") & 1 else 1


A = [a_def(n) for n in range(N + 1)]
print("a(0..12) =", [int(x) for x in A[:13]])

bad16 = [n for n in range(N + 1) if (A[n] - tm(n)) % 16]
print(f"mod 16 Thue-Morse law, n<={N}: violations = {bad16[:10]} (count {len(bad16)})")
for m in (32, 64):
    bad = [n for n in range(N + 1) if (A[n] - tm(n)) % m]
    print(f"mod {m}: first violations {bad[:12]}  count {len(bad)}")

# residues of a(n)*tm(n) mod 32, 64
from collections import Counter
print("a(n)*tm(n) mod 32 distribution:", sorted(Counter(int(A[n] * tm(n) % 32) for n in range(N + 1)).items()))
print("a(n)*tm(n) mod 64 distribution:", sorted(Counter(int(A[n] * tm(n) % 64) for n in range(N + 1)).items()))

# Lucas-type lifts: a(2n) vs a(n), a(2n+1) vs -a(n)
for m in (16, 32, 64, 128):
    b0 = [n for n in range(N // 2) if (A[2 * n] - A[n]) % m]
    b1 = [n for n in range(N // 2) if (A[2 * n + 1] + A[n]) % m]
    print(f"a(2n)==a(n) mod {m}: first fails {b0[:8]} ; a(2n+1)==-a(n) mod {m}: first fails {b1[:8]}")


# --- recurrence search: sum_{i=0}^{r} p_i(n) a(n+i) = 0, deg p_i <= d
def find_rec(seq, r, d):
    from sympy import Matrix
    rows = []
    need = (r + 1) * (d + 1) + 6
    for n in range(need):
        rows.append([Fraction(int(seq[n + i])) * n ** e for i in range(r + 1) for e in range(d + 1)])
    M = Matrix(rows)
    ns = M.nullspace()
    return ns


for (r, d) in ((2, 2), (2, 3), (3, 2), (3, 3)):
    ns = find_rec(A, r, d)
    if ns:
        v = ns[0]
        from sympy import lcm, gcd
        den = 1
        for x in v:
            den = lcm(den, x.q)
        v = [int(x * den) for x in v]
        g = 0
        for x in v:
            g = gcd(g, x)
        v = [x // int(g) for x in v]
        print(f"recurrence order {r} degree {d}: nullspace dim {len(ns)}")
        for i in range(r + 1):
            print(f"  p_{i}(n) coefficients (n^0..n^{d}):", v[i * (d + 1):(i + 1) * (d + 1)])
        # verify on all computed terms
        ok = all(sum(sum(v[i * (d + 1) + e] * n ** e for e in range(d + 1)) * A[n + i] for i in range(r + 1)) == 0
                 for n in range(N - r))
        print("  verified on all n <=", N - r, ":", ok)
        break
    else:
        print(f"order {r} degree {d}: none")
