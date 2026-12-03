"""Scan: for which integers (b,c) does  sum_{n=0}^{p-1} T_n(b,c) == (((b-1)^2-4c) | p)  (mod p^2)
hold for every prime p in the range (p not dividing 2c((b-1)^2-4c))?   T_n(b,c) = [t^n](t^2+b t+c)^n.
usage: explore_trinomial.py [pmax=100] [box=12]"""
import sys
sys.path.insert(0, ".")
from hunter.detect import congr

def T_list(b, c, N):
    T = [1, b]
    d = b * b - 4 * c
    for n in range(1, N):
        T.append(((2 * n + 1) * b * T[n] - n * d * T[n - 1]) // (n + 1))
    return T

if __name__ == "__main__":
    pmax = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    box = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    P = [p for p in congr.primes_upto(pmax) if p >= 5]
    good, tried = [], 0
    for b in range(-box, box + 1):
        for c in range(-box, box + 1):
            if c == 0:
                continue
            D = (b - 1) ** 2 - 4 * c
            if D == 0:
                continue
            tried += 1
            T = T_list(b, c, P[-1])
            ok, used = True, 0
            for p in P:
                if (2 * c * D) % p == 0:
                    continue
                used += 1
                if (sum(T[:p]) - congr.legendre(D, p)) % (p * p):
                    ok = False
                    break
            if ok and used >= 8:
                good.append((b, c, D, used))
    print("tried", tried, "pairs; primes up to", P[-1])
    for g in good:
        b, c, D, used = g
        print(f"b={b:3d} c={c:3d}  (b-1)^2-4c={D:4d}  (b-1)^2/c={(b-1)**2/c:.4f}  b^2-4c={b*b-4*c}  primes used {used}")
