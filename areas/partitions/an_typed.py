"""Typed cyclic gap family (extension of S1-0001): classes 1..m-1 are 'weak' (parts may repeat, D[a][a] = 0) or
'strict' (two consecutive parts of the class differ by >= M, D[a][a] = M); D[a][b] = (r_b - r_a) mod M for a != b.
Conjectured generating function: 1/(q^m;q^m)_inf * prod_{weak a} 1/(q^{r_a};q^M)_inf * prod_{strict a} (-q^{r_a};q^M)_inf.
Usage: python an_typed.py [N=200] [trials=60]"""
import random, sys
import gapdp
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
trials = int(sys.argv[2]) if len(sys.argv) > 2 else 60
rng = random.Random(11)
fails = 0
for t in range(trials):
    m = rng.choice([2, 3, 4, 5]); K = rng.choice([1, 2, 3, 4]); M = m * K
    r = [0] + [j + m * rng.randrange(K) for j in range(1, m)]
    strict = [False] + [rng.random() < 0.5 for _ in range(1, m)]
    D = [[(r[b] - r[a]) % M if a != b else (M if strict[a] else 0) for b in range(m)] for a in range(m)]
    A = gapdp.count(D, m, N)
    P = [1] + [0] * N
    for i in range(1, N + 1):
        a = next((a for a in range(1, m) if i % M == r[a]), None)
        if i % m == 0 or (a is not None and not strict[a]):
            for n in range(i, N + 1): P[n] += P[n - i]
        elif a is not None:
            for n in range(N, i - 1, -1): P[n] += P[n - i]
    bad = next((n for n in range(N + 1) if A[n] != P[n]), None)
    fails += bad is not None
    if t < 6 or bad is not None:
        print(m, M, r, ["S" if s else "w" for s in strict[1:]], "ok" if bad is None else f"FAILS at {bad}")
print(trials, "instances to n =", N, "failures:", fails)
