"""Machine check of every step of proof.md, by exhaustive enumeration (n <= NMAX).

Everything about permutations (321-avoidance, records, fixed points, consecutive 132,
sum-indecomposability, 'starts with a descent') is computed from the permutation itself;
everything about words (blocks, types, primes, good / weakly good / W) from the Dyck word.
The script asserts that the two descriptions agree and that the counting identities of
Lemmas 1-6 hold coefficient by coefficient."""
import sys
from itertools import permutations
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 11

# ---------- Dyck words
def dyck(n):
    out = []
    def rec(w, u, d):
        if u == n and d == n: out.append(w); return
        if u < n: rec(w + "U", u + 1, d)
        if d < u: rec(w + "D", u, d + 1)
    rec("", 0, 0); return out

def blocks(w):
    """list of (k, height after block): block = U^k D"""
    out = []; k = 0; h = 0
    for ch in w:
        if ch == "U": k += 1; h += 1
        else: h -= 1; out.append((k, h)); k = 0
    return out
def types(w):   # 'N', 'R', 'F'
    return ["N" if k == 0 else ("F" if h == 0 else "R") for k, h in blocks(w)]
def primes(w):
    out = []; h = 0; st = 0
    for i, ch in enumerate(w):
        h += 1 if ch == "U" else -1
        if h == 0: out.append(w[st:i+1]); st = i + 1
    return out
def has_window(t, firsts):
    return any(t[i] in firsts and t[i+1] in "RF" and t[i+2] == "N" for i in range(len(t) - 2))
def good(w):        return not has_window(types(w), "NF")
def weakly_good(w): return not has_window(types(w), "N")
def inW(w):
    t = types(w)
    return weakly_good(w) and not (len(t) >= 2 and t[-2] == "N" and t[-1] in "RF")
def ptype(p):   # type of a prime word
    if p == "UD": return "H"
    t = types(p)
    return "S" if t[1] == "N" else "T"

# ---------- permutations
def perm_of(w):
    used = set(); M = 0; out = []; lo = 1
    for k, h in blocks(w):
        if k: M += k; v = M
        else:
            while lo in used: lo += 1
            v = lo
        used.add(v); out.append(v)
    return tuple(out)
def avoids321(p):
    n = len(p)
    return not any(p[i] > p[j] > p[k] for i in range(n) for j in range(i+1, n) for k in range(j+1, n))
def c132(p):
    return any(p[i] < p[i+2] < p[i+1] for i in range(len(p) - 2))
def indec(p):
    m = 0
    for i in range(len(p) - 1):
        m = max(m, p[i])
        if m == i + 1: return False
    return True

cC = [1]; cB = [1]; cA = [0]; cS = [0]; cT = [0]; cW = [1]; cF = [0]; cWS = [0]
for n in range(1, NMAX + 1):
    ws = dyck(n)
    perms = [perm_of(w) for w in ws]
    # Prop 0: bijection onto Av_n(321)
    assert len(set(perms)) == len(ws)
    if n <= 8:
        assert set(perms) == {p for p in permutations(range(1, n+1)) if avoids321(p)}
    else:
        assert all(sorted(p) == list(range(1, n+1)) for p in perms)
        if n <= 10: assert all(avoids321(p) for p in perms)
    nC = nB = nA = nS = nT = nW = nF = nWS = 0
    for w, p in zip(ws, perms):
        t = types(w)
        # (P1) fixed points <-> F blocks ; records <-> R/F blocks
        assert [i for i in range(n) if p[i] == i + 1] == [i for i in range(n) if t[i] == "F"]
        assert all((t[i] != "N") == all(p[j] < p[i] for j in range(i)) for i in range(n))
        # (P2) consecutive 132 <-> window (N|F, R, N)
        assert c132(p) == (not good(w))
        # direct sums <-> concatenation
        pr = primes(w)
        assert indec(p) == (len(pr) == 1)
        g = good(w)
        # (L4a,b,c) in terms of primes
        ty = [ptype(q) for q in pr]
        allgood = all(good(q) for q in pr)
        assert g == (allgood and "S" not in ty[1:])
        assert weakly_good(w) == (allgood and all(not (ty[j] == "S" and ty[j-1] != "H") for j in range(1, len(pr))))
        assert inW(w) == (weakly_good(w) and not (len(pr) >= 2 and ty[-1] == "H" and ty[-2] != "H"))
        if inW(w):
            nW += 1
            if ty[0] == "S": nWS += 1
        if g:
            nC += 1; nF += t.count("F")
            startdesc = n >= 2 and p[0] > p[1]
            assert startdesc == (ty[0] == "S")
            if not startdesc: nB += 1
            if len(pr) == 1:
                nA += 1
                # (L3) prime good word U P D  <->  P in W ; and its type
                P = w[1:-1]
                assert inW(P)
                if ty[0] == "S": nS += 1
                if ty[0] == "T": nT += 1
                pp = primes(P)
                if P == "": assert ty[0] == "H"
                elif P == "UD" or ptype(pp[0]) == "S": assert ty[0] == "S"
                else: assert ty[0] == "T"
        # converse of L3: P in W  =>  U P D good   (checked one size up, when available)
        if n < NMAX and inW(w): assert good("U" + w + "D")
        if n < NMAX and not inW(w): assert not good("U" + w + "D")
    cC.append(nC); cB.append(nB); cA.append(nA); cS.append(nS); cT.append(nT); cW.append(nW); cF.append(nF); cWS.append(nWS)
    print(f"n={n:2d} |C|={nC} fixed={nF} |B|={nB} indec={nA} S={nS} T={nT} |W|={nW} W_S={nWS}", flush=True)

def mul(a, b):
    r = [0] * (NMAX + 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if i + j <= NMAX: r[i + j] += x * y
    return r
def shift(a, k): return ([0] * k + a)[:NMAX + 1]
def add(*xs): return [sum(v) for v in zip(*xs)]
X = [0, 1] + [0] * (NMAX - 1); ONE = [1] + [0] * NMAX
A, B, C, S, T, W, F, WS = cA, cB, cC, cS, cT, cW, cF, cWS
N = add(S, T)
chk = {
 "Lemma 1  F = x C B":                    F == shift(mul(C, B), 1),
 "Lemma 2  C = 1 + A B":                  C == add(ONE, mul(A, B)),
 "         B = 1 + (x+T) B":              B == add(ONE, mul(add(X, T), B)),
 "Lemma 3  A = x W":                      A == shift(W, 1),
 "Lemma 5  x W_S = S (x+T)":              shift(WS, 1) == mul(S, add(X, T)),
 "         S = x^2 + S (x+T)":            S == add(shift(ONE, 2), mul(S, add(X, T))),
 "         S = x^2 B":                    S == shift(B, 2),
 "Lemma 6  T = x (S+T) + T (x+T)":        T == add(shift(N, 1), mul(T, add(X, T))),
 "         T = x (S+T) B":                T == shift(mul(N, B), 1),
 "Theorem  A = x C":                      A == shift(C, 1),
 "Claim    F = C - 1":                    F[1:] == C[1:],
}
# truncated products are exact for all listed degrees <= NMAX except that A = xW uses W up to NMAX-1 (fine)
for k, v in chk.items(): print(("OK   " if v else "FAIL ") + k)
assert all(chk.values())
print("all lemma checks passed for n <=", NMAX)
