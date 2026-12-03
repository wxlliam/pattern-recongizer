"""Exact Garden-of-Eden counts on rings by the transfer monoid (no state enumeration), used to PROVE the
coincidences of S6-0011 and certify the recurrences of S6-0012.
A ring word y has a preimage iff M_{y_1}...M_{y_n} (4x4 boolean) has a non-zero diagonal entry.  DP over the
finite monoid: v_n[M] = number of words of length n with product M.  The image count is u^T A^n v with A of size
s = |monoid|, hence C-finite of order <= s; two such sequences that agree on s + s' consecutive terms agree forever.
Run:  .venv/bin/python areas/automata/goe_tm.py"""
import sys, time; sys.path.insert(0, '.'); sys.path.insert(0, 'areas/automata')
from common import REPS88
from scan_ring import load
from hunter.detect import recur

def monoid(rule):
    def mat(y):
        m = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    if (rule >> (4*a + 2*b + c)) & 1 == y: m |= 1 << ((2*a + b)*4 + (2*b + c))
        return m
    def mul(A, B):
        C = 0
        for i in range(4):
            rowA = (A >> (4*i)) & 15; r = 0
            for k in range(4):
                if (rowA >> k) & 1: r |= (B >> (4*k)) & 15
            C |= r << (4*i)
        return C
    gens = [mat(0), mat(1)]; ident = sum(1 << (5*i) for i in range(4))
    idx = {ident: 0}; els = [ident]; trans = []
    i = 0
    while i < len(els):
        row = []
        for g in gens:
            B = mul(els[i], g)
            if B not in idx: idx[B] = len(els); els.append(B)
            row.append(idx[B])
        trans.append(row); i += 1
    good = [any((M >> (5*j)) & 1 for j in range(4)) for M in els]
    return trans, good

def goe_counts(rule, N):
    trans, good = monoid(rule); s = len(trans)
    v = [0]*s; v[0] = 1; out = [None]
    for n in range(1, N + 1):
        w = [0]*s
        for i, x in enumerate(v):
            if x:
                w[trans[i][0]] += x; w[trans[i][1]] += x
        v = w
        out.append(2**n - sum(x for x, g in zip(v, good) if g))
    return out, s

if __name__ == "__main__":
    S = load(); t0 = time.time()
    size = {}; G = {}
    for r in REPS88:
        _, s = goe_counts(r, 1); size[r] = s
    for r in REPS88:
        G[r], _ = goe_counts(r, min(2*size[r] + 2*max(size.values()) // 1 + 8, 400) if size[r] <= 200 else 60)
    bad = [r for r in REPS88 if G[r][3:27] != S[f"ring{r}.goe"]]
    print("transfer-monoid counts agree with the brute-force ring census (n = 3..26) for", 88 - len(bad), "of 88 rules; mismatches:", bad)
    groups = {}
    for r in REPS88: groups.setdefault(tuple(S[f"ring{r}.goe"]), []).append(r)
    proved = 0; total = 0
    for seq, rs in groups.items():
        if len(rs) < 2: continue
        total += 1; ok = True
        for a in rs[1:]:
            need = size[rs[0]] + size[a]
            if 3 + need > min(len(G[rs[0]]), len(G[a])) or G[rs[0]][3:3 + need + 1] != G[a][3:3 + need + 1]: ok = False
        proved += ok
        print("  group", rs, "monoid sizes", [size[r] for r in rs], "equality proved for all n >= 3:", ok)
    print("coincidence groups:", total, "proved:", proved)
    cert = 0; orders = {}
    for r in REPS88:
        s = size[r]
        if s > 80: continue
        seq = G[r][3:3 + 2*(s + 1) + 6]
        c = recur.cfinite(seq, margin=0) if len(set(seq)) > 1 else {"order": 0}
        if c: cert += 1; orders[r] = c["order"]
    print("GoE recurrence certified (2(s+1) exact terms) for", cert, "of 88 rules; orders:", orders)
    print("monoid sizes > 80 (not certified here):", {r: size[r] for r in REPS88 if size[r] > 80})
    print("time %.1fs" % (time.time() - t0))
