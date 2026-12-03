"""Numerical check of the key step in proofs/S1-0001.md and proofs/S1-0002.md.

After conjugation, the generating function of a gap-matrix rule with D[a][a] = 0 is
    1/(q^m;q^m)_inf * W,   W = sum over finitely supported sequences (rho_j)_{j>=1} in Z/m of q^{sum_j j * D[rho_{j+1}][rho_j]}.
Checks, as truncated power series:
  cyclic family : W = prod_{i=1}^{m-1} 1/(q^{r_i}; q^M)_inf
  linear family : W = prod_{j>=1} sum_{rho=0}^{m-1} q^{rho (mK(j-1)+1)}
Usage: python an_proof.py [N=120]
"""
import random, sys
N = int(sys.argv[1]) if len(sys.argv) > 1 else 120

def W(D, m):
    # transfer from j = N down to 1; state = rho_{j+1}; start in state 0
    st = [[0] * (N + 1) for _ in range(m)]
    st[0][0] = 1
    for j in range(N, 0, -1):
        new = [[0] * (N + 1) for _ in range(m)]
        for a in range(m):
            va = st[a]
            for b in range(m):
                sh = j * D[a][b]
                if sh > N: continue
                nb = new[b]
                for n in range(N + 1 - sh):
                    if va[n]: nb[n + sh] += va[n]
        st = new
    return [sum(st[a][n] for a in range(m)) for n in range(N + 1)]

def mul_geo(c, e):       # multiply by 1/(1-q^e)
    for n in range(e, N + 1): c[n] += c[n - e]

ok = True
rng = random.Random(7)
for t in range(12):
    m = rng.choice([2, 3, 4, 5]); K = rng.choice([1, 2, 3]); M = m * K
    r = [0] + [j + m * rng.randrange(K) for j in range(1, m)]
    D = [[(r[b] - r[a]) % M for b in range(m)] for a in range(m)]
    P = [1] + [0] * N
    for i in range(1, m):
        for e in range(r[i], N + 1, M): mul_geo(P, e)
    good = W(D, m) == P; ok &= good
    print("cyclic", m, M, r, good)
for m in range(2, 6):
    for K in range(1, 4):
        c = m * K - 1
        D = [[c * a + b for b in range(m)] for a in range(m)]
        # note D[a][a] != 0 here; the transfer weight is still q^{j D[rho_{j+1}][rho_j]} (see proofs/S1-0002.md)
        P = [1] + [0] * N
        for j in range(1, N + 2):
            e = m * K * (j - 1) + 1
            if e > N: break
            Q = [0] * (N + 1)
            for rho in range(m):
                for n in range(N + 1 - rho * e): Q[n + rho * e] += P[n]
            P = Q
        good = W(D, m) == P; ok &= good
        print("linear", m, K, good)
print("all ok:", ok)
