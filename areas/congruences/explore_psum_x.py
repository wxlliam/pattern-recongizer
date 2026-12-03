"""For which integers x does  sum_{n<p} sum_k C(n,k)^a C(n+k,k)^b x^k == (disc|p) (mod p^2) for all primes p?
(a,b) = (1,1): Delannoy polynomials D_n(x), disc = -x.   (a,b) = (2,0): disc = x(x-4).
Discovery range: primes 5 <= p < 200, x in [-24, 24]."""
import sys
from math import comb
sys.path.insert(0, ".")
from hunter.detect import congr

def psum(a, b, x, p, mod):
    tot = 0
    for n in range(p):
        cnk = cnpk = 1
        xp = 1
        s = 0
        for k in range(n + 1):
            s += (cnk ** a) * (cnpk ** b) * xp
            cnk = cnk * (n - k) // (k + 1)
            cnpk = cnpk * (n + k + 1) // (k + 1)
            xp = xp * x % mod
        tot += s
    return tot % mod

if __name__ == "__main__":
    P = [p for p in congr.primes_upto(int(sys.argv[1]) if len(sys.argv) > 1 else 200) if p >= 5]
    for (a, b, disc) in ((1, 1, lambda x: -x), (2, 0, lambda x: x * (x - 4))):
        good2, good1 = [], []
        for x in range(-24, 25):
            k2 = k1 = True
            for p in P:
                d = disc(x)
                if d % p == 0 or x % p == 0:
                    continue
                v = psum(a, b, x, p, p * p)
                t = congr.legendre(d, p)
                if (v - t) % p:
                    k1 = k2 = False
                    break
                if (v - t) % (p * p):
                    k2 = False
            if k1: good1.append(x)
            if k2: good2.append(x)
        print((a, b), "mod p for x in", good1)
        print((a, b), "mod p^2 for x in", good2)
