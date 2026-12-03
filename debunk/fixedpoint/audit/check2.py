"""Referee audit of debunk/fixedpoint/proof.md.  Written from the proof text only.
Usage: check2.py [NMAX_dyck] [NMAX_perm]"""
import sys
from itertools import permutations
ND = int(sys.argv[1]) if len(sys.argv) > 1 else 10
NP = int(sys.argv[2]) if len(sys.argv) > 2 else 8
fails = []
def check(c, msg):
    if not c:
        fails.append(msg)
        if len(fails) < 25: print("FAIL:", msg)

# ---------- direct definitions on permutations ----------
def has321(s):
    n = len(s)
    for j in range(1, n - 1):
        if any(s[i] > s[j] for i in range(j)) and any(s[k] < s[j] for k in range(j + 1, n)): return True
    return False
def has_c132(s):
    return any(s[i] < s[i + 2] < s[i + 1] for i in range(len(s) - 2))
def word_of(s):
    w = []; M = 0
    for v in s:
        Mi = max(M, v); w.append('U' * (Mi - M) + 'D'); M = Mi
    return w            # list of blocks
def perm_of(blocks):
    s = []; M = 0; used = set()
    for b in blocks:
        k = len(b) - 1
        if k >= 1:
            M += k; v = M
        else:
            v = 1
            while v in used: v += 1
        s.append(v); used.add(v)
    return tuple(s)
def dyck(n):
    out = []
    def rec(w, o, c):
        if o == n and c == n: out.append(w); return
        if o < n: rec(w + 'U', o + 1, c)
        if c < o: rec(w + 'D', o, c + 1)
    rec('', 0, 0); return out
def blocks_of(w):
    bl = []; cur = ''
    for ch in w:
        cur += ch
        if ch == 'D': bl.append(cur); cur = ''
    return bl
def types_of(w):
    """types N / F / R per block, from the definition (record block with end height 0 = F)"""
    t = []; h = 0
    for b in blocks_of(w):
        k = len(b) - 1; h += k - 1
        t.append('N' if k == 0 else ('F' if h == 0 else 'R'))
    return t
def primes_of(w):
    pr = []; h = 0; st = 0
    for i, ch in enumerate(w):
        h += 1 if ch == 'U' else -1
        if h == 0: pr.append(w[st:i + 1]); st = i + 1
    return pr
def win(t, pats):
    return any((t[i], t[i + 1], t[i + 2]) in pats for i in range(len(t) - 2))
GOODPAT = {('N', 'R', 'N'), ('F', 'R', 'N')}
def good(w): return not win(types_of(w), GOODPAT)
def wgood(w): return not win(types_of(w), {('N', 'R', 'N')})
def inW(w):
    t = types_of(w)
    return wgood(w) and not (len(t) >= 2 and t[-2:] == ['N', 'F'])
def ptype(P):
    """type of a prime: H, S, T"""
    if P == 'UD': return 'H'
    return 'S' if types_of(P)[1] == 'N' else 'T'

