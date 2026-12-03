"""Referee audit of debunk/ascentsyt/proof.md.  Written from the proof text only.
Usage: check3.py [NMAX_sequences] [KMAX_cores]"""
import sys
from math import comb, factorial
from itertools import product
from fractions import Fraction
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 11
KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 6
fails = []
def check(c, msg):
    if not c:
        fails.append(msg)
        if len(fails) < 25: print("FAIL:", msg)
def cat(k): return comb(2 * k, k) // (k + 1)
def M(k): return cat(k) * cat(k + 2) - cat(k + 1) ** 2

# ---------- direct definition (no use of the proof) ----------
def is_ascent_seq(w):
    if w[0] != 0: return False
    asc = 0
    for i in range(1, len(w)):
        if w[i] < 0 or w[i] > 1 + asc: return False
        if w[i] > w[i - 1]: asc += 1
    return True
def avoids(w):
    n = len(w)
    for i in range(n - 2):
        if w[i] < w[i + 1] < w[i + 2]: return False
    for i in range(n - 1):
        if w[i] < w[i + 1]:
            for k in range(i + 2, n):
                if w[i] < w[k] < w[i + 1]: return False
    return True
def all_ascent_seqs(n):
    out = []
    def rec(w, asc):
        if len(w) == n: out.append(tuple(w)); return
        for v in range(0, asc + 2):
            rec(w + [v], asc + (1 if v > w[-1] else 0))
    rec([0], 0); return out
def avoiders(n):
    """DFS with pruning justified only by: a violation in a prefix is a violation in the word"""
    out = []
    def rec(w, asc):
        if len(w) == n: out.append(tuple(w)); return
        for v in range(0, asc + 2):
            w2 = w + [v]
            if avoids(w2): rec(w2, asc + (1 if v > w[-1] else 0))
    rec([0], 0); return out
def nasc(w): return sum(1 for i in range(len(w) - 1) if w[i] < w[i + 1])
def core(w):
    c = []
    for i in range(len(w) - 1):
        if w[i] < w[i + 1]: c += [w[i], w[i + 1]]
    return tuple(c)

# ---------- U_k straight from (U1)-(U3), by exhaustive search over all tuples ----------
def inU(c):
    k = len(c) // 2
    b = [None] + list(c[0::2]); cc = [None] + list(c[1::2])
    if k == 0: return True
    if b[1] != 0: return False
    for t in range(1, k + 1):
        if not (0 <= b[t] < cc[t] <= t): return False
    for t in range(1, k):
        if not b[t + 1] <= cc[t]: return False
    for t in range(1, k + 1):
        for s in range(1, t):
            if b[s] < b[t] < cc[s] or b[s] < cc[t] < cc[s]: return False
    return True
def U(k):
    out = []
    def rec(c, t):
        if t > k: out.append(tuple(c)); return
        for bb in range(0, t):
            for c2 in range(bb + 1, t + 1):
                c3 = c + [bb, c2]
                if inU(c3): rec(c3, t + 1)
    rec([], 1); return out
Uk = {k: U(k) for k in range(0, KMAX + 1)}
# for tiny k compare with a truly blind product enumeration
for k in range(0, 4):
    blind = [c for c in product(range(0, k + 1), repeat=2 * k) if inU(c)]
    check(sorted(blind) == sorted(Uk[k]), f"U_{k} blind enumeration")
for k in range(0, KMAX + 1):
    check(len(Uk[k]) == M(k), f"|U_{k}|={len(Uk[k])} != M_k={M(k)}")
print("|U_k|:", [len(Uk[k]) for k in range(KMAX + 1)], " M_k:", [M(k) for k in range(KMAX + 1)])

