"""Standalone check for S5-0003:  v_2( sum_{k=0}^n C(n,k)^(2m) ) = s_2(n)  (number of 1 bits of n), all m >= 1, n >= 1.
Part 1: direct summation with exact integers for 2m in {2,4,6,8,10,12}, 1 <= n <= NMAX1 (default 400).
Part 2: 2m = 4 (OEIS A005260) by the recurrence
   (n+1)^3 a(n+1) = 2(2n+1)(3n^2+3n+1) a(n) + 4n(4n-1)(4n+1) a(n-1)   (checked against direct sums first),
   exact integers, 1 <= n <= NMAX2 (default 30000).
Controls: odd exponents 3 and 5 fail (first failure printed).
usage: python areas/congruences/check_S5-0003.py [NMAX1] [NMAX2]"""
import sys
from math import comb

def v2(x): return (x & -x).bit_length() - 1
def s2(n): return bin(n).count("1")

N1 = int(sys.argv[1]) if len(sys.argv) > 1 else 400
N2 = int(sys.argv[2]) if len(sys.argv) > 2 else 30000
ok = True
for e in (2, 4, 6, 8, 10, 12, 3, 5):
    bad = None
    for n in range(1, N1 + 1):
        s = sum(comb(n, k) ** e for k in range(n + 1))
        if v2(s) != s2(n):
            bad = n; break
    print(f"exponent {e}: 1 <= n <= {N1}: first failure {bad}")
    if e % 2 == 0: ok &= bad is None
a = [sum(comb(n, k) ** 4 for k in range(n + 1)) for n in range(40)]
for n in range(1, 39):
    assert (n + 1) ** 3 * a[n + 1] == 2 * (2 * n + 1) * (3 * n * n + 3 * n + 1) * a[n] + 4 * n * (4 * n - 1) * (4 * n + 1) * a[n - 1]
print("first terms of sum C(n,k)^4:", a[:8], " v_2:", [v2(x) for x in a[1:17]], " s_2:", [s2(n) for n in range(1, 17)])
x0, x1, bad = a[0], a[1], None
for n in range(1, N2):
    num = 2 * (2 * n + 1) * (3 * n * n + 3 * n + 1) * x1 + 4 * n * (4 * n - 1) * (4 * n + 1) * x0
    q, r = divmod(num, (n + 1) ** 3)
    assert r == 0
    x0, x1 = x1, q
    if v2(x1) != s2(n + 1):
        bad = n + 1; break
print(f"exponent 4 by recurrence: 1 <= n <= {N2}: first failure {bad}")
print("RESULT:", ok and bad is None)