# ---------- Section 1: encoding, (a), (P1), (P2), primes vs components ----------
c_direct = {}; f_direct = {}; b_direct = {}; fixpos = {}
for n in range(1, NP + 1):
    D = set(dyck(n)); img = set(); cn = 0; fn = 0; bn = 0; pos = [0] * (n + 1)
    for s in permutations(range(1, n + 1)):
        if has321(s): continue
        bl = word_of(s); w = ''.join(bl); img.add(w)
        check(w in D, f"enc not Dyck {s}")
        check(perm_of(bl) == s, f"decode {s}")
        t = types_of(w)
        # (a): non-record = smallest unused
        for i in range(n):
            if len(bl[i]) == 1:
                check(s[i] == min(set(range(1, n + 1)) - set(s[:i])), f"(a) {s} {i}")
        # (P1)
        for i in range(n): check((s[i] == i + 1) == (t[i] == 'F'), f"P1 {s} {i}")
        # F blocks are exactly the prime factors UD; N never follows F
        pr = primes_of(w)
        check(t.count('F') == pr.count('UD'), f"F=hills {s}")
        check(all(not (t[i] == 'F' and t[i + 1] == 'N') for i in range(n - 1)), f"N after F {s}")
        # (P2) window by window, including both ends of the word
        for i in range(n - 2):
            occ = s[i] < s[i + 2] < s[i + 1]
            check(occ == ((t[i], t[i + 1], t[i + 2]) in GOODPAT), f"P2 {s} {i} {t}")
        # primes <-> sum components
        cuts_w = []; h = 0
        for i, b in enumerate(bl):
            h += len(b) - 2
            if h == 0: cuts_w.append(i + 1)
        cuts_s = [i for i in range(1, n + 1) if set(s[:i]) == set(range(1, i + 1))]
        check(cuts_w == cuts_s, f"components {s}")
        if not has_c132(s):
            check(good(w), f"good {s}")
            cn += 1; fx = [i for i in range(n) if s[i] == i + 1]; fn += len(fx)
            for i in fx: pos[i + 1] += 1
            if n == 1 or s[0] < s[1]: bn += 1
            # S-type first prime <=> starts with a descent
            if n >= 2: check((ptype(pr[0]) == 'S') == (s[0] > s[1]), f"S-type=descent {s}")
        else: check(not good(w), f"notgood {s}")
    check(img == D, f"encoding not onto n={n}")
    c_direct[n] = cn; f_direct[n] = fn; b_direct[n] = bn; fixpos[n] = pos
    check(cn == fn, f"THEOREM direct n={n}: f={fn} c={cn}")
    print(f"perm n={n}: c_n={cn} f_n={fn} b_n={bn}")
c_direct[0] = 1; b_direct[0] = 1

# ---------- Sections 2,3 on Dyck words ----------
DY = {n: dyck(n) for n in range(0, ND + 1)}
c = {}; f = {}; A = {}; Wc = {}; s_ = {}; t_ = {}; Bc = {}; Qc = {}
for n in range(0, ND + 1):
    c[n] = f[n] = A[n] = Wc[n] = s_[n] = t_[n] = Bc[n] = Qc[n] = 0
    for w in DY[n]:
        t = types_of(w); pr = primes_of(w); r = len(pr)
        g = good(w); wg = wgood(w); iw = inW(w)
        check((not g) or wg, f"good=>wgood {w}")
        pg = [good(P) for P in pr]; pt = [ptype(P) for P in pr]
        for P in pr:
            check(good(P) == wgood(P), f"prime good=wgood {P}")
            if P != 'UD':
                tp = types_of(P)
                check('F' not in tp and len(tp) >= 2 and tp[-1] == 'N' and tp[0] == 'R', f"prime shape {P}")
        # Lemma 4
        check(g == (all(pg) and all(pt[j] != 'S' for j in range(1, r))), f"L4a {w}")
        check(wg == (all(pg) and all(pr[j - 1] == 'UD' for j in range(1, r) if pt[j] == 'S')), f"L4b {w}")
        check(iw == (wg and not (r >= 2 and pr[-1] == 'UD' and pr[-2] != 'UD')), f"L4c {w}")
        # Lemma 3 (both directions) and (*)
        if n + 1 <= ND:
            up = 'U' + w + 'D'
            check(good(up) == iw, f"L3 {w}")
            if w:
                tu = types_of(up)
                check(tu == [('R' if x == 'F' else x) for x in t] + ['N'], f"L3 types {w}")
            if iw:
                ty = ptype(up)
                expS = (w == 'UD') or (r >= 1 and pt[0] == 'S')
                expT = (w != '' and w != 'UD' and pt[0] in 'HT')
                check((ty == 'S') == expS and (ty == 'T') == expT and (ty == 'H') == (w == ''), f"(*) {w}")
        inQ = iw and w != 'UD' and (r == 0 or pt[0] != 'S')
        if g:
            c[n] += 1; f[n] += t.count('F')
            if r == 1:
                A[n] += 1
                if pt[0] == 'S': s_[n] += 1
                if pt[0] == 'T': t_[n] += 1
            if all(x in 'HT' for x in pt): Bc[n] += 1
            # B = good words not starting with an S-type prime
            check(all(x in 'HT' for x in pt) == (r == 0 or pt[0] != 'S'), f"B desc {w}")
        if iw: Wc[n] += 1
        if inQ: Qc[n] += 1
