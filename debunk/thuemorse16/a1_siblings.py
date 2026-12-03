"""Attack 1c: sibling statements.

For a sequence u with u(0)=1 call it "2-Lucas to level k" if for all tested n
    u(2n) == u(n)  and  u(2n+1) == u(1) u(n)   (mod 2^k),
equivalently u(n) == u(1)^{s_2(n)} (mod 2^k).  We report the largest k <= 10 for which this
holds on n <= N, for
  (a) g_n(x) = sum_k C(n,k)^2 C(2k,k) x^k  at integer x (our sequence is x = -1),
  (b) variations of exponents / central factor,
  (c) the classical Apery-like sequences.
"""
import sys
from gmpy2 import mpz, bincoef as C

N = int(sys.argv[1]) if len(sys.argv) > 1 else 400


def level(u, kmax=10):
    """largest k with u(n) == u(1)^{s2(n)} mod 2^k for all n (0 if fails mod 2)."""
    best = 0
    for k in range(1, kmax + 1):
        m = 1 << k
        if all((u[n] - u[1] ** bin(n).count("1")) % m == 0 for n in range(len(u))):
            best = k
        else:
            break
    return best


def split_levels(u, kmax=10):
    """separately: largest k with u(2n)==u(n), and with u(2n+1)==u(1)u(n) (mod 2^k)"""
    h = len(u) // 2
    k0 = 0
    for k in range(1, kmax + 1):
        if all((u[2 * n] - u[n]) % (1 << k) == 0 for n in range(h)):
            k0 = k
        else:
            break
    k1 = 0
    for k in range(1, kmax + 1):
        if all((u[2 * n + 1] - u[1] * u[n]) % (1 << k) == 0 for n in range(h)):
            k1 = k
        else:
            break
    return k0, k1


def report(name, u):
    k0, k1 = split_levels(u)
    print(f"{name:58s} u(0..5)={[int(x) for x in u[:6]]}  Lucas-level={level(u)}  [u(2n)==u(n): 2^{k0}; u(2n+1)==u(1)u(n): 2^{k1}]")


print(f"N = {N}  (levels capped at 10)")
print("--- (a) g_n(x) = sum C(n,k)^2 C(2k,k) x^k")
for x in (-1, 1, 3, -3, 5, -5, 7, -7, 15, -17, 31, 2, -2, 4):
    report(f"g_n({x})", [sum(C(n, k) ** 2 * C(2 * k, k) * mpz(x) ** k for k in range(n + 1)) for n in range(N + 1)])

print("--- (b) variations")
fam = {
    "sum (-1)^k C(n,k) C(2k,k)": lambda n, k: (-1) ** k * C(n, k) * C(2 * k, k),
    "sum C(n,k) C(2k,k)  [central trinomial-like A026375]": lambda n, k: C(n, k) * C(2 * k, k),
    "sum (-1)^k C(n,k)^3 C(2k,k)": lambda n, k: (-1) ** k * C(n, k) ** 3 * C(2 * k, k),
    "sum C(n,k)^3 C(2k,k)": lambda n, k: C(n, k) ** 3 * C(2 * k, k),
    "sum (-1)^k C(n,k)^2 C(2k,k)^2": lambda n, k: (-1) ** k * C(n, k) ** 2 * C(2 * k, k) ** 2,
    "sum C(n,k)^2 C(2k,k)^2": lambda n, k: C(n, k) ** 2 * C(2 * k, k) ** 2,
    "sum (-1)^k C(n,k)^2 C(3k,k)": lambda n, k: (-1) ** k * C(n, k) ** 2 * C(3 * k, k),
    "sum (-1)^k C(n,k)^2 C(n+k,k)  [(-1)^n A005258-like]": lambda n, k: (-1) ** k * C(n, k) ** 2 * C(n + k, k),
    "sum (-1)^k C(n,k)^2 C(2k,k) C(2n-2k,n-k)": lambda n, k: (-1) ** k * C(n, k) ** 2 * C(2 * k, k) * C(2 * n - 2 * k, n - k),
    "sum (-1)^k C(n,k) C(2k,k) C(2n-2k,n-k)": lambda n, k: (-1) ** k * C(n, k) * C(2 * k, k) * C(2 * n - 2 * k, n - k),
    "sum (-1)^k C(n,k)^2 Catalan(k)": lambda n, k: (-1) ** k * C(n, k) ** 2 * (C(2 * k, k) // (k + 1)),
    "sum (-1)^k C(n,k)^2   [= central binomial with sign, 0 for odd n]": lambda n, k: (-1) ** k * C(n, k) ** 2,
    "sum (-1)^k C(n,k)^4 C(2k,k)": lambda n, k: (-1) ** k * C(n, k) ** 4 * C(2 * k, k),
    "sum (-1)^k C(n,k)^2 C(4k,2k)": lambda n, k: (-1) ** k * C(n, k) ** 2 * C(4 * k, 2 * k),
}
for name, f in fam.items():
    report(name, [sum(f(n, k) for k in range(n + 1)) for n in range(N + 1)])

print("--- (c) Apery-like sequences")
ap = {
    "A000172 Franel sum C(n,k)^3": lambda n, k: C(n, k) ** 3,
    "A002893 sum C(n,k)^2 C(2k,k)": lambda n, k: C(n, k) ** 2 * C(2 * k, k),
    "A005258 sum C(n,k)^2 C(n+k,k)": lambda n, k: C(n, k) ** 2 * C(n + k, k),
    "A005259 Apery sum C(n,k)^2 C(n+k,k)^2": lambda n, k: C(n, k) ** 2 * C(n + k, k) ** 2,
    "A002895 Domb sum C(n,k)^2 C(2k,k) C(2n-2k,n-k)": lambda n, k: C(n, k) ** 2 * C(2 * k, k) * C(2 * n - 2 * k, n - k),
    "A081085 sum C(n,k) C(2k,k) C(2n-2k,n-k)": lambda n, k: C(n, k) * C(2 * k, k) * C(2 * n - 2 * k, n - k),
    "A001850 central Delannoy sum C(n,k) C(n+k,k)": lambda n, k: C(n, k) * C(n + k, k),
    "A005260 sum C(n,k)^4": lambda n, k: C(n, k) ** 4,
    "A002426 central trinomial sum C(n,2k) C(2k,k)": lambda n, k: C(n, 2 * k) * C(2 * k, k),
    "A000984 central binomial C(2n,n) (as sum C(n,k)^2)": lambda n, k: C(n, k) ** 2,
    "A006077 sum (-1)^k 3^(n-3k) C(n,3k) (3k)!/k!^3": lambda n, k: (-1) ** k * mpz(3) ** (n - 3 * k) * C(n, 3 * k) * C(3 * k, k) * C(2 * k, k) if 3 * k <= n else 0,
}
for name, f in ap.items():
    report(name, [sum(f(n, k) for k in range(n + 1)) for n in range(N + 1)])
# A093388: sum_k (-8)^(n-k) C(n,k) Franel(k)
fr = [sum(C(n, k) ** 3 for k in range(n + 1)) for n in range(N + 1)]
report("A093388 sum (-8)^(n-k) C(n,k) Franel(k)", [sum(mpz(-8) ** (n - k) * C(n, k) * fr[k] for k in range(n + 1)) for n in range(N + 1)])
# Almkvist-Zudilin A125143
report("A125143 Almkvist-Zudilin", [sum((-1) ** k * mpz(3) ** (n - 3 * k) * C(n, 3 * k) * C(n + k, k) * C(3 * k, k) * C(2 * k, k) for k in range(n // 3 + 1)) for n in range(N + 1)])
