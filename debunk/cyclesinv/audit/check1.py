"""Referee audit of debunk/cyclesinv/proof.md.  Written from the proof text only.
Usage: check1.py [NMAX_structures] [NMAX_perm_bruteforce]"""
import sys
from itertools import permutations
from fractions import Fraction
from math import comb

NS = int(sys.argv[1]) if len(sys.argv) > 1 else 10
NB = int(sys.argv[2]) if len(sys.argv) > 2 else 9
fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg)
        if len(fails) < 20: print("FAIL:", msg)

def inv(n):
    a = [1, 1]
    for m in range(2, n + 1): a.append(a[-1] + (m - 1) * a[-2])
    return a[n]

def in_class_direct(s):
    n = len(s)
    for i in range(n - 2):
        mn = min(s[i], s[i + 1])
        for k in range(i + 2, n):
            if s[k] < mn: return False
    return True

def block_built(n):
    """all block-built words over [n], with their block structure"""
    out = []
    def rec(word, unused, S):
        if not unused:
            out.append((tuple(word), tuple(S))); return
        m = min(unused)
        rec(word + [m], unused - {m}, S + [1])
        for x in sorted(unused - {m}):
            rec(word + [x, m], unused - {m, x}, S + [2])
    rec([], frozenset(range(1, n + 1)), [])
    return out

def is_ncycle(s):
    n = len(s); j = 1; c = 0
    while True:
        j = s[j - 1]; c += 1
        if j == 1: break
    return c == n

def cyc_len_of_1(s):
    j = 1; c = 0
    while True:
        j = s[j - 1]; c += 1
        if j == 1: return c

# ---------- Lemma 1 and the Theorem by brute force over all n! ----------
for n in range(1, NB + 1):
    direct = set(p for p in permutations(range(1, n + 1)) if in_class_direct(p))
    bb = block_built(n)
    check(len(bb) == len(set(w for w, _ in bb)), f"L1 n={n}: block structure not unique")
    check(direct == set(w for w, _ in bb), f"L1 n={n}: class != block-built")
    check(len(direct) == inv(n), f"L1 n={n}: |Av_n| != I(n)")
    nc = sum(1 for p in direct if is_ncycle(p))
    if n >= 2: check(nc == inv(n - 2), f"Theorem n={n}: {nc} != I(n-2)")
    first2 = sum(1 for w, S in bb if S[0] == 2)
    if n >= 2: check(first2 == (n - 1) * inv(n - 2), f"n={n}: first block 2 count")
    check(all(not is_ncycle(w) for w, S in bb if S[0] == 1) or n == 1, f"n={n}: b1=1 n-cycle")
    print(f"n={n}: |Av_n|={len(direct)} I(n)={inv(n)}  n-cycles={nc}  I(n-2)={inv(n-2) if n>=2 else '-'}")

# ---------- prefix machinery ----------
def prefixes(n, sizes):
    """all block-built words over [n] with block sizes `sizes` (a prefix of a structure)"""
    out = []
    def rec(word, unused, i):
        if i == len(sizes): out.append(tuple(word)); return
        m = min(unused)
        if sizes[i] == 1: rec(word + [m], unused - {m}, i + 1)
        else:
            for x in sorted(unused - {m}): rec(word + [x, m], unused - {m, x}, i + 1)
    rec([], frozenset(range(1, n + 1)), 0)
    return out

def parse_blocks(n, u):
    """return (sizes, minima) if u is block-built as a prefix over [n], else None"""
    unused = set(range(1, n + 1)); i = 0; sizes = []; mins = []
    while i < len(u):
        m = min(unused)
        if u[i] == m:
            sizes.append(1); mins.append(m); unused.discard(m); i += 1
        elif i + 1 < len(u) and u[i + 1] == m and u[i] in unused:
            sizes.append(2); mins.append(m); unused.discard(m); unused.discard(u[i]); i += 2
        else: return None
    return tuple(sizes), tuple(mins)

