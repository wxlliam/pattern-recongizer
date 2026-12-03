"""Recurrence guessers.  Exact arithmetic throughout (python-flint).

A guess is only reported when the linear system that produced it was
overdetermined by at least `margin` equations, so the fit cannot be an artefact
of having as many unknowns as data points.
"""
from __future__ import annotations

from fractions import Fraction

import flint

P1 = (1 << 61) - 1          # Mersenne prime
P2 = 2305843009213693921    # another 61-bit prime, for cross-checking a modular guess


def _bm_mod(s: list[int], p: int) -> list[int]:
    """Berlekamp-Massey over GF(p).  Returns c with sum_i c[i]*s[n-i] = 0, c[0]=1."""
    C, B = [1], [1]
    L, m, b = 0, 1, 1
    for n in range(len(s)):
        d = s[n] % p
        for i in range(1, L + 1):
            d = (d + C[i] * s[n - i]) % p
        if d == 0:
            m += 1
            continue
        coef = d * pow(b, -1, p) % p
        T = C[:]
        if len(C) < len(B) + m:
            C = C + [0] * (len(B) + m - len(C))
        for i, bv in enumerate(B):
            C[i + m] = (C[i + m] - coef * bv) % p
        if 2 * L <= n:
            L, B, b, m = n + 1 - L, T, d, 1
        else:
            m += 1
    return C[: L + 1]


def cfinite(seq: list[int], margin: int = 6) -> dict | None:
    """Guess a constant-coefficient linear recurrence.

    Returns {"order": L, "coeffs": [c1..cL] (Fractions), "check_terms": k} meaning
    a(n) = c1*a(n-1) + ... + cL*a(n-L), verified exactly on every available term,
    with k = len(seq) - 2L terms of overdetermination.  None if no recurrence of
    order <= (len(seq)-margin)/2 fits.
    """
    n = len(seq)
    L = len(_bm_mod(seq, P1)) - 1
    if L == 0:
        return {"order": 0, "coeffs": [], "check_terms": n} if all(x == 0 for x in seq) else None
    if 2 * L + margin > n or len(_bm_mod(seq, P2)) - 1 != L:
        return None
    A = flint.fmpq_mat(L, L, [seq[i + L - 1 - j] for i in range(L) for j in range(L)])
    b = flint.fmpq_mat(L, 1, [seq[i + L] for i in range(L)])
    try:
        x = A.solve(b)
    except ZeroDivisionError:
        return None
    coeffs = [Fraction(int(v.p), int(v.q)) for v in x.entries()]
    for i in range(L, n):
        if sum(c * seq[i - 1 - j] for j, c in enumerate(coeffs)) != seq[i]:
            return None
    return {"order": L, "coeffs": coeffs, "check_terms": n - 2 * L}


def precursive(seq: list[int], max_order: int = 4, max_degree: int = 4, margin: int = 8,
               offset: int = 0) -> dict | None:
    """Guess a linear recurrence with polynomial coefficients (P-recursive / holonomic).

    Looks for polynomials p_0..p_r of degree <= d, not all zero, with
        sum_j p_j(n) * a(n+j) = 0   for all n in range (n starts at `offset`).
    Tries (r, d) in order of increasing number of unknowns and requires at least
    `margin` more equations than unknowns.  Returns the exact integer coefficients.
    """
    N = len(seq)
    shapes = sorted(((r + 1) * (d + 1), r, d) for r in range(1, max_order + 1)
                    for d in range(0, max_degree + 1))
    for unknowns, r, d in shapes:
        rows = N - r
        if rows < unknowns + margin:
            continue
        ent = []
        for i in range(rows):
            n = i + offset
            for j in range(r + 1):
                for e in range(d + 1):
                    ent.append((seq[i + j] * pow(n, e, P1)) % P1)
        X, nullity = flint.nmod_mat(rows, unknowns, ent, P1).nullspace()
        if nullity == 0:
            continue
        # exact recovery over Z
        M = flint.fmpz_mat(rows, unknowns, [seq[i + j] * (i + offset) ** e
                                             for i in range(rows) for j in range(r + 1) for e in range(d + 1)])
        Xz, nz = M.nullspace()
        if nz == 0:
            continue
        vec = [int(Xz[k, 0]) for k in range(unknowns)]
        g = 0
        for v in vec:
            g = int(flint.fmpz(g).gcd(v))
        vec = [v // g for v in vec] if g else vec
        polys = [vec[j * (d + 1):(j + 1) * (d + 1)] for j in range(r + 1)]
        return {"order": r, "degree": d, "polys": polys, "nullity": nz,
                "check_terms": rows - unknowns, "offset": offset}
    return None


def polynomial(seq: list[int], margin: int = 5) -> dict | None:
    """a(n) is a polynomial in n?  Finite differences; needs `margin` zero differences."""
    cur, deg = list(seq), 0
    while len(cur) > margin:
        if all(x == 0 for x in cur):
            return {"degree": max(deg - 1, 0), "check_terms": len(cur)}
        cur = [cur[i + 1] - cur[i] for i in range(len(cur) - 1)]
        deg += 1
    return None


def hypergeometric(seq: list[int], max_degree: int = 4, margin: int = 8) -> dict | None:
    """a(n+1)/a(n) is a rational function of n?  (order-1 P-recursive)"""
    return precursive(seq, max_order=1, max_degree=max_degree, margin=margin)


def describe_cfinite(rec: dict) -> str:
    terms = []
    for j, c in enumerate(rec["coeffs"], 1):
        if c:
            terms.append(f"{'+' if c > 0 else '-'} {abs(c)}*a(n-{j})")
    return "a(n) = " + " ".join(terms).lstrip("+ ") if terms else "a(n) = 0"