# ---------- Theorem by brute force; Step 1; Step 2 fibre counts ----------
for n in range(1, NMAX + 1):
    if n <= 8:
        full = [w for w in all_ascent_seqs(n) if avoids(w)]
        av = avoiders(n)
        check(sorted(full) == sorted(av), f"DFS pruning vs full filter n={n}")
    else: av = avoiders(n)
    check(all(is_ascent_seq(w) for w in av), f"asc seq n={n}")
    byk = {}; fibre = {}
    for w in av:
        k = nasc(w); byk[k] = byk.get(k, 0) + 1
        c = core(w); fibre[c] = fibre.get(c, 0) + 1
        check(len(c) == 2 * k, "core length")
        if k <= KMAX: check(inU(c), f"core not in U: {w} {c}")
    for k in range(0, n // 2 + 2):
        check(byk.get(k, 0) == comb(n, 2 * k) * M(k), f"W({n},{k})={byk.get(k,0)} vs {comb(n,2*k)*M(k)}")
    # every core has exactly C(n,2k) preimages (and every element of U_k with 2k<=n occurs)
    for k in range(0, min(KMAX, n // 2) + 1):
        for c in Uk[k]:
            check(fibre.get(c, 0) == comb(n, 2 * k), f"fibre n={n} core={c}: {fibre.get(c,0)} vs {comb(n,2*k)}")
    for c, v in fibre.items(): check(v == comb(n, len(c)), f"fibre(any) n={n} core={c}")
    tot = sum(comb(n, 2 * k) * M(k) for k in range(n // 2 + 1))
    check(len(av) == tot, f"a({n})")
    print(f"n={n}: a(n)={len(av)} formula={tot} by ascents={[byk.get(k,0) for k in range(n//2+1)]}")

# ---------- Step 2 internals: A_t, j_t, e_t, E = 2k+1, block description ----------
def allowed(c, t, v):
    return not any(c[2 * s] < v < c[2 * s + 1] for s in range(t))        # v in A_t
def weakly_dec_words(vals, length, first=None, last=None):
    """weakly decreasing words over the sorted list vals"""
    out = []
    def rec(w):
        if len(w) == length:
            if last is None or w[-1] == last: out.append(tuple(w))
            return
        for v in vals:
            if v <= w[-1]: rec(w + [v])
    rec([first]); return out
for k in range(1, KMAX + 1):
    for c in Uk[k]:
        b = [None] + list(c[0::2]); cc = [None] + list(c[1::2])
        for t in range(0, k):
            check(allowed(c, t, b[t + 1]) and allowed(c, t, cc[t + 1]), f"b,c in A_t {c}")
        for t in range(1, k + 1): check(allowed(c, t, cc[t]) and allowed(c, t, b[t]), f"c_t in A_t {c}")
        e = [None] + [sum(1 for v in range(0, cc[t] + 1) if allowed(c, t, v)) for t in range(1, k + 1)]
        j = [None] + [sum(1 for v in range(b[t + 1], cc[t] + 1) if allowed(c, t, v)) - 1 for t in range(1, k)]
        check(e[1] == 2, f"e_1 {c}")
        for t in range(1, k):
            check(j[t] >= 0, f"j>=0 {c}")
            check(e[t + 1] == e[t] - j[t] + 1, f"e recursion {c} t={t}")
            # the set identity A_{t+1} cap [0,c_{t+1}] = (A_t cap [0,b_{t+1}]) u {c_{t+1}}
            lhs = {v for v in range(0, cc[t + 1] + 1) if allowed(c, t + 1, v)}
            rhs = {v for v in range(0, b[t + 1] + 1) if allowed(c, t, v)} | {cc[t + 1]}
            check(lhs == rhs, f"set identity {c} t={t}")
        E = 1 + sum(j[t] + 1 for t in range(1, k)) + e[k]
        check(E == 2 * k + 1, f"E={E} != 2k+1 for {c}")
# block description, exhaustively for small (k, n): build all concatenations, compare with fibre
for k in range(1, min(KMAX, 3) + 1):
    for c in Uk[k]:
        b = [None] + list(c[0::2]); cc = [None] + list(c[1::2])
        for n in range(2 * k, min(NMAX, 2 * k + 3) + 1):
            built = set()
            # compositions of n into l_0>=1, l_1..l_{k-1}>=2, l_k>=1
            def comps(parts, rem, idx):
                if idx == k:
                    if rem >= 1: yield parts + [rem]
                    return
                lo = 1 if idx == 0 else 2
                for l in range(lo, rem + 1): yield from comps(parts + [l], rem - l, idx + 1)
            for ls in comps([], n, 0):
                pieces = [[(0,) * ls[0]]]
                for t in range(1, k):
                    vals = [v for v in range(0, cc[t] + 1) if allowed(c, t, v)]
                    pieces.append(weakly_dec_words(vals, ls[t], first=cc[t], last=b[t + 1]))
                vals = [v for v in range(0, cc[k] + 1) if allowed(c, k, v)]
                pieces.append(weakly_dec_words(vals, ls[k], first=cc[k]))
                for combo in product(*pieces):
                    w = sum(combo, ())
                    check(w not in built, f"double count {w}")
                    built.add(w)
            direct = {w for w in avoiders(n) if core(w) == c}
            check(built == direct, f"block description core={c} n={n}: {len(built)} vs {len(direct)}")
            check(len(built) == comb(n, 2 * k), f"block count core={c} n={n}")

# ---------- Step 3: (x,z) map, Catalan words, Dyck paths, LGV ----------
def xz(c):
    k = len(c) // 2; seq = []
    for t in range(1, k + 1):
        L = [v for v in range(0, t + 2) if allowed(c, t, v)]
        bt, ct = c[2 * t - 2], c[2 * t - 1]
        check(max(L) == t + 1 and bt in L and ct in L and L.index(ct) == L.index(bt) + 1, f"L_t structure {c}")
        x = sum(1 for v in L if v < bt); y = sum(1 for v in L if v > ct)
        check(y >= 1 and len(L) == x + y + 2, f"y>=1 {c}")
        seq.append((x, x + y))
    return tuple(seq)
def xz_target(k):
    out = []
    def rec(seq):
        if len(seq) == k: out.append(tuple(seq)); return
        x, z = seq[-1]
        for x2 in range(0, x + 2):
            for z2 in range(x2 + 1, z + 2): rec(seq + [(x2, z2)])
    if k == 0: return [()]
    rec([(0, 1)]); return out
def catwords(k):
    out = []
    def rec(g):
        if len(g) == k: out.append(tuple(g)); return
        for v in range(0, g[-1] + 2): rec(g + [v])
    if k == 0: return [()]
    rec([0]); return out
def Dpath(g):
    k = len(g); s = ''
    for t in range(k):
        s += 'U' + 'D' * (g[t] + 1 - (g[t + 1] if t + 1 < k else 0))
    return s
def heights(p):
    h = [0]
    for ch in p: h.append(h[-1] + (1 if ch == 'U' else -1))
    return h
def dyck(n):
    out = []
    def rec(w, o, c):
        if o == n and c == n: out.append(w); return
        if o < n: rec(w + 'U', o + 1, c)
        if c < o: rec(w + 'D', o, c + 1)
    rec('', 0, 0); return out
for k in range(1, KMAX + 1):
    img = [xz(c) for c in Uk[k]]
    tgt = xz_target(k)
    check(len(set(img)) == len(img), f"(x,z) not injective k={k}")
    check(set(img) == set(tgt), f"(x,z) image != target k={k}")
    # (g,h) Catalan word pairs
    cw = catwords(k)
    pairs = {(g, h) for g in cw for h in cw if all(a <= b for a, b in zip(g, h))}
    gh = {(tuple(x for x, z in s), tuple(z - 1 for x, z in s)) for s in tgt}
    check(gh == pairs, f"(g,h) pairs k={k}")
    # D(g): bijection onto Dyck paths, height after t-th up = g_t+1, step number 2t-(g_t+1)
    DP = dyck(k); dp = {}
    for g in cw:
        p = Dpath(g); dp[g] = p
        hs = heights(p); ups = [i + 1 for i, ch in enumerate(p) if ch == 'U']
        check(all(hs[ups[t]] == g[t] + 1 and ups[t] == 2 * (t + 1) - (g[t] + 1) for t in range(k)), f"D(g) {g}")
    check(sorted(dp.values()) == sorted(DP), f"D bijection k={k}")
    npairs = 0
    for g in cw:
        hg = heights(dp[g])
        for h in cw:
            hh = heights(dp[h])
            above = all(a <= b for a, b in zip(hg, hh))
            check(above == all(a <= b for a, b in zip(g, h)), f"g<=h iff D(h) above D(g): {g} {h}")
            npairs += above
    check(npairs == M(k), f"pairs P<=Q k={k}: {npairs} vs {M(k)}")
    # LGV family: P (0,0)->(2k,0), R (-2,0)->(2k+2,0), vertex-disjoint; swapped family always meets
    if k <= 5:
        big = dyck(k + 2); mid = dyck(k + 1)
        nd = 0
        for P in DP:
            hP = heights(P)
            for R in big:
                hR = heights(R)                      # abscissa a <-> index a+2
                disjoint = all(hR[a + 2] != hP[a] for a in range(0, 2 * k + 1))
                if disjoint:
                    nd += 1
                    check(R[:2] == 'UU' and R[-2:] == 'DD' and all(hR[a + 2] - 2 >= hP[a] for a in range(2 * k + 1)), f"disjoint not of form UUQDD {P} {R}")
                else:
                    check(not (R[:2] == 'UU' and R[-2:] == 'DD' and all(hR[a + 2] - 2 >= hP[a] for a in range(2 * k + 1))), "UUQDD but meets")
        check(nd == M(k), f"LGV disjoint pairs k={k}: {nd}")
        meet = True
        for X in mid:                                # (-2,0)->(2k,0)
            hX = heights(X)
            for Y in mid:                            # (0,0)->(2k+2,0)
                hY = heights(Y)
                if not any(hX[a + 2] == hY[a] for a in range(0, 2 * k + 1)): meet = False
        check(meet, f"swapped family has a disjoint pair k={k}")
    print(f"k={k}: |U_k|={len(Uk[k])} (x,z) target={len(tgt)} pairs P<=Q={npairs} M_k={M(k)}")

# ---------- Step 4: formula vs direct tableau counts ----------
def hook_count(n, rows):
    """number of SYT with n cells and at most `rows` rows, by the hook length formula"""
    tot = 0
    def parts(rem, mx, cur):
        if rem == 0: yield tuple(cur); return
        if len(cur) == rows: return
        for p in range(min(rem, mx), 0, -1): yield from parts(rem - p, p, cur + [p])
    for lam in parts(n, n, []):
        conj = [sum(1 for p in lam if p > j) for j in range(lam[0])]
        prod = 1
        for i, p in enumerate(lam):
            for j in range(p): prod *= (p - j - 1) + (conj[j] - i - 1) + 1
        tot += factorial(n) // prod
    return tot
def dp_count(nmax, rows):
    """independent: count chains in Young's lattice (add one cell at a time)"""
    cur = {(): 1}; res = [1]
    for n in range(1, nmax + 1):
        nxt = {}
        for lam, v in cur.items():
            l = list(lam)
            for i in range(len(l) + 1):
                if i == len(l):
                    if len(l) < rows: m = tuple(l + [1])
                    else: continue
                elif i == 0 or l[i - 1] > l[i]: m = tuple(l[:i] + [l[i] + 1] + l[i + 1:])
                else: continue
                nxt[m] = nxt.get(m, 0) + v
        cur = nxt; res.append(sum(cur.values()))
    return res
def formula(n): return sum(comb(n, 2 * k) * M(k) for k in range(n // 2 + 1))
def formula2(n):
    return sum(Fraction(6 * factorial(n) * factorial(2 * k + 2), factorial(n - 2 * k) * factorial(k) * factorial(k + 1) * factorial(k + 2) * factorial(k + 3)) for k in range(n // 2 + 1))
HN = 45; DN = 80
dpc = dp_count(DN, 5)
for n in range(0, DN + 1):
    check(dpc[n] == formula(n), f"DP tableau count n={n}")
    check(formula2(n) == formula(n), f"factorial form n={n}")
    if 1 <= n <= HN: check(hook_count(n, 5) == formula(n), f"hook count n={n}")
for k in range(0, 300):
    check(Fraction(6 * cat(k) * cat(k + 1), (k + 2) * (k + 3)) == M(k), f"M_k closed form k={k}")
# sanity that the test has teeth: 4 and 6 rows must NOT match
print("y_5(n) n=1..12:", [dpc[n] for n in range(1, 13)])
print("teeth: y_4 matches?", dp_count(12, 4)[1:] == [formula(n) for n in range(1, 13)], " y_6 matches?", dp_count(12, 6)[1:] == [formula(n) for n in range(1, 13)])
print(f"tableau checks: hook formula n<={HN}, cell-adding DP n<={DN}")
print("TOTAL FAILS:", len(fails))
