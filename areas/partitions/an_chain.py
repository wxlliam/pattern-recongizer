"""Chain-sum identity (*) behind GEN(m,k), tested with generic exponents.
LHS = sum over chains 0 < S_1 < ... < S_r (steps <= m-1, also S_1 <= m-1) of prod u(S_t),  u(S) = z/(1-z), z = q^phi(S)
RHS = prod over S not divisible by m of 1/(1 - q^phi(S)),   phi(m*i + rho) = e_rho + E*i   (e_0 = 0).
GEN(m,k) is the case e_rho = rho, E = m*k."""
import sys, itertools

def check(m, e, E, N):
    def phi(S):
        return e[S % m] + E * (S // m)
    # polys as lists mod q^(N+1)
    def mul_u(p, d):          # multiply p by q^d/(1-q^d)
        out = [0] * (N + 1)
        for i in range(d, N + 1):
            out[i] = p[i - d] + out[i - d]
        return out
    A = {0: [1] + [0] * N}
    L = [1] + [0] * N
    S = 1
    while True:
        d = phi(S)
        if d > N and all(phi(S + j) > N for j in range(m)):
            break
        acc = [0] * (N + 1)
        for Sp in range(max(0, S - m + 1), S):
            if Sp in A:
                for i, v in enumerate(A[Sp]):
                    acc[i] += v
        A[S] = mul_u(acc, d) if d <= N else [0] * (N + 1)
        for i, v in enumerate(A[S]):
            L[i] += v
        S += 1
    R = [1] + [0] * N
    S = 1
    while phi(S) <= N or any(phi(S + j) <= N for j in range(m)):
        if S % m and phi(S) <= N:
            d = phi(S)
            for i in range(d, N + 1):
                R[i] += R[i - d]
        S += 1
    bad = next((n for n in range(N + 1) if L[n] != R[n]), None)
    return bad

N = 80
print("GEN exponents m=3: e=(0,1,2), E=9 :", check(3, [0, 1, 2], 9, N))
for m, e, E in [(3, [0, 1, 5], 7), (3, [0, 4, 1], 6), (3, [0, 2, 3], 5), (4, [0, 1, 3, 4], 9), (4, [0, 5, 1, 2], 4), (5, [0, 3, 1, 4, 2], 7), (2, [0, 3], 5),
                (3, [0, 1, 1], 2), (3, [0, 1, 2], 1)]:
    print(m, e, E, "first mismatch:", check(m, e, E, N))
