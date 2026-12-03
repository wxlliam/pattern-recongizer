"""S6-0016: 3-colour totalistic CA, Wolfram code 1749, from a single cell of colour 1.
Claim: the sum of all cell values at step n equals 2*A006068(n) + 1 (A006068 = inverse binary Gray code).

Rule: cells in {0,1,2}; new cell = f(left + centre + right), f(0..6) = 0,1,2,1,0,1,2 (base-3 digits of 1749,
least significant first).  Standalone: needs only numpy.     usage: python check_S6-0016.py [T=20000]
"""
import sys
import numpy as np
T = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
table = np.array([0, 1, 2, 1, 0, 1, 2], dtype=np.int8)
assert sum(int(d) * 3 ** i for i, d in enumerate(table)) == 1749
def inverse_gray(n):
    r = 0
    while n:
        r ^= n; n >>= 1
    return r
a = np.zeros(2 * T + 5, dtype=np.int8); a[T + 2] = 1
totals, bad = [], []
for n in range(T + 1):
    lo, hi = T + 2 - n - 1, T + 2 + n + 2
    t = int(a[lo:hi].sum()); totals.append(t)
    if t != 2 * inverse_gray(n) + 1: bad.append(n)
    s = a[lo - 1:hi + 1].astype(np.int8)
    s = s[:-2] + s[1:-1] + s[2:]
    a[lo:hi] = table[s]
print("first 40 totals:", totals[:40])
print("2*A006068(n)+1 :", [2 * inverse_gray(n) + 1 for n in range(40)])
print("steps tested: 0..%d, mismatches: %d %s" % (T, len(bad), bad[:5]))
