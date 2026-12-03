"""Attack 2: step-by-step numerical audit of the stated proof (own code)."""
import itertools, random, sys
from collections import Counter
from attack1 import partitions, admissible, A_brute, B_count, all_r

def polymul(a, b, N):
    c = [0] * (N + 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                if i + j > N: break
                c[i + j] += x * y
    return c

def step1_bijection(N, m, M, r):
    """every admissible partition -> (rho, t) with m_j = g_j + m t_j, t_j >= 0; map injective;
    and conversely every (word, t) of weight n gives an admissible partition (checked by counting)."""
    seen = set(); cnt = Counter()
    for n in range(N + 1):
        for p in partitions(n):          # weakly decreasing pi_1 >= pi_2 >= ...
            if not admissible(p[::-1], m, M, r): continue
            pi = list(p) + [0]
            R = [r[x % m] for x in pi]
            t = []
            for j in range(len(p)):
                mj = pi[j] - pi[j + 1]
                g = (R[j] - R[j + 1]) % M
                assert (mj - g) % m == 0 and mj >= g, (p, j)
                t.append((mj - g) // m)
            # Abel summation / weight identity:  n = sum j*g_j + m*sum j*t_j ; sum j g_j = sum R_j + M*sum_{ascent} j
            sg = sum((j + 1) * ((R[j] - R[j + 1]) % M) for j in range(len(p)))
            assert sg == sum(R) + M * sum(j + 1 for j in range(len(p)) if R[j] < R[j + 1])
            assert n == sg + m * sum((j + 1) * t[j] for j in range(len(p)))
            key = (tuple(R[:-1]), tuple(t))
            # strip trailing (R=0,t=0) is impossible since last part positive; key determines p
            assert key not in seen; seen.add(key)
            cnt[n] += 1
    return [cnt[n] for n in range(N + 1)]

def minimal_partitions(N, M, letters):
    """all 'words' R_1..R_l (R_l != 0), as minimal partitions pi_j = sum_{i>=j} (R_i - R_{i+1}) mod M, weight <= N.
    yields (weight, word-from-bottom)"""
    out = []
    def rec(top, total, word):
        out.append((total, tuple(word)))
        for a in letters:               # next letter above 'word[-1]'
            prev = word[-1] if word else 0
            val = top + ((a - prev) % M)
            if not word and a == 0: continue      # last (smallest) letter must be nonzero
            if val == 0: continue
            if total + val <= N:
                word.append(a); rec(val, total + val, word); word.pop()
    rec(0, 0, [])
    return out

def W_series(N, m, M, r):
    W = [0] * (N + 1)
    for wt, word in minimal_partitions(N, M, list(r)):
        W[wt] += 1
    return W

def qmultinomial(counts, N):
    # prod_{i=1..n}(1-Q^i) / prod over blocks prod (1-Q^i), as polynomial in Q truncated at N (exact via sequential q-binomials)
    def qbin(n, k):
        # Gaussian binomial via recurrence
        tab = [[None] * (k + 1) for _ in range(n + 1)]
        for a in range(n + 1):
            for b in range(min(a, k) + 1):
                if b == 0 or b == a: tab[a][b] = [1]
                else:
                    x = tab[a - 1][b - 1]; y = tab[a - 1][b]
                    z = [0] * max(len(x), len(y) + b)
                    for i, v in enumerate(x): z[i] += v
                    for i, v in enumerate(y): z[i + b] += v
                    tab[a][b] = z
        return tab[n][k]
    res = [1]; n = sum(counts)
    for c in counts:
        g = qbin(n, c); n -= c
        new = [0] * (len(res) + len(g) - 1)
        for i, x in enumerate(res):
            for j, y in enumerate(g): new[i + j] += x * y
        res = new
    return res

def step_macmahon(maxn, k):
    """finite-n statement used: over all words of length n with given content on alphabet {0<1<..<k},
    the generating function of sum of ascent positions (R_j<R_{j+1}, no ascent at n) is the Q-multinomial."""
    for n in range(1, maxn + 1):
        by = {}
        for w in itertools.product(range(k + 1), repeat=n):
            c = tuple(w.count(a) for a in range(k + 1))
            s = sum(j + 1 for j in range(n - 1) if w[j] < w[j + 1])
            by.setdefault(c, Counter())[s] += 1
        for c, d in by.items():
            g = qmultinomial(list(c), 10 ** 6)
            assert all(d[i] == g[i] for i in range(len(g))) and sum(d.values()) == sum(g), (n, c)
    return True

def product_side(N, m, M, r):
    c = [0] * (N + 1); c[0] = 1
    for j in range(1, m):
        for k in range(r[j], N + 1, M):
            for s in range(k, N + 1): c[s] += c[s - k]
    return c

def mult_m(N, m):
    c = [0] * (N + 1); c[0] = 1
    for k in range(m, N + 1, m):
        for s in range(k, N + 1): c[s] += c[s - k]
    return c

def keith_xiong_refined(N, M, S):
    """M-flat partitions (gaps and smallest part < M) with all parts in residues {0} u S, by residue-count vector,
    versus partitions into parts = s (mod M), s in S, by residue-count vector."""
    flat = Counter(); reg = Counter()
    for n in range(N + 1):
        for p in partitions(n):
            if all(x % M in S for x in p):
                reg[(n, tuple(sum(1 for x in p if x % M == s) for s in S))] += 1
            q = list(p) + [0]
            if all(q[i] - q[i + 1] < M for i in range(len(p))) and all(x % M in S or x % M == 0 for x in p):
                flat[(n, tuple(sum(1 for x in p if x % M == s) for s in S))] += 1
    return flat == reg

if __name__ == "__main__":
    random.seed(3)
    N1 = 24; N2 = 60
    inst = []
    for m in (2, 3, 4, 5):
        for k in (1, 2, 3, 4):
            rs = all_r(m, m * k)
            if len(rs) > 8: rs = random.sample(rs, 8)
            inst += [(m, m * k, r) for r in rs]
    for (m, M, r) in inst:
        a = step1_bijection(N1, m, M, r)            # steps 1,2 on every admissible partition
        W = W_series(N2, m, M, r)                   # word series by direct enumeration of minimal partitions
        assert polymul(mult_m(N1, m), W[:N1 + 1], N1) == a, ("factorisation", m, M, r)
        assert W == product_side(N2, m, M, r), ("W != product", m, M, r)
        assert polymul(mult_m(N2, m), W, N2) == B_count(N2, m, M, r)
    print("steps 1-2 (bijection, Abel, factorisation), W = product: OK on", len(inst), "instances; n<=%d / %d" % (N1, N2))
    print("MacMahon finite-n (ascent-position sum = Q-multinomial):", step_macmahon(8, 2), step_macmahon(6, 3), step_macmahon(5, 4))
    for (M, S) in [(4, (1,)), (4, (3,)), (6, (1, 2)), (6, (4, 5)), (6, (1, 5)), (9, (4, 8)), (9, (7, 2)), (8, (5, 2, 7)), (12, (1, 2, 3)), (5, (1, 2, 3, 4))]:
        assert keith_xiong_refined(26, M, S), (M, S)
    print("Keith-Xiong restricted to residue support S (refined by residue counts): OK")
