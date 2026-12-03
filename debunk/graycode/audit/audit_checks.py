"""Independent numerical audit of debunk/graycode/proof.md.

Own simulator (numpy, array + constant backgrounds on both sides), cross-checked
against a second, structurally different pure-Python simulator.  Nothing is imported
from verify_proof.py or any other project file.

usage: audit_checks.py [K]     (default K = 12: levels k = 0..K, single-seed orbit to 2^(K+1))
"""
import itertools
import json
import random
import sys
import time

import numpy as np

K = int(sys.argv[1]) if len(sys.argv) > 1 else 12
TBIG = int(sys.argv[2]) if len(sys.argv) > 2 else 15   # T(n) = 2G(n)+1 checked for n <= 2^TBIG
LUT = np.array([0, 1, 2, 1, 0, 1, 2], dtype=np.int8)
import os
if os.environ.get("AUDIT_MUTATE") == "rule":      # self-test of the checker: a wrong rule must be caught
    LUT[4] = 2
RES = {}          # name -> dict(ok=bool, detail=str)
FAILS = []


def rec(name, ok, detail=""):
    RES[name] = {"ok": bool(ok), "detail": detail}
    if not ok:
        FAILS.append(name)
    print(("PASS " if ok else "FAIL ") + name + ("  -- " + detail if detail else ""), flush=True)


# ----------------------------------------------------------------------------------
# simulators
# ----------------------------------------------------------------------------------
def step(v):
    """One step; cells outside the array equal the nearest edge cell (constant backgrounds)."""
    p = np.pad(v, 1, mode="edge")
    return LUT[p[:-2] + p[1:-1] + p[2:]]


def evolve(v, t):
    for _ in range(t):
        v = step(v)
    return v


class Ref:
    """Reference simulator: dict of exceptional cells + left/right background values."""

    F = (0, 1, 2, 1, 0, 1, 2)

    def __init__(self, cells, bl=0, br=0, cut=0):
        # cell j has value cells[j] if present, else bl for j < cut, br for j >= cut
        self.c = dict(cells)
        self.bl, self.br, self.cut = bl, br, cut

    def get(self, j):
        if j in self.c:
            return self.c[j]
        return self.bl if j < self.cut else self.br

    def step(self):
        lo = min(list(self.c) + [self.cut]) - 2
        hi = max(list(self.c) + [self.cut]) + 2
        new = {}
        for j in range(lo, hi + 1):
            new[j] = self.F[self.get(j - 1) + self.get(j) + self.get(j + 1)]
        nbl = self.F[3 * self.bl]
        nbr = self.F[3 * self.br]
        return Ref(new, nbl, nbr, self.cut)

    def to_array(self, lo, hi):
        return np.array([self.get(j) for j in range(lo, hi + 1)], dtype=np.int8)


def seeds_array(lo, hi, seeds):
    v = np.zeros(hi - lo + 1, dtype=np.int8)
    for s in seeds:
        v[s - lo] = 1
    return v


def comp_open(v, lo, a, b):
    """complement (2 - v) on the open interval (a, b)."""
    w = v.copy()
    w[a + 1 - lo:b - lo] = 2 - w[a + 1 - lo:b - lo]
    return w


def tau(v, lo, p):
    """tau_p: complement every cell j > p (including the right background)."""
    w = v.copy()
    w[p + 1 - lo:] = 2 - w[p + 1 - lo:]
    return w


def place(lo, hi, pieces):
    """sum of trimmed arrays; pieces = [(start_position, array), ...]; asserts disjointness."""
    v = np.zeros(hi - lo + 1, dtype=np.int8)
    occ = np.zeros(hi - lo + 1, dtype=np.int8)
    for s, a in pieces:
        v[s - lo:s - lo + len(a)] += a
        occ[s - lo:s - lo + len(a)] += (a != 0)
    return v, bool(occ.max() <= 1)


def invgray(n):
    g = 0
    while n:
        g ^= n
        n >>= 1
    return g


def invgray_bits(n):
    """literal definition: bit i of G(n) = XOR of bits of n at positions >= i."""
    g = 0
    L = max(1, n.bit_length())
    for i in range(L):
        b = 0
        for j in range(i, L):
            b ^= (n >> j) & 1
        g |= b << i
    return g


t00 = time.time()

