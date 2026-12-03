"""Exact counter for partitions whose multiplicity sequence obeys local (sliding-window) rules.

A partition is a word  x_1 x_2 x_3 ...  over an alphabet {0..A-1}; letter x_i describes what happens
at part size i and contributes  i * wts[x_i]  to n.  (Ordinary partitions: letter = multiplicity f_i,
wts = [0,1,..,K].  Two-coloured / over-partitions: letters are colour patterns.)

A rule set is a list `tables` of length m.  For every window start s >= 2-w, the window
(x_s, ..., x_{s+w-1})  (letters at positions <= 0 are the fictitious `init` letters, default 0)
must be allowed by tables[s mod m]:  bit number  code = sum x_{s+j} * A^(w-1-j)  of the integer
tables[s mod m] is 1.

Polynomials in q are stored as Python big integers in base 2^B (coefficient n at bits [B*n, B*n+B)),
so the DP is exact as long as every coefficient is < 2^B (they are bounded by the true counts).
"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def count(tables, w, A, wts, N, init=0, B=64, ban=frozenset()):
    """Number of rule-obeying words of weight n, n = 0..N.  `ban` = set of (i, letter) not allowed
    (boundary conditions on the smallest parts).  `init` = code of the w-1 fictitious letters at
    positions 2-w..0."""
    m = len(tables)
    S = A ** (w - 1)
    mask = (1 << (B * (N + 1))) - 1
    dp = {init: 1}
    for i in range(1, N + w):
        t = tables[(i - w + 1) % m]
        new = {}
        for st, poly in dp.items():
            base = st * A
            for f in range(A):
                sh = i * wts[f]
                if sh > N:
                    continue
                if ban and (i, f) in ban:
                    continue
                if (t >> (base + f)) & 1:
                    ns = (base + f) % S
                    p = ((poly << (B * sh)) & mask) if sh else poly
                    new[ns] = new.get(ns, 0) + p
        dp = new
    tot = sum(dp.values())
    one = (1 << B) - 1
    return [(tot >> (B * n)) & one for n in range(N + 1)]


def table_from_pred(pred, w, A):
    """pred(window tuple) -> bool ; returns bitmask."""
    t = 0
    for code in range(A ** w):
        c, win = code, []
        for _ in range(w):
            win.append(c % A)
            c //= A
        if pred(tuple(reversed(win))):
            t |= 1 << code
    return t


def brute(pred_partition, N):
    """Brute-force count of partitions (as multiplicity dicts) satisfying pred, for cross-checks."""
    out = []
    def gen(n, maxpart):
        if n == 0:
            yield []
            return
        for p in range(min(n, maxpart), 0, -1):
            for rest in gen(n - p, p):
                yield [p] + rest
    for n in range(N + 1):
        out.append(sum(1 for lam in gen(n, n) if pred_partition(lam)))
    return out


def product_coeffs(residues, modulus, N):
    """Coefficients of prod over n with (n mod modulus) in residues (dict residue->exponent) of (1-q^n)^-e."""
    c = [1] + [0] * N
    for n in range(1, N + 1):
        e = residues.get(n % modulus, 0)
        for _ in range(abs(e)):
            if e > 0:
                for k in range(n, N + 1):
                    c[k] += c[k - n]
            else:
                for k in range(N, n - 1, -1):
                    c[k] -= c[k - n]
    return c