def graph_info(n, u):
    """returns (open?, f) with f: start -> end of paths, for G(u)"""
    p = len(u)
    succ = {i + 1: u[i] for i in range(p)}
    used = set(u)
    # cycle detection
    seen = set()
    for v in range(1, n + 1):
        if v in seen: continue
        path = set(); w = v
        while w in succ and w not in path:
            path.add(w); w = succ[w]
        if w in path: return False, None
        seen |= path
    f = {}
    for v in range(1, n + 1):
        if v not in used:
            w = v
            while w in succ: w = succ[w]
            f[v] = w
    return True, f

def structures(n):
    out = []
    def rec(S, tot):
        if tot == n: out.append(tuple(S)); return
        if tot + 1 <= n: rec(S + [1], tot + 1)
        if tot + 2 <= n: rec(S + [2], tot + 2)
    rec([], 0)
    return out

from itertools import permutations as perms
tot_checks = 0
for n in range(3, NS + 1):
    total_cycles = 0
    for S in structures(n):
        if S[0] != 2: continue
        # boundaries
        bounds = []; t = 0
        for i, b in enumerate(S):
            t += b
            if t < n: bounds.append((t, i + 1))
        Wp = {}; Hp = {}; Odict = {}
        for (p, nb) in bounds:
            pref = prefixes(n, S[:nb])
            Wp[p] = len(pref)
            r = n - p
            O = []
            for u in pref:
                op, f = graph_info(n, u)
                V = set(range(1, n + 1)) - set(u)
                if op:
                    # f bijection V(u) -> {p+1..n}
                    check(set(f.keys()) == V and set(f.values()) == set(range(p + 1, n + 1)), f"f bijection n={n} S={S} u={u}")
                    m = min(V)
                    check(m <= p, f"O2 n={n} u={u}")          # (O2)
                    O.append((u, f, m, f[m]))
            Hp[p] = len(O); Odict[p] = O
            # Lemma 2: fibre sizes
            fib = {j: 0 for j in range(p + 1, n + 1)}
            for (u, f, m, e) in O: fib[e] += 1
            check(all(Fraction(Hp[p], r) == fib[j] for j in fib), f"L2 fibres n={n} S={S} p={p} {fib}")
            # Lemma 2 (a),(b): the action.  All psi if r<=4, else generators (all transpositions)
            tail = list(range(p + 1, n + 1))
            if r <= 4: psis = [dict(zip(tail, q)) for q in perms(tail)]
            else:
                psis = []
                for a in range(len(tail)):
                    for b in range(a + 1, len(tail)):
                        d = {v: v for v in tail}; d[tail[a]] = tail[b]; d[tail[b]] = tail[a]; psis.append(d)
            prefset = set(pref)
            base = parse_blocks(n, pref[0])[0] if pref else None
            Oset = {u: (m, e) for (u, f, m, e) in O}
            sample = pref if len(pref) * len(psis) <= 60000 else pref[:: max(1, len(pref) * len(psis) // 60000)]
            for u in sample:
                pu = parse_blocks(n, u)
                for psi in psis:
                    v = tuple(psi.get(a, a) for a in u)
                    pv = parse_blocks(n, v)
                    check(pv is not None and pv == pu and v in prefset, f"L2(a) n={n} S={S} p={p} u={u} psi={psi}")
                    check((u in Oset) == (v in Oset), f"L2(b) open n={n} u={u}")
                    if u in Oset and v in Oset:
                        check(Oset[v][0] == Oset[u][0], f"L2(b) m n={n} u={u}")
                        check(Oset[v][1] == psi.get(Oset[u][1], Oset[u][1]), f"L2(b) e equivariant n={n} u={u}")
                    tot_checks += 1
            # closed form
            check(Fraction(Hp[p]) == Fraction(Wp[p] * (n - p), n - 1), f"H_p formula n={n} S={S} p={p}: H={Hp[p]} W={Wp[p]}")
        # Lemma 4 first
        check(Hp[2] == n - 2 and Wp[2] == n - 1, f"L4 first n={n}")
        # Lemma 3: pointwise extension counts and the 3-case criterion
        for idx, (p, nb) in enumerate(bounds):
            if idx + 1 >= len(bounds): break
            b = S[nb]; r = n - p
            for (u, f, m, e) in Odict[p]:
                V = set(range(1, n + 1)) - set(u)
                if b == 1:
                    ext = u + (m,)
                    op, _ = graph_info(n, ext)
                    check(op == (e != p + 1), f"L3 b=1 n={n} u={u}")
                else:
                    good = 0
                    for x in V - {m}:
                        ext = u + (x, m)
                        op, _ = graph_info(n, ext)
                        crit = (f[x] == p + 1) or (f[m] == p + 2) or (f[x] == p + 2 and f[m] == p + 1)
                        check(op == (not crit), f"L3 b=2 criterion n={n} u={u} x={x}")
                        good += op
                    exp = 0 if e == p + 2 else r - 2
                    check(good == exp, f"L3 b=2 count n={n} u={u} e={e} good={good}")
            q = bounds[idx + 1][0]
            if b == 1:
                check(Fraction(Hp[q]) == Fraction(Hp[p] * (r - 1), r), f"L3 b=1 H n={n} S={S} p={p}")
                check(Wp[q] == Wp[p], f"W rec b=1 n={n} S={S}")
            else:
                check(Fraction(Hp[q]) == Fraction(Hp[p] * (r - 1) * (r - 2), r), f"L3 b=2 H n={n} S={S} p={p}")
                check(Wp[q] == Wp[p] * (r - 1), f"W rec b=2 n={n} S={S}")
        # full words, Lemma 4 last, (O1), Refinement
        full = prefixes(n, S)
        WS = len(full)
        plast = bounds[-1][0]
        check(WS == Wp[plast], f"W(S)=W_plast n={n} S={S}")
        cyc = [w for w in full if is_ncycle(w)]
        Olast = set(u for (u, f, m, e) in Odict[plast])
        for w in cyc:
            for (p, nb) in bounds:
                check(w[:p] in set(u for (u, _, _, _) in Odict[p]), f"O1 n={n} w={w} p={p}")
        if S[-1] == 1: check(len(cyc) == Hp[plast], f"L4 last b=1 n={n} S={S}")
        else:
            check(2 * len(cyc) == Hp[plast], f"L4 last b=2 n={n} S={S}")
            for (u, f, m, e) in Odict[plast]:
                x = (set(range(1, n + 1)) - set(u) - {m}).pop()
                check(is_ncycle(u + (x, m)) == (e == n - 1), f"L4 last pointwise n={n} u={u}")
        check(Fraction(len(cyc)) == Fraction(WS, n - 1), f"REFINEMENT n={n} S={S}: {len(cyc)} vs {WS}/{n-1}")
        total_cycles += len(cyc)
        # observed further refinement (not part of the proof): cycle length of 1
        if n <= 9:
            dist = {}
            for w in full: dist[cyc_len_of_1(w)] = dist.get(cyc_len_of_1(w), 0) + 1
            check(all(Fraction(dist.get(l, 0)) == Fraction(WS, n - 1) for l in range(2, n + 1)), f"OBSERVED cycle-length refinement n={n} S={S} {dist}")
    check(total_cycles == inv(n - 2), f"Theorem via structures n={n}")
    # Corollary 2
    bb = block_built(n) if n <= 11 else []
    if bb:
        for k in range(1, n // 2 + 1):
            cnt = sum(1 for w, S in bb if S.count(2) == k and S[0] == 2)
            cy = sum(1 for w, S in bb if S.count(2) == k and is_ncycle(w))
            df = 1
            for a in range(2 * k - 3, 0, -2): df *= a
            check(cnt == (n - 1) * comb(n - 2, 2 * k - 2) * df, f"Cor2 count n={n} k={k}")
            check(cy == comb(n - 2, 2 * k - 2) * df, f"Cor2 cycles n={n} k={k}")
    print(f"structures n={n}: n-cycles={total_cycles} I(n-2)={inv(n-2)}  (psi checks so far {tot_checks})")

print("TOTAL FAILS:", len(fails))
