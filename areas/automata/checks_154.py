"""Machine checks for S6-0003/0004/0005/0006 (rule 154).
1. the 2^k-iterate identity on random windows (k <= 4);
2. ring data (n = 3..26 from ring.c, n <= 33 from r154.c): cyclic-state count formula, longest cycle;
3. the kill of the naive longest-cycle formula at n = 38."""
import random, sys
def F_line(x):   # x list on a window; returns list shorter by 2 (cells 1..len-2)
    return [x[i+1] ^ (x[i-1] & (1 - x[i])) for i in range(1, len(x) - 1)]
random.seed(1)
for k in range(0, 5):
    T = 2 ** k
    for trial in range(4000 if k < 4 else 1500):
        w = [random.getrandbits(1) if random.random() < 0.7 else 0 for _ in range(2 * T + 1)]   # cells -T..T
        if trial % 3 == 0:      # force the interesting case: odd offsets zero
            for j in range(1, 2 * T, 2): w[j] = 0
        y = w
        for _ in range(T): y = F_line(y)
        A = w[0]
        for j in range(1, 2 * T, 2): A &= 1 - w[j]
        assert y == [w[2 * T] ^ A], (k, w)
    print("identity F^(2^k)(x)_i = x_(i+2^k) XOR (x_(i-2^k) AND all odd-offset cells zero): ok for k =", k)
def v2(n): return (n & -n).bit_length() - 1
def cyc_formula(n):
    if n % 2: return 2 ** n
    m = n // 2; q = 1 << v2(m)
    return 4 ** m - 2 ** (m + 1) + 2 ** (m + 1 - q)
def naive_longest(n):
    u = n >> v2(n)
    return n * 2 ** (u.bit_length() - 1)
import os
here = os.path.dirname(os.path.abspath(__file__))
rows = {}
for fn in ("ring_22.txt", "ring_ext.txt"):
    for line in open(os.path.join(here, "data", fn)):
        v = list(map(int, line.split()))
        if v[0] == 154: rows[v[1]] = v
print("n  cyclic states (ring.c)  formula  longest  n*2^floor(log2 odd(n))")
for n in sorted(rows):
    v = rows[n]
    assert v[3] == cyc_formula(n) and v[6] == naive_longest(n)
    print(n, v[3], cyc_formula(n), v[6], naive_longest(n))
p = os.path.join(here, "data", "r154_ext.txt")
if os.path.exists(p):
    for line in open(p):
        n, cyc, longest, ncyc, ok = map(int, line.split())
        nonsparse = 2 ** n if n % 2 else (2 ** (n // 2) - 1) ** 2
        assert ok == 1 and cyc == nonsparse and longest == naive_longest(n), line
        print("r154.c n =", n, "non-sparse states all on cycles:", cyc == nonsparse, "longest non-sparse cycle:", longest, "=", naive_longest(n))
def F(x, n):
    m = (1 << n) - 1
    l = ((x << 1) | (x >> (n - 1))) & m; r = ((x >> 1) | (x << (n - 1))) & m
    return r ^ (l & ~x & m)
n = 38
x = (1 << 1) | (1 << 5)
for _ in range(4 * n * n): x = F(x, n)
y = F(x, n); per = 1
while y != x: y = F(y, n); per += 1
print("n = 38: a sparse state lies on a cycle of length", per, "> naive formula", naive_longest(38), "-> naive longest-cycle formula refuted at n = 38")