# ----------------------------------------------------------------------------------
# 0. simulator cross-check
# ----------------------------------------------------------------------------------
random.seed(12345)
ok = True
for trial in range(300):
    L = random.randint(1, 14)
    cells = {j: random.randint(0, 2) for j in range(L)}
    bl, br = random.choice([0, 2]), random.choice([0, 2])
    t = random.randint(0, 12)
    r = Ref(cells, bl, br, cut=0)
    # cells j<0 = bl ; j>=L must be br -> put cut at 0 and fill explicit cells, right bg br
    lo, hi = -t - 3, L + t + 3
    v = np.array([cells.get(j, bl if j < 0 else br) for j in range(lo, hi + 1)], dtype=np.int8)
    for _ in range(t):
        r = r.step()
    ok &= np.array_equal(evolve(v, t), r.to_array(lo, hi))
rec("00 numpy simulator == reference dict simulator (300 random configs, bg in {0,2})", ok)

# ----------------------------------------------------------------------------------
# 1. elementary facts about f
# ----------------------------------------------------------------------------------
f = [0, 1, 2, 1, 0, 1, 2]
rec("F1 f(s) = s mod 2", all(f[s] % 2 == s % 2 for s in range(7)))
rec("F2 f(6-s) = 2-f(s)", all(f[6 - s] == 2 - f[s] for s in range(7)))
rec("remark f(s) = fold(s mod 4), fold 3->1", all(f[s] == {0: 0, 1: 1, 2: 2, 3: 1}[s % 4] for s in range(7)))

# G identities
ok = all(invgray(n) == invgray_bits(n) for n in range(1 << 12))
rec("G: prefix-xor implementation == literal bit definition (n < 4096)", ok)
ok = True
for k in range(0, 18):
    for m in (range(1 << k) if k <= 14 else random.sample(range(1 << k), 4000)):
        ok &= invgray((1 << k) + m) == (1 << (k + 1)) - 1 - invgray(m) and invgray(m) < max(1, 1 << k)
rec("G(2^k+m) = 2^(k+1)-1-G(m), G(m) < 2^k (k<=14 exhaustive, k<=17 sampled)", ok)
# (R) => claim : solve (R) alone
TR = [1]
for n in range(1, 1 << 16):
    k = n.bit_length() - 1
    TR.append((1 << (k + 2)) - TR[n - (1 << k)])
rec("(R) alone determines T and gives 2G(n)+1 (n < 65536)", all(TR[n] == 2 * invgray(n) + 1 for n in range(1 << 16)))

# ----------------------------------------------------------------------------------
# 2. single-seed orbit: T(n), F3, F4, S(k), Z(k)
# ----------------------------------------------------------------------------------
NSTORE = 1 << (K + 1)          # store X_n trimmed to [-n, n] for n <= NSTORE
NBIG = 1 << TBIG
NB = max(NBIG, NSTORE)
c0 = NB + 2
big = np.zeros(2 * NB + 5, dtype=np.int8)
big[c0] = 1
par = np.zeros(2 * NB + 5, dtype=np.int8)   # rule 150 run independently
par[c0] = 1
X = [big[c0:c0 + 1].copy()]
T = [1]
ones_count = [1]
okT = okSym = okEnds = okPar = okSupp = True
first_bad_T = None
for n in range(1, NB + 1):
    a, b = c0 - n - 1, c0 + n + 2
    seg = big[a - 1:b + 1]
    big[a:b] = LUT[seg[:-2] + seg[1:-1] + seg[2:]]
    xs = big[c0 - n:c0 + n + 1]
    tn = int(xs.sum(dtype=np.int64))
    T.append(tn)
    if tn != 2 * invgray(n) + 1:
        okT = False
        first_bad_T = first_bad_T or n
    if n <= NSTORE:
        X.append(xs.copy())
        segp = par[a - 1:b + 1]
        par[a:b] = (segp[:-2] ^ segp[1:-1] ^ segp[2:])
        okPar &= np.array_equal(xs & 1, par[c0 - n:c0 + n + 1])
        ones_count.append(int((xs == 1).sum()))
    if n <= NSTORE or (n & (n - 1)) == 0 or ((n + 1) & n) == 0 or n % 257 == 0:
        okSym &= np.array_equal(xs, xs[::-1])
        okEnds &= xs[0] == 1 and xs[-1] == 1 and xs[n] == 1
        okSupp &= big[c0 - n - 1] == 0 and big[c0 + n + 1] == 0
