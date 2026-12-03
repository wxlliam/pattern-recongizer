"""Refined counts (by number of parts) and helpers to test whether two rule sets agree part-count by part-count."""
from core import count


def count_refined(tables, w, A, wts, N, kmax, init=0, B=64, ban=frozenset(), parts=None):
    """returns rows[k][n] = number of words of weight n with exactly k parts (k = sum of parts[letter]),
    k = 0..kmax (words with more parts are dropped)."""
    parts = parts or wts
    m = len(tables); S = A ** (w - 1); mask = (1 << (B * (N + 1))) - 1
    dp = {(init, 0): 1}
    for i in range(1, N + w):
        t = tables[(i - w + 1) % m]
        new = {}
        for (st, k), poly in dp.items():
            base = st * A
            for f in range(A):
                sh = i * wts[f]
                if sh > N or k + parts[f] > kmax or (ban and (i, f) in ban):
                    continue
                if (t >> (base + f)) & 1:
                    key = ((base + f) % S, k + parts[f])
                    p = ((poly << (B * sh)) & mask) if sh else poly
                    new[key] = new.get(key, 0) + p
        dp = new
    one = (1 << B) - 1
    rows = [[0] * (N + 1) for _ in range(kmax + 1)]
    for (st, k), poly in dp.items():
        for n in range(N + 1):
            rows[k][n] += (poly >> (B * n)) & one
    return rows
