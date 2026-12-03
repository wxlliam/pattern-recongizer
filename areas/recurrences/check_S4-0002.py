"""S4-0002: a nested recurrence whose solution is a sqrt(2) Beatty sequence.

Claim.  a(1) = a(2) = a(3) = 2 and a(n) = a(a(n-3)) + a(n-1-a(n-2)) for n >= 4.
Then a(n) = 2*(n - floor(n/sqrt(2))) for every n >= 1   (floor(n/sqrt 2) = isqrt(n*n // 2); n - floor(n/sqrt 2) is OEIS A194920).

Usage: python check_S4-0002.py [N=1000000]
"""
import sys
from math import isqrt

def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10**6
    a = [0, 2, 2, 2]
    for n in range(4, N + 1):
        i, j = a[n - 3], n - 1 - a[n - 2]
        assert 1 <= i < n and 1 <= j < n, f"recurrence undefined at n={n}"
        a.append(a[i] + a[j])
    bad = next((n for n in range(1, N + 1) if a[n] != 2 * (n - isqrt(n * n // 2))), None)
    print("a(1..40) =", a[1:41])
    print("2*(n - floor(n/sqrt2)), n=1..40 =", [2 * (n - isqrt(n * n // 2)) for n in range(1, 41)])
    print(f"well defined and equal to the closed form for n = 1..{N}: first failure {bad}")
    print("ALL OK" if bad is None else "FAILED")

if __name__ == "__main__":
    main()
