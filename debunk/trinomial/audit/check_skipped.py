"""Which (triangle, p) with p | 2N admit an embedding Q(b,c) -> Q_p at all?
Q(b,c) is abelian (inside Q(zeta_M), M = 2N).  For M = p^a m (p not dividing m) the decomposition group of p is
{ s mod M : s mod m in <p mod m> }; an embedding Q(b,c) -> Q_p exists iff that group fixes b and c."""
import sys
sys.path.insert(0, 'debunk/trinomial/audit')
from math import gcd
from fractions import Fraction
from check_B import Cyc, is_rat
from sympy import primerange

Ns = [5, 7, 8, 9, 10, 11, 12, 13, 15, 16, 18, 20, 24, 30]
seen = set(); out = {}
for N in Ns:
    K = Cyc(N); M = K.M
    units = [a for a in range(1, M) if gcd(a, M) == 1]
    for k1 in range(1, N):
        for k2 in range(k1, N):
            if k1 + k2 >= N: break
            tri = tuple(sorted((Fraction(k1, N), Fraction(k2, N)))) + (Fraction(N - k1 - k2, N),)
            if tri in seen: continue
            seen.add(tri)
            u, v, b, c, D = K.triangle(k1, k2)
            if is_rat(b) and is_rat(c): continue
            for p in primerange(3, 200):
                if M % p == 0:
                    m = M
                    while m % p == 0: m //= p
                    gen = set(); x = 1
                    while True:
                        gen.add(x % m if m > 1 else 0); x = x * p % m if m > 1 else 0
                        if (x % m if m > 1 else 0) in gen: break
                    dec = [a for a in units if (a % m if m > 1 else 0) in gen]
                else:
                    dec = []; x = p % M
                    while x not in dec:
                        dec.append(x); x = x * p % M
                fixed = all(K.sigma(a, b) == b and K.sigma(a, c) == c for a in dec)
                key = ('p|2N' if M % p == 0 else 'p∤2N', 'p=3' if p == 3 else 'p>=5', 'embedding exists' if fixed else 'no embedding')
                out[key] = out.get(key, 0) + 1
                if fixed and M % p == 0:
                    print("embedding exists with p | 2N:", N, k1, k2, p)
for k in sorted(out): print(k, out[k])