# Lemma 5 pointwise for all (P1, Q) with total semilength <= ND
good_primes = {n: [w for w in DY[n] if len(primes_of(w)) == 1 and good(w)] for n in range(1, ND + 1)}
def isQ(w):
    pr = primes_of(w)
    return inW(w) and w != 'UD' and (not pr or ptype(pr[0]) != 'S')
cnt5 = 0
for a in range(1, ND + 1):
    for P1 in good_primes[a]:
        for m in range(0, ND - a + 1):
            for Q in DY[m]:
                cnt5 += 1
                if P1 == 'UD': check(inW(P1 + Q) == inW(Q), f"L5b {Q}")
                else: check(inW(P1 + Q) == isQ(Q), f"L5a {P1} {Q}")
print("Lemma 5 pairs checked:", cnt5)

N = ND
def mul(a, b): return [sum(a[i] * b[k - i] for i in range(k + 1)) for k in range(N + 1)]
def add(*xs): return [sum(v) for v in zip(*xs)]
L = lambda d: [d[n] for n in range(N + 1)]
x = [0, 1] + [0] * (N - 1); x2 = mul(x, x); one = [1] + [0] * N
C, F, Aa, W, s, t, B, Q = L(c), L(f), L(A), L(Wc), L(s_), L(t_), L(Bc), L(Qc)
def eq(a, b, name, upto=N):
    check(a[:upto + 1] == b[:upto + 1], f"{name}: {a[:upto+1]} vs {b[:upto+1]}")
eq(Aa, add(x, s, t), "A=x+s+t")
eq(Aa, mul(x, W), "A=xW (Lemma 3)", N)          # needs W up to N-1 only
eq(mul(B, [one[i] - x[i] - t[i] for i in range(N + 1)]), one, "B=1/(1-x-t)")
eq(F, mul(x, mul(C, B)), "Lemma 1 F=xCB")
eq(C, add(one, mul(Aa, B)), "Lemma 2 C=1+AB")
eq(mul(x, Q), add(x, t), "Q gf = (x+t)/x", N)
eq(s, add(x2, mul(s, add(x, t))), "Lemma 6(i)")
eq(t, add(mul(x, add(s, t)), mul(t, add(x, t))), "Lemma 6(ii)")
eq(s, mul(x2, B), "s=x^2 B")
eq(t, mul(x, mul(add(s, t), B)), "t=x(s+t)B")
eq(Aa, mul(x, C), "A=xC")
eq(F, [C[0] - 1] + C[1:], "THEOREM F=C-1")
eq(C, add(B, mul(x2, mul(B, B))), "C=B+x^2B^2")
for n in range(1, min(NP, ND) + 1):
    check(c[n] == c_direct[n] and f[n] == f_direct[n] and Bc[n] == b_direct[n], f"dyck vs perm counts n={n}")
    for k in range(1, n + 1):
        check(fixpos[n][k] == c_direct[k - 1] * b_direct[n - k], f"position refinement n={n} k={k}")
# by-products: Dyck paths with no UDDU; Dyck paths with no ascent of length exactly 2
def ascents(w):
    out = []; cur = 0
    for ch in w + 'D':
        if ch == 'U': cur += 1
        else:
            if cur: out.append(cur)
            cur = 0
    return out
noUDDU = [sum(1 for w in DY[n] if 'UDDU' not in w) for n in range(N + 1)]
noAsc2 = [sum(1 for w in DY[n] if 2 not in ascents(w)) for n in range(N + 1)]
print("c_n      ", C); print("f_n      ", F); print("b_n      ", B); print("A (indec)", Aa); print("s        ", s); print("t        ", t); print("W        ", W)
print("no UDDU  ", noUDDU, "== c:", noUDDU == C)
print("no asc=2 ", noAsc2, "== b:", noAsc2 == B)
print("TOTAL FAILS:", len(fails))
