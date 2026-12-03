"""Zoo of exactly computable integer sequences for the congruence hunt (strategy S5-congruences).

Every generator returns exact Python ints a(0..N).  `build()` returns
{name: {"terms": [...], "family": str, "desc": str}} and caches it in data/zoo.pkl.
"""
from __future__ import annotations

import pickle
import sys
from math import comb, factorial
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

NB = 330      # binomial sums: exact terms 0..NB
NC = 1200     # classical holonomic sequences
NE = 260      # exponential-formula sequences


# ---------------------------------------------------------------- binomial sums
def binsum(a: int, b: int, c: int, x: int, N: int = NB) -> list[int]:
    """S(n) = sum_{k=0}^n C(n,k)^a C(n+k,k)^b C(2k,k)^c x^k, n = 0..N."""
    cen = [comb(2 * k, k) ** c for k in range(N + 1)] if c else None
    xp = [x ** k for k in range(N + 1)]
    out = []
    for n in range(N + 1):
        s = 0
        cnk = 1          # C(n,k)
        cnpk = 1         # C(n+k,k)
        for k in range(n + 1):
            t = xp[k]
            if a:
                t *= cnk ** a
            if b:
                t *= cnpk ** b
            if c:
                t *= cen[k]
            s += t
            cnk = cnk * (n - k) // (k + 1)
            cnpk = cnpk * (n + k + 1) // (k + 1)
        out.append(s)
    return out


def binsum_grid():
    grid = []
    for a in (0, 1, 2, 3, 4):
        for b in (0, 1, 2):
            for c in (0, 1, 2):
                if a + b == 0 or (a, b, c) == (1, 0, 0):
                    continue          # partial sums of C(2k,k)^c x^k only / (1+x)^n
                if a == 4 and (b or c):
                    continue
                for x in (1, -1, 2, -2, 3, 4):
                    grid.append((a, b, c, x))
    return grid


