"""Zoo of combinatorial integer sequences (exact), each as a function N -> list of the first N terms."""
from math import comb, factorial
from fractions import Fraction
from functools import lru_cache


def _from_rec(init, step, N):
    a = list(init)
    while len(a) < N:
        a.append(step(a, len(a)))
    return a[:N]


def catalan(N): return [comb(2 * n, n) // (n + 1) for n in range(N)]
def cbinom(N): return [comb(2 * n, n) for n in range(N)]
def cbinom_odd(N): return [comb(2 * n + 1, n) for n in range(N)]
def midbinom(N): return [comb(n, n // 2) for n in range(N)]
def motzkin(N): return _from_rec([1, 1], lambda a, n: ((2 * n + 1) * a[n - 1] + (3 * n - 3) * a[n - 2]) // (n + 2), N)
def ctrinom(N): return _from_rec([1, 1], lambda a, n: ((2 * n - 1) * a[n - 1] + 3 * (n - 1) * a[n - 2]) // n, N)
def schroeder(N): return _from_rec([1, 2], lambda a, n: (3 * (2 * n - 1) * a[n - 1] - (n - 2) * a[n - 2]) // (n + 1), N)
def lschroeder(N): return [1] + [x // 2 for x in schroeder(N)[1:]]
def delannoy(N): return _from_rec([1, 3], lambda a, n: (3 * (2 * n - 1) * a[n - 1] - (n - 1) * a[n - 2]) // n, N)
def fine(N):
    c = catalan(N + 1); f = [1, 0]
    while len(f) < N: f.append((c[len(f)] - f[-1]) // 2) if False else f.append(0)
    # Fine numbers: 2*F(n) + F(n-1) = C(n)
    f = [1]
    for n in range(1, N): f.append((c[n] - f[n - 1]) // 2)
    return f
def riordan(N):
    m = motzkin(N + 1); r = [1]
    for n in range(1, N): r.append(m[n - 1] - r[n - 1])   # M(n-1) = R(n) + R(n-1)
    return r
def bell(N):
    row = [1]; out = [1]
    while len(out) < N:
        new = [row[-1]]
        for x in row: new.append(new[-1] + x)
        row = new; out.append(row[0])
    return out
def invol(N): return _from_rec([1, 1], lambda a, n: a[n - 1] + (n - 1) * a[n - 2], N)
def zigzag(N):
    # Euler zigzag numbers via Seidel / boustrophedon
    out = [1]; row = [1]
    while len(out) < N:
        new = [0]
        for x in reversed(row): new.append(new[-1] + x)
        row = new; out.append(row[-1])
    return out
def secant(N): return zigzag(2 * N)[0::2]
def tangent(N): return zigzag(2 * N + 1)[1::2]
def fact(N): return [factorial(n) for n in range(N)]
def dfact(N): return _from_rec([1], lambda a, n: a[-1] * (2 * n - 1), N)
def derange(N): return _from_rec([1, 0], lambda a, n: (n - 1) * (a[n - 1] + a[n - 2]), N)
def fubini(N):
    a = [1]
    for n in range(1, N): a.append(sum(comb(n, k) * a[n - k] for k in range(1, n + 1)))
    return a
def apery3(N): return [sum(comb(n, k) ** 2 * comb(n + k, k) ** 2 for k in range(n + 1)) for n in range(N)]
def apery2(N): return [sum(comb(n, k) ** 2 * comb(n + k, k) for k in range(n + 1)) for n in range(N)]
def franel(N): return [sum(comb(n, k) ** 3 for k in range(n + 1)) for n in range(N)]
def domb(N): return [sum(comb(n, k) ** 2 * comb(2 * k, k) * comb(2 * n - 2 * k, n - k) for k in range(n + 1)) for n in range(N)]
def binom3(N): return [comb(3 * n, n) for n in range(N)]
def tern(N): return [comb(3 * n, n) // (2 * n + 1) for n in range(N)]
def binom4(N): return [comb(4 * n, 2 * n) for n in range(N)]
def quat(N): return [comb(4 * n, n) // (3 * n + 1) for n in range(N)]
def nn(N): return [1] + [n ** n for n in range(1, N)]
def cayley(N): return [(n + 1) ** (n - 1) if n else 1 for n in range(N)]
def syt4(N):
    c = catalan(N + 2); return [c[(n + 1) // 2] * c[n // 2 + 1] for n in range(N)]   # A005817
def baxter(N):
    return [sum(comb(n + 1, k - 1) * comb(n + 1, k) * comb(n + 1, k + 1) for k in range(1, n + 1)) // (comb(n + 1, 1) * comb(n + 1, 2)) if n else 1 for n in range(N)]
def danimals(N): return _from_rec([1, 1, 2], lambda a, n: (2 * n * a[n - 1] + 3 * (n - 2) * a[n - 2]) // n, N)  # A005773
def genocchi(N):
    # unsigned Genocchi numbers G(2n), n>=1: 1,1,3,17,155,... via tangent numbers: G_{2n} = n*T_n/4^{n-1}... use Seidel
    t = tangent(N + 1)
    return [(n + 1) * t[n] // 2 ** (2 * n) for n in range(N)]
def partitions(N):
    p = [1] + [0] * (N - 1)
    for k in range(1, N):
        for n in range(k, N): p[n] += p[n - k]
    return p
def catsq_conv(N): return [comb(2 * n, n) * comb(2 * n + 2, n + 1) // (n + 1) // (n + 2) * 1 for n in range(N)]  # C(n)C(n+1)
def super_cat(N): return [factorial(2 * n) * 6 // (factorial(n) * factorial(n + 2)) if True else 0 for n in range(N)]  # 6(2n)!/(n!(n+2)!)
def gessel(N): return [comb(2 * n, n) * comb(2 * n + 2, n + 1) * 2 // ((n + 1) * (n + 2)) * 0 + 16 ** n * 0 + 1 for n in range(N)]
def narayana3(N):
    # sum_k N(n,k) 3^k  (A047891-like), n>=0
    out = [1]
    for n in range(1, N): out.append(sum(comb(n, k) * comb(n, k - 1) // n * 3 ** k for k in range(1, n + 1)))
    return out
def cdel3(N): return [sum(comb(n, k) * comb(n + k, k) * 2 ** k for k in range(n + 1)) for n in range(N)]  # Legendre P_n(5)
def harm_like(N): return [sum(comb(n, k) ** 2 * comb(2 * k, k) for k in range(n + 1)) for n in range(N)]  # A002893
def a2895(N): return [sum(comb(n, k) ** 4 for k in range(n + 1)) for n in range(N)]
def stir_central(N): return [comb(2 * n, n) * comb(3 * n, n) for n in range(N)]  # (3n)!/n!^3
def fuss3(N): return [comb(3 * n + 1, n) // (3 * n + 1) * 1 if True else 0 for n in range(N)]
def fib(N): return _from_rec([1, 1], lambda a, n: a[-1] + a[-2], N)
def schr_hex(N):  # hex numbers / tree-like polyhexes: A002212
    return _from_rec([1, 1], lambda a, n: (3 * (2 * n - 1) * a[n - 1] - 5 * (n - 2) * a[n - 2]) // (n + 1), N)
def pfaff_alt(N):  # ASM numbers
    out = []
    for n in range(N):
        num = 1; den = 1
        for k in range(n):
            num *= factorial(3 * k + 1); den *= factorial(n + k)
        out.append(num // den)
    return out

ZOO = dict(catalan=catalan, cbinom=cbinom, cbinom_odd=cbinom_odd, midbinom=midbinom, motzkin=motzkin, ctrinom=ctrinom,
           schroeder=schroeder, lschroeder=lschroeder, delannoy=delannoy, fine=fine, riordan=riordan, bell=bell,
           invol=invol, zigzag=zigzag, secant=secant, tangent=tangent, fact=fact, dfact=dfact, derange=derange,
           fubini=fubini, apery3=apery3, apery2=apery2, franel=franel, domb=domb, binom3=binom3, tern=tern,
           binom4=binom4, quat=quat, nn=nn, cayley=cayley, syt4=syt4, baxter=baxter, danimals=danimals,
           genocchi=genocchi, partitions=partitions, narayana3=narayana3, cdel3=cdel3, a2893=harm_like,
           a2895=a2895, trinomcoef=stir_central, schr_hex=schr_hex, asm=pfaff_alt)

CHECK = dict(catalan=[1, 1, 2, 5, 14, 42], motzkin=[1, 1, 2, 4, 9, 21, 51], ctrinom=[1, 1, 3, 7, 19, 51],
             schroeder=[1, 2, 6, 22, 90, 394], delannoy=[1, 3, 13, 63, 321], fine=[1, 0, 1, 2, 6, 18, 57],
             riordan=[1, 0, 1, 1, 3, 6, 15, 36], bell=[1, 1, 2, 5, 15, 52, 203], invol=[1, 1, 2, 4, 10, 26, 76],
             zigzag=[1, 1, 1, 2, 5, 16, 61, 272], secant=[1, 1, 5, 61, 1385], tangent=[1, 2, 16, 272, 7936],
             derange=[1, 0, 1, 2, 9, 44], fubini=[1, 1, 3, 13, 75, 541], apery3=[1, 5, 73, 1445],
             apery2=[1, 3, 19, 147, 1251], franel=[1, 2, 10, 56, 346], domb=[1, 4, 28, 256, 2716],
             tern=[1, 1, 3, 12, 55, 273], syt4=[1, 1, 2, 4, 10, 25, 70, 196], baxter=[1, 1, 2, 6, 22, 92, 422],
             danimals=[1, 1, 2, 5, 13, 35, 96], genocchi=[1, 1, 3, 17, 155, 2073], partitions=[1, 1, 2, 3, 5, 7, 11],
             lschroeder=[1, 1, 3, 11, 45, 197], schr_hex=[1, 1, 3, 10, 36, 137, 543], asm=[1, 1, 2, 7, 42, 429],
             narayana3=[1, 3, 12, 57, 300], dfact=[1, 1, 3, 15, 105], quat=[1, 1, 4, 22, 140])

if __name__ == "__main__":
    for k, v in CHECK.items():
        got = ZOO[k](len(v))
        assert got == v, (k, got, v)
    print("zoo ok", len(ZOO))
