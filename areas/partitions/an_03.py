"""Exploration of the 'odd parts forbid the next two sizes, even parts repeat freely' class (G6 p=1 m=2 g=[0,3])."""
from core import brute, product_coeffs
from g6 import count_pos
from hunter.detect import series
N = 40
a = count_pos([[0, 3]], 1, 2, N, 1, "S")
def ok(lam):
    s = set(lam)
    for x in s:
        if x % 2 == 1 and (lam.count(x) > 1 or x + 1 in s or x + 2 in s):
            return False
    return True
b = brute(ok, 22)
print(a[:23] == b, a[:23])
print(series.periodic_product(a))
# refined: S_n(q) = sum over n-sets J of nonadjacent positive integers of prod q^j (1-q^j)   (undilated, overpartition form)
M = 60
def mul(p, r):
    out = [0] * (M + 1)
    for i, x in enumerate(p):
        if x:
            for j, y in enumerate(r):
                if y and i + j <= M:
                    out[i + j] += x * y
    return out
# dp over j: state (last used?), polys indexed by n
kmax = 5
free = [[1] + [0] * M] + [[0] * (M + 1) for _ in range(kmax)]   # last position not used
used = [[0] * (M + 1) for _ in range(kmax + 1)]
for j in range(1, M + 1):
    xj = [0] * (M + 1); xj[j] += 1
    if 2 * j <= M: xj[2 * j] -= 1
    nfree = [[free[n][i] + used[n][i] for i in range(M + 1)] for n in range(kmax + 1)]
    nused = [[0] * (M + 1)] + [mul(free[n - 1], xj) for n in range(1, kmax + 1)]
    free, used = nfree, nused
S = [[free[n][i] + used[n][i] for i in range(M + 1)] for n in range(kmax + 1)]
for n in range(1, kmax + 1):
    # multiply by (q^2;q^2)_n and print
    p = S[n]
    for k in range(1, n + 1):
        f = [0] * (M + 1); f[0] = 1; f[2 * k] = -1
        p = mul(p, f)
    print(n, "S_n*(q^2;q^2)_n =", {i: c for i, c in enumerate(p[:40]) if c})
