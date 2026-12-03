# Mechanical check of every step of proof.md (it is not part of the proof; the proof is by hand).
#  (1) the exact algebraic constants used in the case table (sympy, exact in Q(sqrt2));
#  (2) the reduction f(m1)+f(m2)-f(n) = 2*(2*e2-2*e3-3-A-B) and the case table for (e3,e2,A,B),
#      checked against brute-force exact integer arithmetic for 4 <= n <= N;
#  (3) well-definedness bounds 1 <= m1 <= n-1, 1 <= m2 <= n-1;
#  (4) side observation: seed (1,2,1) in the same recurrence gives c(n) = 2*floor((n+1)/sqrt2) - n.
import sys
from math import isqrt
import sympy as sp

N = int(float(sys.argv[1])) if len(sys.argv) > 1 else 2_000_000

# ---- (1) constants
r2 = sp.sqrt(2); sig = 1 / r2
c1 = 3 * sig - 2; c2 = r2 - 1
chk = {
    '(2+r2)*c1 = r2-1': sp.simplify((2 + r2) * c1 - (r2 - 1)),
    '(1+r2)*c1 = 1-sig': sp.simplify((1 + r2) * c1 - (1 - sig)),
    '(2+r2)*c2 = r2': sp.simplify((2 + r2) * c2 - r2),
    '(1+r2)*c2 = 1': sp.simplify((1 + r2) * c2 - 1),
    '(2+r2)*sig = 1+r2': sp.simplify((2 + r2) * sig - (1 + r2)),
    '(1+r2)*sig = 1+sig': sp.simplify((1 + r2) * sig - (1 + sig)),
}
for k, v in chk.items():
    assert v == 0, k
assert 0 < c1 < c2 < sig < 1
print('constants ok:', ', '.join(chk))

# exact evaluation of the four table rows at interval endpoints (open/closed as in proof.md)
x = sp.symbols('x')
rows = [  # (lo, hi, e3, e2, A, B)
    (sp.Integer(0), c1, -3, -2, 0, -1),
    (c1, c2, -2, -2, -1, -2),
    (c2, sig, -2, -1, 0, -1),
    (sig, sp.Integer(1), -2, -1, 1, -2),
]
for lo, hi, e3, e2, A, B in rows:
    Aexpr = (2 + r2) * x - r2 * (3 + e3)
    Bexpr = (2 * e2 + 3) * sig - (1 + r2) * x
    # Aexpr increasing, Bexpr decreasing in x: range on (lo,hi) is the open interval between endpoint values
    Alo, Ahi = sp.simplify(Aexpr.subs(x, lo)), sp.simplify(Aexpr.subs(x, hi))
    Bhi, Blo = sp.simplify(Bexpr.subs(x, lo)), sp.simplify(Bexpr.subs(x, hi))
    assert Alo >= A and Ahi <= A + 1, (lo, hi, Alo, Ahi)
    assert Blo >= B and Bhi <= B + 1, (lo, hi, Blo, Bhi)
    assert A + B == 2 * e2 - 2 * e3 - 3
    print(f'row x in ({lo},{hi}): A-expr in ({Alo},{Ahi}) -> A={A};  B-expr in ({Blo},{Bhi}) -> B={B};  A+B={A+B} = 2e2-2e3-3')

# ---- (2),(3) brute force
K = lambda m: isqrt(m * m // 2) if m >= 0 else -isqrt((m * m - 1) // 2) - 1   # floor(m/sqrt2), any integer m
assert all(K(-m) == -K(m) - 1 for m in range(1, 1000))
f = lambda m: 2 * (m - K(m))
table = {(-3, -2, 0): (0, -1), (-2, -2, 0): (-1, -2), (-2, -1, 0): (0, -1), (-2, -1, 1): (1, -2)}
seen = {}
for n in range(4, N + 1):
    k = K(n)
    e3 = K(n - 3) - k; e2 = K(n - 2) - k
    big = 1 if K(n - 1) == k else 0          # x > sigma  <=>  floor((n-1)sigma) = k
    m1 = f(n - 3); m2 = n - 1 - f(n - 2)
    assert m1 == 2 * (n - 3 - k - e3) and m2 == 2 * k + 2 * e2 + 3 - n
    assert 1 <= m1 <= n - 1 and 1 <= m2 <= n - 1, n
    A = K(m1) - (2 * k - n); B = K(m2) - (n - k)
    assert table[(e3, e2, big)] == (A, B), (n, e3, e2, big, A, B)
    assert f(m1) + f(m2) - f(n) == 2 * (2 * e2 - 2 * e3 - 3 - A - B) == 0, n
    seen[(e3, e2, big)] = seen.get((e3, e2, big), 0) + 1
print(f'reduction + case table + well-definedness verified for 4 <= n <= {N}; case counts {seen}')

# ---- (4) side observation (tested, not proved here)
M = min(N, 1_000_000)
c = [0, 1, 2, 1]
for n in range(4, M + 1):
    i1 = c[n - 3]; i2 = n - 1 - c[n - 2]
    assert 1 <= i1 < n and 1 <= i2 < n
    c.append(c[i1] + c[i2])
assert all(c[n] == 2 * K(n + 1) - n for n in range(1, M + 1))
print(f'side observation: seed (1,2,1) gives c(n) = 2*floor((n+1)/sqrt2) - n = n+2-a(n+1) for n <= {M}')
