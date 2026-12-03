"""Trinomial analogue of the Mills-Robbins-Rumsey determinant (S2-0050):
     M_n = det[ t(i+j, 2i-j) ]_{0<=i,j<n},   t(m,p) = [z^p] (1 + 2z + 2z^2)^m   (0 if p < 0 or p > 2m).
Claim tested: every prime factor of M_n is < 6n, for all n <= NMAX.  Prints the terms, their factorisations, and the largest prime.
Also re-examines the other scan-D sequences that fail the tighter bound 4n+12 (they are listed with their largest prime).
Usage: .venv/bin/python areas/round/wave2/check_mrr.py [NMAX=40]"""
import sys
import flint
def trinomial_rows(b, d, M):
    out = [[1]]
    for m in range(1, M + 1):
        prev = out[-1]; cur = [0] * (2 * m + 1)
        for k, v in enumerate(prev):
            cur[k] += v; cur[k + 1] += b * v; cur[k + 2] += d * v
        out.append(cur)
    return out
def factor(v, bound=100000):
    v = abs(v); f = {}; p = 2
    while p <= bound and v > 1:
        while v % p == 0: v //= p; f[p] = f.get(p, 0) + 1
        p += 1 if p == 2 else 2
    return f, v
def seq(b, d, al, be, g1, g2, s, e0, NMAX):
    R = trinomial_rows(b, d, (al + be) * NMAX + e0 + 2)
    t = lambda m, p: R[m][p] if (m >= 0 and 0 <= p <= 2 * m) else 0
    return [int(flint.fmpz_mat(n, n, [t(al * i + be * j + e0, al * i + be * j + e0 + g1 * i + g2 * j + s) for i in range(n) for j in range(n)]).det()) for n in range(1, NMAX + 1)]
def main(NMAX=40):
    v = seq(2, 2, 1, 1, 1, -2, 0, 0, NMAX)
    print("M_n, n = 1..8:", v[:8])
    worst = 0
    for n, x in enumerate(v, 1):
        f, rest = factor(x)
        assert rest == 1 and max(f, default=1) < 6 * n + (6 if n == 1 else 0), ("fails", n, max(f), rest)
        worst = max(worst, max(f, default=1) / n)
        if n <= 10 or n == NMAX: print(n, " ".join(f"{p}^{e}" if e > 1 else str(p) for p, e in sorted(f.items())))
    print(f"all prime factors of M_n are < 6n for n = 2..{NMAX}; largest ratio (largest prime)/n = {worst:.2f}; M_{NMAX} has {len(str(abs(v[-1])))} digits")
    others = {"[z^(3i)] P^(i+j) (g=(2,-1))": (2, 2, 1, 1, 2, -1, 0, 0), "(2,2) al,be=(1,0) g=(2,-1) s=1 e0=2": (2, 2, 1, 0, 2, -1, 1, 2), "(2,2) (2,1) g=(1,1) s=-1 e0=1": (2, 2, 2, 1, 1, 1, -1, 1),
              "(2,2) (2,1) g=(-1,-1) s=1 e0=1": (2, 2, 2, 1, -1, -1, 1, 1), "(1,2) (1,0) g=(0,1) s=1 e0=2": (1, 2, 1, 0, 0, 1, 1, 2), "(1,2) (2,1) g=(1,1) s=-1 e0=0": (1, 2, 2, 1, 1, 1, -1, 0)}
    for name, par in others.items():
        w = seq(*par, min(NMAX, 30)); big = []
        for n, x in enumerate(w, 1):
            f, rest = factor(x)
            big.append(max(max(f, default=1), rest))
        print(f"{name}: largest prime factor for n = 10..20: {big[9:20]}")
if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
