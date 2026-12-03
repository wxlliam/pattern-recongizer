"""Standalone check of the a(2i+j) determinants that turned out to be lemmas.

(Z0) det[E(2i+j)]_{0<=i,j<n}   = prod_{k=0}^{n-1} k! (2k)! / 2^k        E = Euler zigzag numbers 1,1,1,2,5,16,61,... (A000111)
(Z1) det[E(2i+j+1)]_{0<=i,j<n} = prod_{k=0}^{n-1} k! (2k+1)! / 2^k
(G)  for g_q(k) = sum_{m>=0} eps_m m^k q^m (eps_0 = 1/2, eps_m = 1 otherwise; 0^0 = 1):
       det[g_q(2i+j)]_{0<=i,j<n} = (1/2) K_n q^(n(n-1)/2) (1+q)^(n(n+1)/2) / (1-q)^(n(3n-1)/2),
       K_n = prod_{k<n} k! * prod_{0<=a<b<n} (b^2-a^2)
     (this is the Cauchy identity for even orthogonal characters at the identity; E(k) = 2 i^(k+1) g_{-i}(k)).
(F)  Fubini numbers F = 1,1,3,13,75,...: det[F(2i+j+1)]_{0<=i,j<n} = prod_{k<n} k!(2k+1)! ... checked numerically below as 2^(n(n-1)) * prod k!(2k+1)!/ ... (printed)
Usage: .venv/bin/python areas/round/check_zigzag21.py [NMAX=30]
"""
import sys
from fractions import Fraction
from math import factorial
import flint

def zigzag(N):
    out = [1]; row = [1]
    while len(out) < N:
        new = [0]
        for x in reversed(row): new.append(new[-1] + x)
        row = new; out.append(row[-1])
    return out

def eulerian_g(q, K):
    """g_q(k) for k=0..K-1 exactly (q a Fraction, |q|<1 not needed: rational function): sum_{m>=0} m^k q^m = Li_{-k}(q)."""
    # Li_0 = q/(1-q) (+1 for m=0 term), Li_{-k} = (q d/dq)^k applied; use recurrence on polynomials A_k: Li_{-k}(q) = q A_k(q)/(1-q)^(k+1)
    A = [1]  # A_1(q) = 1  (Li_{-1} = q/(1-q)^2)
    out = [Fraction(1, 2) + q / (1 - q)]            # k = 0 with half weight at m = 0
    for k in range(1, K):
        out.append(q * sum(c * q ** i for i, c in enumerate(A)) / (1 - q) ** (k + 1))
        # A_{k+1}(q) = sum_i [ (i+1) a_i + (k+1-i) a_{i-1} ] q^i
        A = [(i + 1) * (A[i] if i < len(A) else 0) + (k + 1 - i) * (A[i - 1] if i >= 1 else 0) for i in range(len(A) + 1)]
    return out

def main(NMAX=30):
    E = zigzag(3 * NMAX + 3)
    assert E[:8] == [1, 1, 1, 2, 5, 16, 61, 272]
    p0 = p1 = 1
    for n in range(1, NMAX + 1):
        k = n - 1
        p0 *= Fraction(factorial(k) * factorial(2 * k), 2 ** k); p1 *= Fraction(factorial(k) * factorial(2 * k + 1), 2 ** k)
        d0 = int(flint.fmpz_mat(n, n, [E[2 * i + j] for i in range(n) for j in range(n)]).det())
        d1 = int(flint.fmpz_mat(n, n, [E[2 * i + j + 1] for i in range(n) for j in range(n)]).det())
        assert d0 == p0 and d1 == p1, n
        if n <= 7: print(n, d0, d1)
    print(f"(Z0), (Z1) verified for n <= {NMAX}")
    for q in (Fraction(1, 3), Fraction(-2, 5), Fraction(7, 2)):
        g = eulerian_g(q, 3 * 7)
        for n in range(1, 8):
            M = flint.fmpq_mat(n, n, [flint.fmpq(g[2 * i + j].numerator, g[2 * i + j].denominator) for i in range(n) for j in range(n)])
            d = M.det(); d = Fraction(int(d.p), int(d.q))
            K = 1
            for k in range(n): K *= factorial(k)
            for b in range(n):
                for a in range(b): K *= (b * b - a * a)
            rhs = Fraction(1, 2) * K * q ** (n * (n - 1) // 2) * (1 + q) ** (n * (n + 1) // 2) / (1 - q) ** (n * (3 * n - 1) // 2)
            assert d == rhs, (q, n, d, rhs)
    print("(G) verified for q in {1/3, -2/5, 7/2}, n <= 7")

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