# ---------------------------------------------------------------- classical
def catalan(N): return [comb(2 * n, n) // (n + 1) for n in range(N + 1)]


def motzkin(N):
    m = [1, 1]
    for n in range(2, N + 1):
        m.append(((2 * n + 1) * m[-1] + (3 * n - 3) * m[-2]) // (n + 2))
    return m[:N + 1]


def central_trinomial(N):
    t = [1, 1]
    for n in range(2, N + 1):
        t.append(((2 * n - 1) * t[-1] + 3 * (n - 1) * t[-2]) // n)
    return t[:N + 1]


def riordan(N):
    r = [1, 0]
    for n in range(2, N + 1):
        r.append((n - 1) * (2 * r[-1] + 3 * r[-2]) // (n + 1))
    return r[:N + 1]


def large_schroeder(N):
    s = [1, 2]
    for n in range(2, N + 1):
        s.append((3 * (2 * n - 1) * s[-1] - (n - 2) * s[-2]) // (n + 1))
    return s[:N + 1]


def little_schroeder(N):
    s = large_schroeder(N)
    return [1] + [v // 2 for v in s[1:]]


def central_delannoy(N):
    d = [1, 3]
    for n in range(2, N + 1):
        d.append((3 * (2 * n - 1) * d[-1] - (n - 1) * d[-2]) // n)
    return d[:N + 1]


def fine(N):
    c = catalan(N)
    f = [1]
    for n in range(1, N + 1):
        f.append((c[n] - f[-1]) // 2)
    return f


def involutions(N):
    a = [1, 1]
    for n in range(2, N + 1):
        a.append(a[-1] + (n - 1) * a[-2])
    return a[:N + 1]


def derangements(N):
    a = [1]
    for n in range(1, N + 1):
        a.append(n * a[-1] + (-1) ** n)
    return a


def arrangements(N):
    a = [1]
    for n in range(1, N + 1):
        a.append(n * a[-1] + 1)
    return a


def narayana_sq(N):
    """sum_k Narayana(n,k)^2  (A?), n>=1; a(0)=1."""
    out = [1]
    for n in range(1, N + 1):
        out.append(sum((comb(n, k) * comb(n, k - 1) // n) ** 2 for k in range(1, n + 1)))
    return out


def narayana_alt(N):
    out = [1]
    for n in range(1, N + 1):
        out.append(sum((-1) ** k * comb(n, k) * comb(n, k - 1) // n for k in range(1, n + 1)))
    return out


def narayana_2k(N):
    """sum_k Narayana(n,k) 2^k / 2 = little Schroeder check; here 3^k weights."""
    out = [1]
    for n in range(1, N + 1):
        out.append(sum(3 ** (k - 1) * comb(n, k) * comb(n, k - 1) // n for k in range(1, n + 1)))
    return out


def zigzag(N):
    """Euler zigzag (up/down) numbers A000111 via the Seidel triangle."""
    out = [1]
    row = [1]
    for n in range(1, N + 1):
        new = [0]
        for v in reversed(row):
            new.append(new[-1] + v)
        row = new
        out.append(row[-1])
    return out


def bell(N):
    out = [1]
    row = [1]
    for n in range(1, N + 1):
        new = [row[-1]]
        for v in row:
            new.append(new[-1] + v)
        row = new
        out.append(row[0])
    return out


def fubini(N):
    a = [1]
    for n in range(1, N + 1):
        c, s = 1, 0
        for k in range(1, n + 1):
            c = c * (n - k + 1) // k
            s += c * a[n - k]
        a.append(s)
    return a


def exp_formula(c, N):
    """a(n) = n! [x^n] exp(sum_{k>=1} c(k) x^k/k!):  a(n+1) = sum_k C(n,k) c(k+1) a(n-k)."""
    a = [1]
    for n in range(N):
        b, s = 1, 0
        for k in range(n + 1):
            ck = c(k + 1)
            if ck:
                s += b * ck * a[n - k]
            b = b * (n - k) // (k + 1)
        a.append(s)
    return a


def connected_graphs(N):
    g = [2 ** (n * (n - 1) // 2) for n in range(N + 1)]
    c = [0, 1]
    for n in range(2, N + 1):
        s = sum(k * comb(n, k) * c[k] * g[n - k] for k in range(1, n))
        c.append(g[n] - s // n)
    return c


def genocchi(N):
    """Unsigned Genocchi numbers G(2n), n>=1: 1,1,3,17,155,...; index n, a(0)=0."""
    z = zigzag(2 * N)
    out = [0]
    for n in range(1, N + 1):
        t = z[2 * n - 1]                     # tangent number
        out.append(n * t // 2 ** (2 * n - 2))
    return out


def classical():
    Z = {}

    def add(name, terms, desc, fam="classical"):
        Z[name] = {"terms": terms, "family": fam, "desc": desc}

    add("catalan", catalan(NC), "Catalan numbers C(2n,n)/(n+1), A000108")
    add("motzkin", motzkin(NC), "Motzkin numbers A001006")
    add("central_trinomial", central_trinomial(NC), "central trinomial coefficients A002426")
    add("riordan", riordan(NC), "Riordan numbers A005043")
    add("large_schroeder", large_schroeder(NC), "large Schroeder numbers A006318")
    add("little_schroeder", little_schroeder(NC), "little Schroeder numbers A001003")
    add("central_delannoy", central_delannoy(NC), "central Delannoy numbers A001850")
    add("fine", fine(NC), "Fine numbers A000957 (1,0,1,2,6,18,...)")
    add("involutions", involutions(NC), "involutions A000085")
    add("derangements", derangements(NC), "derangements A000166")
    add("arrangements", arrangements(NC), "arrangements A000522")
    add("narayana_sq", narayana_sq(300), "sum_k N(n,k)^2, N = Narayana numbers")
    add("narayana_alt", narayana_alt(300), "sum_k (-1)^k N(n,k)")
    add("narayana_3", narayana_2k(300), "sum_k 3^(k-1) N(n,k)")
    add("zigzag", zigzag(500), "Euler zigzag numbers A000111")
    z = Z["zigzag"]["terms"]
    add("secant", z[0::2], "secant (Euler) numbers A000364")
    add("tangent", z[1::2], "tangent numbers A000182")
    add("genocchi", genocchi(250), "unsigned Genocchi numbers G(2n) A110501, a(0)=0")
    add("bell", bell(700), "Bell numbers A000110")
    add("fubini", fubini(NE), "Fubini (ordered Bell) numbers A000670")
    add("connected_graphs", connected_graphs(100), "connected labelled graphs A001187")
    E = {
        "sets_of_lists": (lambda k: factorial(k), "A000262 sets of lists, egf exp(x/(1-x))"),
        "idempotent_maps": (lambda k: k, "A000248 idempotent maps, egf exp(x e^x)"),
        "perm_order_div3": (lambda k: {1: 1, 3: 2}.get(k, 0), "A001470 permutations with s^3 = 1"),
        "perm_order_div4": (lambda k: {1: 1, 2: 1, 4: 6}.get(k, 0), "A001472 permutations with s^4 = 1"),
        "perm_order_div5": (lambda k: {1: 1, 5: 24}.get(k, 0), "A052501 permutations with s^5 = 1"),
        "perm_order_div6": (lambda k: {1: 1, 2: 1, 3: 2, 6: 120}.get(k, 0), "A001473 permutations with s^6 = 1"),
        "setpart_no_singletons": (lambda k: 1 if k >= 2 else 0, "A000296 set partitions without singletons"),
        "setpart_blocks_le3": (lambda k: 1 if k <= 3 else 0, "A001680 set partitions, blocks of size <= 3"),
        "setpart_blocks_le4": (lambda k: 1 if k <= 4 else 0, "A001681 set partitions, blocks of size <= 4"),
        "setpart_odd_blocks": (lambda k: k % 2, "A003724 set partitions into odd blocks"),
        "two_regular_graphs": (lambda k: factorial(k - 1) // 2 if k >= 3 else 0, "A001205 labelled 2-regular graphs"),
        "labelled_forests": (lambda k: 1 if k <= 2 else k ** (k - 2), "A001858 labelled forests"),
        "perm_no_2cycles": (lambda k: factorial(k - 1) if k != 2 else 0, "A000266 permutations without 2-cycles"),
        "perm_odd_cycles": (lambda k: factorial(k - 1) if k % 2 else 0, "A000246 permutations with odd cycles only"),
        "perm_cycles_le3": (lambda k: factorial(k - 1) if k <= 3 else 0, "A057693 permutations with cycles of length <= 3"),
        "setpart_blocks_ge3": (lambda k: 1 if k >= 3 else 0, "A006505 set partitions, blocks of size >= 3"),
        "matchings_plus_triples": (lambda k: {2: 1, 3: 1}.get(k, 0), "set partitions into blocks of size 2 or 3"),
        "partial_bijections_like": (lambda k: factorial(k) + factorial(k - 1), "egf exp(x/(1-x) - log(1-x))  (A002720-type)"),
    }
    for nm, (c, d) in E.items():
        add(nm, exp_formula(c, NE), d, "expformula")
    return Z


def build(force: bool = False) -> dict:
    p = HERE / "data" / "zoo.pkl"
    if p.exists() and not force:
        return pickle.loads(p.read_bytes())
    Z = classical()
    for (a, b, c, x) in binsum_grid():
        Z[f"B({a},{b},{c},{x})"] = {
            "terms": binsum(a, b, c, x), "family": "binsum",
            "desc": f"sum_k C(n,k)^{a} C(n+k,k)^{b} C(2k,k)^{c} ({x})^k", "par": (a, b, c, x)}
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(pickle.dumps(Z))
    return Z


if __name__ == "__main__":
    import time
    t = time.time()
    Z = build(force=True)
    print(len(Z), "sequences", round(time.time() - t, 1), "s")
    from hunter.prior_art import oeis
    for nm in ["catalan", "motzkin", "riordan", "large_schroeder", "central_delannoy", "fine", "zigzag", "genocchi",
               "bell", "fubini", "connected_graphs", "sets_of_lists", "perm_order_div3", "two_regular_graphs",
               "labelled_forests", "narayana_sq", "narayana_3", "partial_bijections_like",
               "B(2,2,0,1)", "B(2,1,0,1)", "B(3,0,0,1)", "B(2,0,1,1)", "B(1,1,0,1)", "B(1,0,1,1)", "B(4,0,0,1)",
               "B(1,1,1,1)", "B(2,0,0,-1)", "B(3,0,0,-1)", "B(2,1,0,-1)", "B(1,1,0,-1)", "B(1,0,1,-1)", "B(2,0,1,-1)"]:
        r = oeis.lookup_local(Z[nm]["terms"][:14], candidate="S5-zoo", note="generator check " + nm)
        print(nm, Z[nm]["terms"][:8], [h[0] + " " + h[1][:50] for h in r["hits"][:2]])
