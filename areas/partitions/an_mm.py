"""Test: gap-matrix family  e->e 0, o->o 0, e->o >= 2a+1, o->e >= 2b+1, smallest odd part >= 2a+1,
vs partitions whose odd parts are all == 2a+1 mod 2k, k = a+b+1.  Also refined by number of odd parts."""
import sys
from g7 import count_gap
from core import product_coeffs
N = int(sys.argv[1]) if len(sys.argv) > 1 else 150

def count_A(a, b, N, B=128):
    """partitions, repetition allowed; consecutive parts: even->odd gap >= 2a+1, odd->even gap >= 2b+1;
    smallest odd part >= 2a+1 (i.e. as if an even part 0 were present)."""
    k = a + b + 1
    mask = (1 << (B * (N + 1))) - 1
    pre = [[0] * (N + 1) for _ in range(2)]
    total = 1
    for u in range(1, N + 1):
        r2 = u % 2
        base = (1 << (B * u)) if (r2 == 0 or u >= 2 * a + 1) else 0
        acc = 0
        for r in range(2):
            gap = 0 if r == r2 else (2 * a + 1 if r == 0 else 2 * b + 1)
            x = min(u - 1, u - gap)
            if x >= 1:
                acc += pre[r][x]
        base += (acc << (B * u)) & mask
        cur = tot = base
        while cur:
            cur = (cur << (B * u)) & mask
            tot += cur
        for r in range(2):
            pre[r][u] = pre[r][u - 1] + (tot if r == r2 else 0)
        total += tot
    one = (1 << B) - 1
    return [(total >> (B * n)) & one for n in range(N + 1)]

def count_B(a, k, N):
    res = {0: 1}
    for r in range(2, 2 * k, 2):
        res[r] = 1
    res[(2 * a + 1) % (2 * k)] = 1
    return product_coeffs(res, 2 * k, N)

for k in range(2, 9):
    for a in range(0, k):
        b = k - 1 - a
        A = count_A(a, b, N); Bc = count_B(a, k, N)
        bad = next((n for n in range(N + 1) if A[n] != Bc[n]), None)
        print(f"k={k} a={a} b={b}: ", "EQUAL to n=%d" % N if bad is None else f"differ at n={bad}: {A[bad]} vs {Bc[bad]}", A[:14] if a == 0 else "")
