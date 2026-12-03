"""Write areas/round/wave2/sequences.jsonl ({"name","desc","offset","terms"}) for the cross-area matcher.
Rational determinants are exported as the odd part of |numerator| (their denominators are powers of 2, asserted).
Usage: .venv/bin/python areas/round/wave2/gen_sequences.py"""
import json, sys
from pathlib import Path
from fractions import Fraction as F
from math import comb
sys.path.insert(0, str(Path(__file__).parent))
from check_cluster import th, Q, delannoy, schroeder, dfact
import check_mrr, check_gdet
N = 20; L = 2 * N + 8
def oddpart(v):
    v = abs(F(v)); n, d = v.numerator, v.denominator
    assert d & (d - 1) == 0, "denominator is not a power of 2"
    while n and n % 2 == 0: n //= 2
    return n
out = []
def add(name, desc, offset, terms): out.append({"name": name, "desc": desc, "offset": offset, "terms": [int(t) for t in terms]})
cb = [Q(F(comb(2 * k, k), 4 ** k)) for k in range(L)]
D = [Q(v) for v in delannoy(L)]; R = [Q(v) for v in schroeder(L)]
FH = [Q(F(comb(2 * (k // 2), k // 2), 4 ** (k // 2))) for k in range(L)]
P0 = [Q(F((-1) ** (k // 2) * comb(k, k // 2), 2 ** k)) if k % 2 == 0 else Q(0) for k in range(L)]
T4 = {"p0": (1, 0, "+", 0), "p1": (1, 1, "+", 1), "m1": (-1, 1, "-", 1), "m2": (-1, 2, "-", 2)}
for nm, a, a0s, what, ids in [("cb", cb, (1, 3), "a(k) = C(2k,k)/4^k", "S2-0035"), ("D", D, (1, 3), "a = central Delannoy numbers A001850", "S2-0036"),
                              ("R", R, (0,), "a = large Schroeder numbers A006318", "S2-0036"), ("FH", FH, (2,), "a(k) = [z^k] sqrt((1+z)/(1-z))", "S2-0040"),
                              ("P0", P0, (1, 3), "a(k) = Legendre P_k(0)", "S2-0041")]:
    for a0 in a0s:
        for t, (eps, c, sg, cc) in T4.items():
            v = [th(a, a0, eps, c, n) for n in range(1, N + 1)]
            d = f"det[a(|i-j|) {sg} a(i+j+{cc})]_(0<=i,j<n), {what}, a(0) replaced by {a0}"
            if all(x.denominator == 1 for x in v):
                add(f"w2_TH_{nm}{a0}{t}", d + f" ({ids})", 1, v)
            add(f"w2_TH_{nm}{a0}{t}_odd", "odd part of |numerator| of " + d + f" ({ids})", 1, [oddpart(x) for x in v])
s = [1]; J = [3]
for k in range(N): s.append(s[-1] * dfact(8 * k + 5) // (dfact(4 * k + 1) * dfact(4 * k + 3)))
for k in range(N): J.append(F(J[-1]) * dfact(8 * k + 11) / ((8 * k + 9) * dfact(4 * k + 5) * dfact(4 * k + 3)))
assert all(F(x).denominator == 1 for x in J) and s[:4] == [1, 5, 429, 600457] and J[:3] == [3, 77, 29887]
add("w2_s", "s_m = prod_{k<m} (8k+5)!!/((4k+1)!!(4k+3)!!); wave 1's S_m = 2^(2m+1) s_m, sqrt|det[D(|i-j|)+D(i+j+1)]_(2m+1)| (S2-0037)", 0, s)
add("w2_J", "J_m = 3 prod_{k<m-1} (8k+11)!!/((8k+9)(4k+5)!!(4k+3)!!), m >= 1; |det[D(|i-j|)-D(i+j+2)]_n| = 4^n s_floor(n/2) J_ceil(n/2) (S2-0037)", 1, J)
add("w2_X_over_4n", "|det[D(|i-j|)-D(i+j+2)]_n| / 4^n = s_floor(n/2) J_ceil(n/2), D = central Delannoy (S2-0037)", 1, [s[n // 2] * J[(n + 1) // 2 - 1] for n in range(1, N + 1)])
for x in range(4):
    add(f"w2_G_x{x}", f"G_n({x}) = det[[z^(2i)](1+2z+2z^2)^({x}+i+j)]_(0<=i,j<n) = prod_(m=1..n-1) 2^m prod_(k=m..2m-1)(2x+2k+1)/(2m-1)!! (S2-0038)", 1, [check_gdet.rhs(n, x) for n in range(1, N + 1)])
M = check_mrr.seq(2, 2, 1, 1, 1, -2, 0, 0, N + 4); W = check_mrr.seq(2, 2, 1, 1, 2, -1, 0, 0, N + 4)
add("w2_M", "M_n = det[[z^(2i-j)](1+2z+2z^2)^(i+j)]_(0<=i,j<n); all prime factors < 6n to n = 40, no formula (S2-0050)", 1, M)
add("w2_M_odd", "odd part of M_n = det[[z^(2i-j)](1+2z+2z^2)^(i+j)] (S2-0050)", 1, [oddpart(v) for v in M])
add("w2_M_sibling", "det[[z^(3i)](1+2z+2z^2)^(i+j)]_(0<=i,j<n); equals 2^C(n,2) M_n on all computed terms (S2-0050)", 1, W)
p = Path(__file__).parent / "sequences.jsonl"
with open(p, "w") as f:
    for r in out: f.write(json.dumps(r) + "\n")
print(len(out), "sequences ->", p)
for r in out:
    if r["name"] in ("w2_s", "w2_J", "w2_X_over_4n", "w2_G_x0", "w2_M", "w2_M_odd", "w2_M_sibling", "w2_TH_D3p1", "w2_TH_cb1m2_odd"): print(r["name"], r["terms"][:7])
print("sibling = 2^C(n,2) M_n for n <=", N + 4, ":", all(W[n] == 2 ** (n * (n + 1) // 2) * M[n] for n in range(N + 4)))