rec("CLAIM T(n) = 2G(n)+1 for all n <= 2^%d" % TBIG, okT, "" if okT else "first failure n=%s" % first_bad_T)
rec("F3 symmetric, support [-n,n], X_n(+-n)=1, X_n(0)=1 (all n <= 2^%d, sampled beyond)" % (K + 1), okSym and okEnds and okSupp)
rec("F1/F4 X_n mod 2 == independent rule-150 run (n <= 2^%d)" % (K + 1), okPar)
h = [(t - 1) // 2 for t in T]
rec("F3 h(n) = sum_{j>0} X_n(j), T = 1+2h (n <= 2^%d)" % (K + 1),
    all(int(X[n][n + 1:].sum(dtype=np.int64)) == h[n] for n in range(NSTORE + 1)))
okA = True
for k in range(0, K + 2):
    N = 1 << k
    want = np.zeros(2 * N + 1, dtype=np.int8)
    want[[0, N, 2 * N]] = 1
    okA &= np.array_equal(X[N] & 1, want)
rec("F4 A_(2^k) = delta_-N + delta_0 + delta_N (k <= %d)" % (K + 1), okA)
A071053 = [1, 3, 3, 5, 3, 9, 5, 11, 3, 9, 9, 15, 5, 15, 11, 21, 3, 9, 9, 15, 9, 27, 15, 33, 5, 15, 15, 25, 11, 33, 21, 43]
rec("by-product: #ones == A071053 (first 32 terms, typed from memory)", ones_count[:32] == A071053,
    "" if ones_count[:32] == A071053 else str(ones_count[:32]))

okS = okZ = True
for k in range(0, K + 2):
    N = 1 << k
    want = np.full(2 * N + 1, 2, dtype=np.int8)
    want[[0, N, 2 * N]] = 1
    okS &= np.array_equal(X[N], want)
    okZ &= int(X[N - 1].max()) <= 1
rec("S(k) for k <= %d" % (K + 1), okS)
rec("Z(k) for k <= %d" % (K + 1), okZ)
# S / Z at 2^k up to TBIG were tested implicitly only through T; test Z,S directly is done above.
# which n have X_n in {0,1}?  (is Z special to n = 2^k - 1?)
zero_one_n = [n for n in range(0, min(NSTORE, 1024) + 1) if int(X[n].max()) <= 1]
print("     n <= 1024 with X_n in {0,1}:", zero_one_n)

# ----------------------------------------------------------------------------------
# 3. Lemma 1, exhaustive on windows
# ----------------------------------------------------------------------------------
ok = True
ncase = 0
nviol_without_hyp = 0
L = 7
for bl in (0, 2):
    for br in (0, 2):
        for cfg in itertools.product(range(3), repeat=L):
            base = np.array([bl] * 4 + list(cfg) + [br] * 4, dtype=np.int8)
            lo = -4
            Fb = step(base)
            for p in range(0, L):
                if cfg[p] != 1:
                    continue
                vl = cfg[p - 1] if p >= 1 else bl
                vr = cfg[p + 1] if p + 1 < L else br
                lhs = step(tau(base, lo, p))
                rhs = tau(Fb, lo, p)
                good = np.array_equal(lhs, rhs) and Fb[p - lo] == 1
                if (vl - vr) % 2 == 0:
                    ncase += 1
                    ok &= good
                else:
                    nviol_without_hyp += (not good)
rec("Lemma 1 exhaustive (all 3^7 windows x bg{0,2}^2 x all wall positions; %d cases)" % ncase, ok,
    "without the parity hypothesis the conclusion fails in %d cases (hypothesis is needed)" % nviol_without_hyp)

# ----------------------------------------------------------------------------------
# 4. Corollary 2 : random and exhaustive seed sets, all walls, all flips
# ----------------------------------------------------------------------------------
def cor2_test(P, flips, p, tmax, same_parity_noise=None):
    """returns the largest t <= tmax such that F^s(tau_p v') = tau_p F^s(v') for all s <= t."""
    lo, hi = min(P) - tmax - 4, max(P) + tmax + 4
    v = seeds_array(lo, hi, P)
    if same_parity_noise is not None:
        # arbitrary v' with the same parities as v
        rnd = np.array([same_parity_noise.choice([0, 2]) for _ in range(len(v))], dtype=np.int8)
        v = np.where(v == 1, 1, rnd).astype(np.int8)
    for q in flips:
        v = tau(v, lo, q)
    a = tau(v, lo, p)
    b = v
    for t in range(0, tmax + 1):
        if not np.array_equal(a, tau(b, lo, p)):
            return t - 1
        a, b = step(a), step(b)
    return tmax


ok = True
tight = 0
tight_total = 0
ncases = 0
# exhaustive: all seed sets inside {0..10}
for mask in range(1, 1 << 11):
    P = [i for i in range(11) if mask >> i & 1]
    for p in P:
        others = [abs(q - p) for q in P if q != p]
        d = min(others) if others else None
        tmax = (d + 1) if d is not None else 14
        for flips in ([], [P[0]], [P[-1]], P[::2]):
            got = cor2_test(P, flips, p, tmax)
            ncases += 1
            if d is None:
                ok &= got == tmax
            else:
                ok &= got >= d - 1
                tight_total += 1
                tight += (got == d - 1)
rec("Corollary 2 exhaustive: all seed sets in {0..10}, every wall p, 4 flip patterns (%d cases), t <= d-1" % ncases, ok,
    "identity breaks exactly at t = d in %d of %d cases with finite d (bound d-1 is %s)" % (
        tight, tight_total, "always tight" if tight == tight_total else "not always tight"))
rng = random.Random(777)
ok = True
ncases = 0
for trial in range(4000):
    ns = rng.randint(1, 7)
    P = [0]
    for _ in range(ns - 1):
        P.append(P[-1] + rng.randint(1, 40))
    p = rng.choice(P)
    others = [abs(q - p) for q in P if q != p]
    d = min(others) if others else 30
    flips = [q for q in P if rng.random() < 0.5]
    got = cor2_test(P, flips, p, d - 1, same_parity_noise=rng if trial % 2 else None)
    ok &= got == d - 1
    ncases += 1
rec("Corollary 2 random (gaps <= 40, random flip subsets; half with arbitrary same-parity v'), %d cases" % ncases, ok)

# ----------------------------------------------------------------------------------
# 5. (F5) locality, threshold exactly 2t+1
# ----------------------------------------------------------------------------------
ok = True
fail_at_2t = 0
tot_2t = 0
fail_seed_2t = 0
tot_seed_2t = 0
rng = random.Random(4242)
for trial in range(4000):
    la, lb = rng.randint(1, 6), rng.randint(1, 6)
    a = [rng.randint(0, 2) for _ in range(la)]
    b = [rng.randint(0, 2) for _ in range(lb)]
    a[-1] = rng.randint(1, 2)
    b[0] = rng.randint(1, 2)      # gap is exactly min supp(b) - max supp(a)
    if trial % 4 == 0:            # pure seed sets, like the ones used in the proof
        a = [1] + [rng.randint(0, 1) for _ in range(la - 2)] + ([1] if la > 1 else [])
        b = [1] + [rng.randint(0, 1) for _ in range(lb - 2)] + ([1] if lb > 1 else [])
    t = rng.randint(0, 9)
    for D, expect in ((2 * t + 1, True), (2 * t + 2, True), (2 * t, False)):
        if D < 1:
            continue
        lo, hi = -t - 3, la - 1 + D + lb + t + 3
        va, _ = place(lo, hi, [(0, np.array(a, dtype=np.int8))])
        vb, _ = place(lo, hi, [(la - 1 + D, np.array(b, dtype=np.int8))])
        Fa, Fb, Fab = evolve(va, t), evolve(vb, t), evolve((va + vb).astype(np.int8), t)
        disjoint = not np.any((Fa != 0) & (Fb != 0))
        good = np.array_equal(Fab, Fa + Fb) and disjoint
        if expect:
            ok &= good
        else:
            tot_2t += 1
            fail_at_2t += (not good)
            if trial % 4 == 0:
                tot_seed_2t += 1
                fail_seed_2t += (not good)
rec("F5 locality with gap D = 2t+1 and 2t+2 (4000 random pairs a,b, values 0..2)", ok,
    "at D = 2t the conclusion (incl. disjoint supports) fails in %d/%d cases (seed sets: %d/%d) -> threshold sharp" % (
        fail_at_2t, tot_2t, fail_seed_2t, tot_seed_2t))

# ----------------------------------------------------------------------------------
# 6. the induction, level by level
# ----------------------------------------------------------------------------------
def pair_history(M, tmax):
    """F^m(E_M) for m = 0..tmax, on window [lo, hi]; returns (lo, list)"""
    lo, hi = -tmax - 3, M + tmax + 3
    v = seeds_array(lo, hi, [0, M])
    out = [v]
    for _ in range(tmax):
        v = step(v)
        out.append(v)
    return lo, out


def IO(lo, v, M):
    I = int(v[1 - lo:M - lo].sum(dtype=np.int64))
    Oleft = int(v[:0 - lo].sum(dtype=np.int64))
    Oright = int(v[M + 1 - lo:].sum(dtype=np.int64))
    return I, Oleft, Oright


def wall_hyp(v, lo, p):
    """hypothesis of Lemma 1 at cell p"""
    return bool(v[p - lo] == 1 and (int(v[p - 1 - lo]) - int(v[p + 1 - lo])) % 2 == 0)


level = {}
prev = None     # (H, lo, history, I list, O list) of level k-1
names = ["pair seeds stay 1 / mirror symmetry", "PL(k)", "P(k)", "R(k)",
         "A: F^t(E_M) = X_t + X_t(.-M), t<=H-1", "A: F^H(E_M) explicit = tau tau S_4",
         "A: F^(H+m')(E_M) = compl_(-H,3H) F^m'(S_4), all m'<=H-1",
         "A: F^m'(S_4) = two disjoint shifted E_H orbits, supports as stated",
         "A: counting formulas for I and O", "A: P(k) region-by-region",
         "B: (*) X_(N+m) = compl_(-N,N) F^m(W_0), all m<=N-1", "B: F^m(W_0) = 3 disjoint X_m, m<=H-1",
         "B: T(N+m) bookkeeping case m<=H-1", "B: F^H(W_0) explicit = tau tau S_5",
         "B: X_(3H+m') = compl on (-3H,-2H),(2H,3H) of F^m'(S_5), all m'<=H-1",
         "B: F^m'(S_5) = E_H + X_m' + E_H disjoint", "B: outer pair contributes 2H; T(3H+m') = T(m')+4H",
         "B: F^(H+m')(W_0) = compl_(-3H,3H) F^m'(S_5) (intermediate two-stage identity)",
         "walls: Lemma-1 hypothesis holds at every wall used (S_4, W_0, S_5) for t<=d-2, wall value 1 for t<=d-1",
         "C: X_(2N-1) in {0,1} (Z(k+1)) and = (110)* pattern, mirror, centre 1",
         "C: no all-zero window meeting support; X_2N = S(k+1)"]
agg = {nm: True for nm in names}
boundary_notes = []
general_notes = []

for k in range(0, K + 1):
    t0 = time.time()
    N = 1 << k
    M = N
    lo, hist = pair_history(M, N)          # one step beyond the claimed range, for the boundary test
    Il, Ol, sym_ok, seeds_ok = [], [], True, True
    for m in range(0, N):
        v = hist[m]
        I, OL, OR = IO(lo, v, M)
        Il.append(I)
        Ol.append(OL + OR)
        sym_ok &= OL == OR and np.array_equal(v, v[::-1])   # window is symmetric about M/2
        seeds_ok &= v[0 - lo] == 1 and v[M - lo] == 1
    agg[names[0]] &= sym_ok and seeds_ok
    plk = Il == Ol
    agg["PL(k)"] &= plk
    v = hist[N - 1]
    inside = v[1 - lo:M - lo]
    outside = np.concatenate([v[:0 - lo], v[M + 1 - lo:]])
    pk = (outside.max(initial=0) <= 1) and (inside.min(initial=1) >= 1)
    agg["P(k)"] &= bool(pk)
    agg["R(k)"] &= all(T[N + m] == 4 * N - T[m] for m in range(N))
    # boundary: at m = N are the seeds still 1?  (the statement says m < M)
    vN = hist[N]
    boundary_notes.append((k, "pair at m=M: seed values (%d,%d)" % (vN[0 - lo], vN[M - lo])))

    if k >= 1:
        H = N // 2
        Hp, lop, histp, Ip, Op = prev
        assert Hp == H
        WL, WH = -5 * N - 8, 5 * N + 8     # common window for this level

        def emb(lo_src, arr, shift=0):
            """embed a (background-0) array given on [lo_src, ...] shifted by `shift` into the level window"""
            out = np.zeros(WH - WL + 1, dtype=np.int8)
            s = lo_src + shift - WL
            out[s:s + len(arr)] = arr
            return out

        # ---- Step A ----
        okA1 = True
        for t in range(0, H):
            want, dj = place(WL, WH, [(-t, X[t]), (M - t, X[t])])
            okA1 &= dj and np.array_equal(emb(lo, hist[t]), want)
            okA1 &= Il[t] == 2 * h[t] == Ol[t]
        agg[names[4]] &= okA1
        want = np.zeros(WH - WL + 1, dtype=np.int8)
        want[-H - WL:3 * H - WL + 1] = 2
        for s in (-H, 0, 2 * H, 3 * H):
            want[s - WL] = 1
        S4 = seeds_array(WL, WH, [-H, 0, 2 * H, 3 * H])
        okA2 = np.array_equal(emb(lo, hist[H]), want) and np.array_equal(tau(tau(S4, WL, -H), WL, 3 * H), want)
        # single empty cell at time H-1, copies end in 1
        vv = emb(lo, hist[H - 1])
        okA2 &= vv[H - WL] == 0 and vv[H - 1 - WL] == 1 and vv[H + 1 - WL] == 1
        agg[names[5]] &= okA2
        okA3 = okA4 = okA5 = True
        okW = True
        s4 = S4
        for mp in range(0, H):
            if mp > 0:
                s4 = step(s4)
            okA3 &= np.array_equal(emb(lo, hist[H + mp]), comp_open(s4, WL, -H, 3 * H))
            if mp <= H - 2:
                okW &= wall_hyp(s4, WL, -H) and wall_hyp(s4, WL, 3 * H)
                # also for the flipped configuration actually evolving (the real F^(H+m')(E_M))
                okW &= wall_hyp(emb(lo, hist[H + mp]), WL, -H) and wall_hyp(emb(lo, hist[H + mp]), WL, 3 * H)
            okA3 &= s4[3 * H - WL] == 1 and s4[-H - WL] == 1 and s4[0 - WL] == 1 and s4[2 * H - WL] == 1
            eh = histp[mp]
            L_ = emb(lop, eh, -H)
            R_ = emb(lop, eh, 2 * H)
            okA4 &= np.array_equal(s4, L_ + R_) and not np.any((L_ != 0) & (R_ != 0))
            nzL = np.nonzero(L_)[0] + WL
            nzR = np.nonzero(R_)[0] + WL
            okA4 &= nzL.min() >= -2 * H + 1 and nzL.max() <= H - 1 and nzR.min() >= H + 1 and nzR.max() <= 4 * H - 1
            okA5 &= Il[H + mp] == 2 * (2 * H - 1) - Op[mp]
            okA5 &= Ol[H + mp] == Op[mp] + 4 * H - 2 - 2 * Ip[mp]
            okA5 &= Il[H + mp] == 4 * H - 2 - Op[mp] == Ol[H + mp]
        agg[names[6]] &= okA3
        agg[names[7]] &= okA4
        agg[names[8]] &= okA5
        # boundary: does the wall identity survive one more step (m' = H)?
        s4n = step(s4)
        surv = np.array_equal(emb(lo, hist[N]), comp_open(s4n, WL, -H, 3 * H))
        boundary_notes.append((k, "Step A wall identity at m'=H (one beyond claim): %s" % ("still holds" if surv else "fails")))
        # P(k) region by region, at m' = H-1
        vv = emb(lo, hist[N - 1])
        ehl = emb(lop, histp[H - 1], -H)
        okA6 = vv[:-H - WL].max() <= 1 and np.array_equal(vv[:-H - WL], ehl[:-H - WL])
        okA6 &= vv[-H - WL] == 1
        okA6 &= vv[-H + 1 - WL:0 - WL].max(initial=0) <= 1
        okA6 &= vv[1 - WL:2 * H - WL].min() >= 1 and vv[H - WL] == 2
        agg[names[9]] &= bool(okA6)

        # ---- Step B ----
        W0 = seeds_array(WL, WH, [-N, 0, N])
        XN, _ = place(WL, WH, [(-N, X[N])])
        okB0 = np.array_equal(tau(tau(W0, WL, -N), WL, N), XN)
        w = W0
        okB1 = okB2 = okB3 = True
        okB4b = True
        s5b = seeds_array(WL, WH, [-3 * H, -2 * H, 0, 2 * H, 3 * H])
        wH = None
        for m in range(0, N):
            if m > 0:
                w = step(w)
            Xn, _ = place(WL, WH, [(-(N + m), X[N + m])])
            okB1 &= np.array_equal(Xn, comp_open(w, WL, -N, N)) and w[N - WL] == 1 and w[-N - WL] == 1
            if m <= H - 1:
                want, dj = place(WL, WH, [(-N - m, X[m]), (-m, X[m]), (N - m, X[m])])
                okB2 &= dj and np.array_equal(w, want)
                hh = h[m]
                okB3 &= T[N + m] == (hh + 1) + (2 * (2 * N - 1) - (hh + T[m] + hh)) + (1 + hh) == 4 * N - T[m]
                okB3 &= T[m] == 1 + 2 * hh
            if m == H - 1:
                okB2 &= w[H - WL] == 0 and w[-H - WL] == 0 and w[H - 1 - WL] == 1 and w[H + 1 - WL] == 1
            if m == H:
                wH = w
            if m <= N - 2:
                okW &= wall_hyp(w, WL, -N) and wall_hyp(w, WL, N)
            if m >= H:
                if m > H:
                    s5b = step(s5b)
                okB4b &= np.array_equal(w, comp_open(s5b, WL, -3 * H, 3 * H))
                okB4b &= all(s5b[q - WL] == 1 for q in (-3 * H, -2 * H, 0, 2 * H, 3 * H))
                if m - H <= H - 2:
                    okW &= wall_hyp(s5b, WL, -3 * H) and wall_hyp(s5b, WL, 3 * H)
        agg[names[10]] &= okB0 and okB1
        agg[names[11]] &= okB2
        agg[names[12]] &= okB3
        wN = step(w)
        X2N, _ = place(WL, WH, [(-2 * N, X[2 * N])])
        surv = np.array_equal(X2N, comp_open(wN, WL, -N, N))
        boundary_notes.append((k, "Step B (*) at m=N (one beyond claim): %s" % ("still holds" if surv else "fails")))
        want = np.zeros(WH - WL + 1, dtype=np.int8)
        want[-3 * H - WL:3 * H - WL + 1] = 2
        for s in (-3 * H, -2 * H, 0, 2 * H, 3 * H):
            want[s - WL] = 1
        S5 = seeds_array(WL, WH, [-3 * H, -2 * H, 0, 2 * H, 3 * H])
        agg[names[13]] &= np.array_equal(wH, want) and np.array_equal(tau(tau(S5, WL, -3 * H), WL, 3 * H), want)
        s5 = S5
        okB5 = okB6 = okB7 = True
        for mp in range(0, H):
            if mp > 0:
                s5 = step(s5)
            Xn, _ = place(WL, WH, [(-(3 * H + mp), X[3 * H + mp])])
            pred = comp_open(comp_open(s5, WL, -3 * H, -2 * H), WL, 2 * H, 3 * H)
            okB5 &= np.array_equal(Xn, pred)
            # the two-stage derivation: F^(H+m')(W_0) = compl_(-3H,3H] F^m'(S_5)
            # (checked through X only; W_0 orbit compared at sampled m')
            eh = histp[mp]
            L_ = emb(lop, eh, -3 * H)
            R_ = emb(lop, eh, 2 * H)
            C_, _ = place(WL, WH, [(-mp, X[mp])])
            okB6 &= np.array_equal(s5, L_ + C_ + R_)
            okB6 &= not (np.any((L_ != 0) & (C_ != 0)) or np.any((R_ != 0) & (C_ != 0)) or np.any((L_ != 0) & (R_ != 0)))
            # contribution of an outer pair in X_{3H+m'}
            contribL = int(Xn[:-H - WL].sum(dtype=np.int64))      # everything left of -H is the left pair
            okB7 &= contribL == Op[mp] + 2 + 2 * (H - 1) - Ip[mp] == 2 * H
            okB7 &= T[3 * H + mp] == T[mp] + 4 * H
            okB7 &= T[mp] == 4 * H - T[H + mp] and T[N + H + mp] == 8 * H - T[H + mp]
        agg[names[14]] &= okB5
        agg[names[15]] &= okB6
        agg[names[16]] &= okB7
        agg[names[17]] &= okB4b
        agg[names[18]] &= okW

        # ---- Step C ----
        x = X[2 * N - 1]
        okC1 = int(x.max()) <= 1
        a = x[:2 * N]
        patt = np.array([1, 1, 0] * (2 * N // 3 + 1), dtype=np.int8)[:2 * N]
        okC1 &= np.array_equal(a, patt) and x[2 * N - 1] == 1 and np.array_equal(x, x[::-1])
        # (1+x+x^2) a = 1 + x^(2N) + x^(4N) mod 2
        prod = np.zeros(4 * N + 1, dtype=np.int64)
        for sft in range(3):
            prod[sft:sft + len(x)] += x
        prod %= 2
        wantp = np.zeros(4 * N + 1, dtype=np.int64)
        wantp[[0, 2 * N, 4 * N]] = 1
        okC1 &= np.array_equal(prod, wantp)
        agg[names[19]] &= bool(okC1)
        xp = np.concatenate([np.zeros(3, dtype=np.int8), x, np.zeros(3, dtype=np.int8)])   # positions -(2N-1)-3 ..
        win = xp[:-2] + xp[1:-1] + xp[2:]          # window sums centred at positions -(2N-1)-2 .. (2N-1)+2
        centred = win[1:-1]                        # centres -(2N) .. 2N  (these windows meet the support)
        okC2 = centred.min() >= 1
        inner = np.delete(centred, [0, 2 * N, 4 * N])
        okC2 &= bool(np.all(inner == 2)) and centred[0] == 1 and centred[4 * N] == 1 and centred[2 * N] in (1, 3)
        want = np.full(4 * N + 1, 2, dtype=np.int8)
        want[[0, 2 * N, 4 * N]] = 1
        okC2 &= np.array_equal(X[2 * N], want)
        agg[names[20]] &= bool(okC2)

    # trimmed history for the next level: window [-N, 2N] contains support for m <= N-1
    histt = [hv[-N - lo:2 * N - lo + 1] for hv in hist[:N]]
    for m, hv in enumerate(hist[:N]):
        assert hv[:-N - lo].max(initial=0) == 0 and hv[2 * N - lo + 1:].max(initial=0) == 0
    prev = (N, -N, histt, Il, Ol)
    level[k] = round(time.time() - t0, 2)
    print("     level k=%d done in %.1fs" % (k, level[k]), flush=True)

for nm in names:
    rec("levels k<=%d: %s" % (K, nm), agg[nm])
print("     boundary probes (not claimed by the proof):")
seen = {}
for k, note in boundary_notes:
    key = note.split(":")[0]
    seen.setdefault(key, []).append((k, note.split(":", 1)[1].strip()))
bp = {}
for key, lst in seen.items():
    byval = {}
    for kk, v in lst:
        byval.setdefault(v, []).append(kk)
    bp[key] = byval
    print("       %s -> %s" % (key, byval))
RES["boundary_probes"] = bp

# ----------------------------------------------------------------------------------
# 7. is anything stated more generally than true?  spacings that are not powers of 2
# ----------------------------------------------------------------------------------
PLgood, Pgood, tot2M = [], [], []
for M in range(1, 97):
    lo, hist = pair_history(M, M - 1)
    I_, O_, seedok = [], [], True
    for m in range(M):
        I, OL, OR = IO(lo, hist[m], M)
        I_.append(I)
        O_.append(OL + OR)
        seedok &= hist[m][0 - lo] == 1 and hist[m][M - lo] == 1
    if I_ == O_:
        PLgood.append(M)
    v = hist[M - 1]
    if np.concatenate([v[:0 - lo], v[M + 1 - lo:]]).max(initial=0) <= 1 and v[1 - lo:M - lo].min(initial=1) >= 1:
        Pgood.append(M)
    # 'pair 1 2^(M-1) 1 has constant total 2M for M-1 steps'
    lo2, hi2 = -M - 3, 2 * M + 3
    u = np.zeros(hi2 - lo2 + 1, dtype=np.int8)
    u[0 - lo2:M - lo2 + 1] = 2
    u[0 - lo2] = u[M - lo2] = 1
    tots = [int(u.sum())]
    for _ in range(M - 1):
        u = step(u)
        tots.append(int(u.sum()))
    if all(tt == 2 * M for tt in tots):
        tot2M.append(M)
    if not seedok:
        general_notes.append("pair seeds not 1 for M=%d" % M)
pw = [1, 2, 4, 8, 16, 32, 64]
rec("generality probe: PL (I=O for all m<M) holds for exactly the powers of two among M<=96", PLgood == pw, "M with I=O: %s" % PLgood)
rec("generality probe: P-type statement holds for M in", True, "%s" % Pgood)
rec("by-product: pair 1 2^(M-1) 1 has total 2M for times 0..M-1 exactly when M is a power of 2 (M<=96)", tot2M == pw, str(tot2M))
rec("generality probe: 'both seeds of F^m(E_M) are 1 for m<M' holds for all M<=96", not general_notes, "; ".join(general_notes))

# by-product T(3*2^(k-1)+m') = 2^(k+1)+T(m')
ok = all(T[3 * (1 << (k - 1)) + mp] == (1 << (k + 1)) + T[mp] for k in range(1, TBIG) for mp in range(1 << (k - 1)))
rec("by-product T(3*2^(k-1)+m') = 2^(k+1)+T(m') (k < %d)" % TBIG, ok)

RES["_meta"] = {"K": K, "T_checked_to": NB, "seconds": round(time.time() - t00, 1), "fails": FAILS,
                "X_in_01_n_le_1024": zero_one_n}
with open(sys.argv[3] if len(sys.argv) > 3 else "/dev/null", "w") as fh:
    json.dump(RES, fh, indent=1)
print("\nTOTAL: %d checks, %d failed, %.1fs" % (len(RES) - 2, len(FAILS), time.time() - t00))
