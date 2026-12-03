"""Standalone check for S5-0004:  a(n) = sum_{k=0}^n (-1)^k C(n,k)^2 C(2k,k)  (OEIS A244973) satisfies
      a(n) == (-1)^(s_2(n))  (mod 16),    s_2(n) = number of 1 bits of n   (the +-1 Thue-Morse sequence),
equivalently the 2-adic Lucas congruences a(2n) == a(n), a(2n+1) == -a(n) (mod 16).
Part 1: direct exact summation, 0 <= n <= NMAX1 (default 600).
Part 2: exact stepping of the order-2 recurrence guessed from the first 330 terms (areas/congruences/extend.py;
        every step checks that the division is exact), 0 <= n <= NMAX2 (default 100000).
Also prints the first n where the statement fails modulo 32 (it does: the modulus 16 is sharp).
usage: python areas/congruences/check_S5-0004.py [NMAX1] [NMAX2]"""
import sys
from math import comb
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1])); sys.path.insert(0, str(HERE))
N1 = int(sys.argv[1]) if len(sys.argv) > 1 else 600
N2 = int(sys.argv[2]) if len(sys.argv) > 2 else 100000
tm = lambda n: (-1) ** bin(n).count("1")
A = [sum((-1) ** k * comb(n, k) ** 2 * comb(2 * k, k) for k in range(n + 1)) for n in range(N1 + 1)]
print("a(0..9) =", A[:10])
bad = next((n for n in range(N1 + 1) if (A[n] - tm(n)) % 16), None)
bad32 = next((n for n in range(N1 + 1) if (A[n] - tm(n)) % 32), None)
print(f"direct: 0 <= n <= {N1}: first failure mod 16: {bad};  first failure mod 32: n = {bad32} (a = {A[bad32]})")
import extend
badr = None
for n, a in extend.stepper("B(2,0,1,-1)", N2):
    if n <= N1: assert a == A[n]
    if (a - tm(n)) % 16:
        badr = n; break
print("recurrence used:", {k: v for k, v in extend.get_rec('B(2,0,1,-1)').items() if k in ('order', 'degree', 'polys')})
print(f"recurrence: 0 <= n <= {N2}: first failure mod 16: {badr}")
print("RESULT:", bad is None and badr is None)
