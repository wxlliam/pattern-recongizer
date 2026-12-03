"""Write the wave-2 candidates of S2-round (ids S2-0035 ...).  Run once:  .venv/bin/python areas/round/wave2/record2.py"""
import sys, json, math
from pathlib import Path
from fractions import Fraction as F
from w2lib import *
from pools import binomg
from hunter import Ledger, budget
from hunter.detect import match
from hunter.prior_art import arxiv, oeis
import check_cluster as cc, check_gdet as cg
from scanD import rows
led = Ledger("S2-round")
EXISTING = set(led._records()); COUNTER = [35]   # resumable: an add whose planned id already exists is skipped
HYP = 496000
Q = {}
for line in (ROOT / "ledger" / "queries.jsonl").read_text().splitlines():
    try: d = json.loads(line)
    except Exception: continue
    c = d.get("candidate", "")
    if c.startswith("S2-w2"): Q.setdefault(c, []).append(d.get("qid") or d.get("id"))
def q(*tags, k=40):
    out = []
    for t in tags: out += [x for x in Q.get(t, []) if x]
    return out[:k]
ext_kup = arxiv.log_external("paper-read", "G. Kuperberg, Symmetry classes of alternating-sign matrices under one roof, arXiv math/0008184 (PDF fetched, Theorems 4-5, Tables 3-4 read)",
    "Theorem 5: A_UU^(2)(4n;2,1,1) and A_QT^(1)(4n;2) are products with factors 2(j-i)+1 and 4(j-i)+1. Table 4 polynomials at x=2, n=1,2,3: A_QT^(1): 1,5,105 (=A059490); A_UU^(2)(4n;x,1,1): 6,140; "
    "tilde A_UU^(2)(4n;x): 1,3,35 (= odd part of A059488); A_VHP^(2)(4n+2;x): 1,5,105; A_OO^(2)(4n;x,1): 2,8,160; A_V, tilde A_V, A_QT^(2): powers of 2; A_O: 1,3,39; A_UO^(1): 1,17; A_UO^(2): 6,596. "
    "No Toeplitz, Hankel, Delannoy, Schroeder or trinomial determinant in the paper. The sequences 3,15,385,33033 / 1,7,147,14553 / 3,21,539 / 1,5,429 / 1,21,7293 are not values of any Table 4 polynomial at x=2.", candidate="S2-w2-cluster")
ext_ws1 = arxiv.log_external("websearch", "Toeplitz plus Hankel determinant central binomial coefficients product formula exact evaluation",
    "no source for a Toeplitz+-Hankel determinant of central binomial coefficients; hits: Basor-Morrison arXiv 2506.16613 (rational symbols), Basor-Ehrhardt math/0008075 (T+H <-> Hankel), Hankel determinants of C(2n,n) (arXiv 1109.1449, 0902.1650, 1702.00741)", candidate="S2-w2-atoms")
ext_ws2 = arxiv.log_external("websearch", "Basor Ehrhardt Determinant computations for some classes of Toeplitz-Hankel matrices exact formula Jacobi weight",
    "arXiv 0804.3073 (exact identities for T+H determinants, Borodin-Okounkov type) and math/0008075 (Hankel <-> symmetric Toeplitz+Hankel); abstracts only, formulas not read", candidate="S2-w2-atoms")
S_CL = q("S2-w2-cluster") + [ext_kup]; S_AT = q("S2-w2-atoms") + [ext_ws1, ext_ws2]; S_D3 = q("S2-w2-del3", "S2-w2-schr"); S_G = q("S2-w2-gdet", "S2-w2-trinomial") + [ext_kup]; S_OS = q("S2-w2-onesided")

def add(**f):
    planned = f"S2-{COUNTER[0]:04d}"; COUNTER[0] += 1
    if planned in EXISTING: return planned
    f = {"hypotheses_tried": HYP, **f}
    c = led.add(**f); assert c.id == planned, (c.id, planned)
    print(c.id, f["status"], "-", f["statement"][:100]); return c.id

with budget("S2-round", "wave2 record2.py: evidence recomputation for the ledger (holdouts to n=60, kill counterexamples)") as bud:
    TH = "For a sequence a(0), a(1), ... and a number a0 put TH(a; a0; eps, c)_n = det[a(|i-j|) + eps*a(i+j+c)]_{0<=i,j<n}, where a(0) is replaced by a0 wherever index 0 occurs (on the diagonal, and in the Hankel term when i+j+c = 0). "
    # holdout numbers for surplus bits
    N = 60
    cb = [cc.Q(F(math.comb(2 * k, k), 4 ** k)) for k in range(2 * N + 8)]
    hold_atoms = [cc.th(cb, 1, 1, 0, n).numerator for n in range(13, N + 1)]
    sb_atoms = round(match.surplus_bits(hold_atoms, fitted_params=6, hypotheses_tried=HYP), 0)
    D = [cc.Q(v) for v in cc.delannoy(2 * N + 8)]
    hold_d3 = [int(cc.th(D, 3, 1, 1, n)) for n in range(13, N + 1)]
    sb_d3 = round(match.surplus_bits(hold_d3, fitted_params=4, hypotheses_tried=HYP), 0)
    R22 = cg.trinomial_rows(2 * 40 + 30); t22 = lambda m, p: R22[m][p] if 0 <= p <= 2 * m else 0
    hold_g = [int(flint.fmpz_mat(n, n, [t22(i + j, 2 * i) for i in range(n) for j in range(n)]).det()) for n in range(7, 41)]
    sb_g = round(match.surplus_bits(hold_g, fitted_params=3, hypotheses_tried=HYP), 0)
    print("surplus bits:", sb_atoms, sb_d3, sb_g)

    # ---------------- survivors
    add(area="determinants of structured matrices", kind="product",
        statement="Take the numbers c(k) = C(2k,k)/4^k = 1, 1/2, 3/8, 5/16, ... (central binomial coefficients, scaled) but change c(0) to 1 or 3, and form the n x n matrix with entries c(|i-j|) +- c(i+j+s). "
                  "For eight choices of sign, shift s and c(0) the determinant is a product of small primes only (below 8n+12), given by an explicit ratio formula; the numerators are 1, 7, 693, 1062347, ... / 3, 77, 29887, ... / 1, 21, 7293, ... / 5, 429, 600457, ...",
        formal=TH + "Let cb(k) = C(2k,k)/4^k. Claim: for a0 in {1,3} and (eps,c) in {(+1,0),(+1,1),(-1,1),(-1,2)}, v(n) = TH(cb; a0; eps, c)_n is nonzero and satisfies v(n+2)v(n)/v(n+1)^2 = q(n) for all n >= 1 with "
               "q = (8n+p1)(8n+p2)(8n+p3)(8n+p4) / (16 (4n+u-2)(4n+u)^2(4n+u+2)), where (p1,p2,p3,p4;u) = (-3,1,3,7;1) for (a0;eps,c) = (1;+,0), (1,5,7,11;3) for (1;+,1) and (3;+,0), (3,5,7,9;3) for (1;-,1), "
               "(7,9,11,13;5) for (1;-,2) and (3;-,1), (5,9,11,15;5) for (3;+,1), (11,13,15,17;7) for (3;-,2). Initial values v(1), v(2): (1;+,0): 2, 7/4; (1;+,1): 3/2, 77/64; (1;-,1): 1/2, 21/64; (1;-,2): 5/8, 429/1024; "
               "(3;+,0): 6, 77/4; (3;+,1): 7/2, 693/64; (3;-,1): 5/2, 429/64; (3;-,2): 21/8, 7293/1024. Only four different numerator sequences occur. In closed form e.g. 2^(m(2m+1)) TH(cb;1;-,2)_m = prod_{k=0}^{m-1} (8k+5)!!/((4k+1)!!(4k+3)!!).",
        source="scanA.py rerun with smoothness bound 8n+12 (W2_SLOPE=8): Toeplitz+-Hankel types over a pool of 466 sequences x 8 values of a(0); found as geg[1/4](1) = coefficients of (1-z)^(-1/2); then more.py atoms (ratio fit on n <= 24)",
        discovery_range="n = 1..12 (roundness), n <= 24 (ratio fit)", truth="Tested to N", truth_detail="N = 60 (every n from 1 to 60, all 8 determinants; exact fmpq determinants; numerator+denominator of the n = 60 values have about 4200-4400 digits); holdout 25..60",
        novelty="Not found by us",
        novelty_detail="Local OEIS snapshot and OEIS web search on the four numerator sequences (no hit); OEIS keyword searches; arXiv: 'central binomial coefficients + Toeplitz + determinant', 'associated Jacobi polynomials + Hankel determinant', "
                       "'Toeplitz+Hankel + determinant + binomial', 'Toeplitz plus Hankel + exact + Fisher-Hartwig'; 2 web searches (nearest: Basor-Ehrhardt math/0008075 and 0804.3073, Basor-Morrison 2506.16613 for rational symbols; Hankel determinants of C(2n,n)). "
                       "The symbol here is (1-z)^(-1/2) + (1-1/z)^(-1/2) -+ 1, which is not a pure Fisher-Hartwig symbol; for the pure symbol (a(0) = 2) see S2-0040.",
        status="survivor", surplus_bits=sb_atoms, searches=S_AT, script=".venv/bin/python areas/round/wave2/check_S2-0035.py 60",
        notes="The ratio q(n) has the shape of a Jacobi three-term-recurrence coefficient with a NON-INTEGER index shift, e.g. (1;+,0): b_{n-3/8}^2 for Jacobi parameters (1/2, 3/4) (an 'associated Jacobi' pattern). "
              "provable in principle by the holonomic ansatz for determinants (entries are hypergeometric in i, j). These eight determinants are the building blocks of wave 1's Delannoy determinants (S2-0037). "
              "Symbol sqrt-type exponents other than 1/2 (pool: (1+z)^r/(1-z)^s with r,s in {0,1/2,1,3/2,2,3}, Gegenbauer exponents 1/4..5/2) gave nothing with any of the 8 tried values of a(0).")
    add(area="determinants of structured matrices", kind="product",
        statement="Two siblings of wave 1's Delannoy determinants: (a) put 3 instead of 1 on the diagonal position D(0) of the central Delannoy numbers; (b) use the large Schroeder numbers 1, 2, 6, 22, 90, ... with 0 in place of the first one. "
                  "The same four Toeplitz+-Hankel determinants are again explicit products; one of them is exactly 6, 140, 12936, 4756752, ... (OEIS A059488, a 2-enumeration of alternating-sign matrices).",
        formal=TH + "D(k) = central Delannoy numbers (A001850), R(k) = large Schroeder numbers (A006318). Claims, with q(n) = v(n+2)v(n)/v(n+1)^2, n >= 1: "
               "TH(D;3;+,1): 6, 140, q = (4n+5)(4n+7)/(2n+3)^2 [so TH(D;3;+,1)_n = A059488(n), i.e. det[D(|i-j|) + 2*delta_ij + D(i+j+1)] = A_UU^(2)(4n;2,1,1)]; TH(D;3;+,0): 6, 60, q = (4n+1)(4n+5)/((2n+1)(2n+3)) for even n, (4n+3)(4n+7)/((2n+1)(2n+3)) for odd n; "
               "TH(D;3;-,2): -10, -420, q = -(4n+7)(4n+9)/((2n+3)(2n+5)); TH(D;3;-,1)_n = 0 for odd n. TH(R;0;+,1): 2, -20, q = -(4n+3)(4n+5)/((2n+1)(2n+3)); TH(R;0;-,1): -2, 28, q = (4n+3)(4n+7)/((2n+1)(2n+3)) for even n, (4n+1)(4n+5)/((2n+1)(2n+3)) for odd n; "
               "TH(R;0;-,2): -6, 140, q = (4n+5)(4n+7)/(2n+3)^2 [so |TH(R;0;-,2)_n| = A059488(n)]; TH(R;0;+,0)_n = 0 for odd n. The nonzero values of the two half-vanishing determinants are +-2^e times squares (see S2-0037).",
        source="scanA.py (a(0) variants a0, a0+-1, a0+-2, 0, 2a0, a0/2 over the pool; Narayana/Schroeder polynomials at weights t = 1..6, -1, -2); families.py",
        discovery_range="n = 1..12 (roundness), n <= 24 (ratio fit)", truth="Tested to N", truth_detail="N = 60 for the ratio formulas and the zero patterns (check_cluster.py 60); holdout 25..60; 700+ digit determinants at n = 50",
        novelty="Not found by us",
        novelty_detail="The NUMBERS 6, 140, 12936, ... are OEIS A059488 (Kuperberg, A_UU^(2)(4n;2,1,1)); the other sequences (6, 60, 3080, 528528; 10, 420, 72072; 2, 20, 840, 144144; 2, 28, 1176, 232848) are not in the local OEIS snapshot or OEIS web search. "
                       "The statement that these Toeplitz+-Hankel determinants of Delannoy / Schroeder numbers give them was not found: OEIS A059488 and A059490 entries do not mention Toeplitz, Hankel or Delannoy; arXiv queries 'Delannoy numbers + determinant + alternating sign matrices', "
                       "'Schroder paths + Toeplitz', 'Schroder numbers + Hankel + Toeplitz + determinant', 'Toeplitz + Hankel + Schroder numbers' returned nothing relevant; Kuperberg's paper read (no such determinant). Same phenomenon as wave 1's S2-0004..0007, which is under separate attack.",
        status="survivor", surplus_bits=sb_d3, searches=S_D3 + S_CL[:12], script=".venv/bin/python areas/round/wave2/check_S2-0036.py 60",
        notes="In symbol language (formal resummation, t = cos theta): Delannoy with a(0) = 1 or 3 is (sqrt(1-t) -+ sqrt(3-t))/sqrt(3-t), Schroeder with a(0) = 0 is -sqrt(3-t)(sqrt(3-t) + sqrt(1-t)). "
              "Grid scan (scanC.py): for a(k) = P_k(x) (Legendre) and the Schroeder analogue r_x(k), x on 86 rationals in [0,99], a(0) on 21 half-integers in [-4,6], 8 types: round ONLY at x = 3 (a0 = 1, 3; r: a0 = 0), x = 0 (same a0) and the trivial x = 1. "
              "x = 0, 3 (and -3 by the sign lemma) are exactly the values where (1-x)/2 is in {1/2, -1, 2}, i.e. the four singular points 0, 1, infinity, (1-x)/2 in the variable sin^2(theta/2) are in harmonic position. Narayana/Schroeder weights t != 2, Gegenbauer exponents != 1/2, Jacobi P^(a,b)(x) with (a,b) != (0,0), q = -1 analogues: nothing.")
    add(area="determinants of structured matrices", kind="equality",
        statement="All of wave 1's Delannoy determinants, and their Schroeder siblings, are (up to sign and an explicit power of 2) products of at most two much simpler determinants of half the size built from central binomial coefficients, or a single determinant of the classical symbol sqrt((1+z)/(1-z)). "
                  "In particular the two products wave 1 could not identify are S_m = 2^(2m+1) * prod_{k<m} (8k+5)!!/((4k+1)!!(4k+3)!!) and |X_n| = 4^n * s_floor(n/2) * J_ceil(n/2).",
        formal=TH + "cb(k) = C(2k,k)/4^k; FH(k) = [z^k] sqrt((1+z)/(1-z)) = cb(floor(k/2)); D = central Delannoy; R = large Schroeder. Write A[a0;eps c] = TH(cb;a0;eps,c), F[eps c] = TH(FH;2;eps,c), u = ceil(n/2), d = floor(n/2). Claims (for all n >= 1, |.| = absolute value, e(n) an integer that is a quadratic polynomial in n on each parity class): "
               "|TH(D;1;-,1)_n| = 2^(n^2-2) F[+0]_n;  |TH(D;1;+,0)_n| = 2^e F[-1]_(n-1);  |TH(D;1;-,2)_n| = 2^(n^2+2n) A[1;+1]_u A[1;-2]_d;  |TH(D;1;+,1)_n| = 2^(n(n+1)) (A[1;-2]_d)^2 for odd n and 0 for even n; "
               "|TH(D;3;+,0)_n| = 2^(n(n+1)) A[1;+1]_u A[1;-2]_d;  TH(D;3;+,1)_n = 2^(n(n+1)) F[-2]_n;  |TH(D;3;-,1)_n| = 2^e (A[1;-2]_d)^2 for even n, 0 for odd n;  |TH(D;3;-,2)_n| = 2^e A[1;-2]_u A[3;-2]_d; "
               "|TH(R;0;+,0)_n| = 2^e (A[1;-1]_d)^2 for even n, 0 for odd n;  |TH(R;0;+,1)_n| = 2^(n(n+1)) A[1;-1]_u A[1;-2]_d;  |TH(R;0;-,1)_n| = 2^e A[1;-1]_u A[3;+1]_d;  |TH(R;0;-,2)_n| = 2^(n(n+1)) F[-2]_n. "
               "Closed forms: with s_m = prod_{k=0}^{m-1} (8k+5)!!/((4k+1)!!(4k+3)!!) = 2^(m(2m+1)) A[1;-2]_m (1, 5, 429, 600457, ...) and J_m = 3 prod_{k=0}^{m-2} (8k+11)!!/((8k+9)(4k+5)!!(4k+3)!!) = 2^(m(2m-1)) A[1;+1]_m (3, 77, 29887, ...): "
               "wave 1's S_m = sqrt|det[D(|i-j|)+D(i+j+1)]_(2m+1)| = 2^(2m+1) s_m and |X_n| = |det[D(|i-j|)-D(i+j+2)]_n| = 4^n s_d J_u.",
        source="more.py ident: brute-force search over pairs of atom determinants (12 atoms, 5 size patterns) for each of the 12 target determinant sequences, n <= 16; exponent patterns read off",
        discovery_range="n = 1..16", truth="Tested to N", truth_detail="N = 60 (check_cluster.py 60 verifies every identity up to a power of 2 whose exponent has constant second differences on each parity class, plus the two closed forms; holdout 17..60)",
        novelty="Not found by us",
        novelty_detail="Searches as for S2-0035 and S2-0036 (OEIS local/web on s = 1, 5, 429, 600457 and J = 3, 77, 29887 and X = 3, 15, 385, 33033: no hit; arXiv and web queries listed there). Kuperberg's Table 4 (read): none of the irreducible x-enumeration polynomials takes the values 3,15,385 / 1,5,429 / 3,77 at x = 2, so S_m and X_n were not identified with a 2-enumeration of a symmetry class; "
                       "tilings scan (Aztec-diamond pieces, fortress regions; tilings2.py) found no region with these odd parts. Reference enumerations for quartered Aztec diamonds and Aztec triangles were NOT reproduced (region definitions not at hand).",
        status="survivor", surplus_bits=sb_d3, searches=S_AT + S_CL[:10], script=".venv/bin/python areas/round/wave2/check_S2-0037.py 60",
        notes="This places the wave-1 phenomenon on a map: Delannoy (Legendre x = 3) <-> Legendre x = 0 (proved to split into central-binomial blocks, S2-0041) <-> central-binomial atoms (S2-0035) and the pure Fisher-Hartwig symbol (Known, S2-0040). "
              "The half-size factorisation suggests a hidden parity splitting of the Delannoy matrix after a triangular change of basis; not found. A059490(2m) = s_m * s'_m with s' = 1, 1, 21, 7293, ... = numerators of A[1;-1].")
    add(area="determinant evaluations / lattice paths", kind="product",
        statement="Let t(m,p) be the coefficient of z^p in (1+2z+2z^2)^m. The n x n determinant of t(x+i+j, 2i) is the product over m < n of 2^m (2x+2m+1)(2x+2m+3)...(2x+4m-1)/(2m-1)!!, for every x. "
                  "At x = 0 and x = 1 it gives, up to the power 2^(n(n-1)/2), the two 'non-trivial' 2-enumerations of symmetric alternating-sign matrices: 1, 3, 35, 1617, ... and 1, 5, 105, 9009, ...",
        formal="t(m,p) = [z^p](1+2z+2z^2)^m = sum_k C(m,p-k) C(p-k,k) 2^(p-k) (a polynomial in m). Claim: G_n(x) := det[t(x+i+j, 2i)]_{0<=i,j<n} = prod_{m=1}^{n-1} [ 2^m * prod_{k=m}^{2m-1} (2x+2k+1) / (2m-1)!! ] as polynomials in x, for all n >= 1. "
               "Special cases: G_n(0) = 2^(n(n-1)/2) prod_{k=1}^{n-1} C(4k,2k)/C(2k,k) = 1, 6, 280, 103488, ... (odd parts = odd parts of A059488 = Kuperberg's tilde A_UU^(2)(4n;2) for n <= 3 by his Table 4); G_n(1) = 2^(n(n-1)/2) A059490(n) = 1, 10, 840, 576576, ... (A059490 = A_QT^(1)(4n;2)).",
        source="scanD.py: determinants of trinomial coefficients [z^p](1+bz+dz^2)^m with m and p affine in (i,j): 18 (b,d) x 8 x 16 x 3 x 3 = 20736 forms; gtable.py (shifts); gsym.py (symbolic x, n <= 6)",
        discovery_range="x = 0, 1 with n <= 12; symbolic x with n <= 6", truth="Tested to N",
        truth_detail="N = 40 for x in {0,1,2,3,7,20} (699-digit determinant at x = 0); for each n <= 12 the identity is PROVED as a polynomial identity in x by checking the n(n-1)+1 integers x = 0..n(n-1) (degree bound n(n-1)); check_gdet.py 12 40",
        novelty="Not found by us",
        novelty_detail="OEIS local + web on G_n(0), G_n(1), G_n(2), G_n(3) and their odd parts (1,7,231,33033,19815081; 1,9,429,94809): no hit; OEIS A006139 (central coefficients of (1+2z+2z^2)^n) mentions a Hankel transform only. arXiv: 'determinant + trinomial + alternating sign matrices', 'determinant + 1+2z+2z^2', "
                       "'2-enumeration + determinant + Schroder paths + product', 'Aztec + Lindstrom-Gessel-Viennot + quarter-turn', 'determinant evaluation + Gegenbauer + coefficients + product formula', 'Krattenthaler + trinomial coefficients', 'trinomial coefficients + determinant + product formula', 'central trinomial + determinant + closed form': nothing relevant. "
                       "Kuperberg's paper (read) has the numbers at x = 0, 1 as 2-enumerations but no such determinant. Very plausibly a disguised instance of a known binomial determinant evaluation (Krattenthaler's 'Advanced determinant calculus' was not checked line by line).",
        status="survivor", surplus_bits=sb_g, searches=S_G, script=".venv/bin/python areas/round/wave2/check_S2-0038.py 12 40",
        notes="Unique in the scan up to the scaling z -> lambda z: among 18 trinomials only b^2 = 2d works for this index pattern (1+2z+2z^2 has P(z)P(-z) = 1+4z^4; central coefficients are (2i)^m P_m(-i), Legendre at an imaginary point). "
              "Equivalent entry: t(m,2i) = [y^(2i)] (1+y^2)^m (1-y)^(2i-1-2m) (substitute z = y/(1-y)). Shifted variants: see S2-0052, S2-0053. provable in principle by Krattenthaler-style identification of factors or the holonomic ansatz. "
              "Same odd parts as wave 1's U_n and V_n: a direct link between this path-type determinant and the Delannoy Toeplitz+-Hankel determinants is not known to us.")
    # ---------------- non-survivors
    add(area="determinants of structured matrices", kind="closed_form",
        statement="Closed forms for the two products left unidentified in wave 1 (S_m from W_n, and X_n).",
        formal="S_m = 2^(2m+1) prod_{k=0}^{m-1} (8k+5)!!/((4k+1)!!(4k+3)!!) (2, 40, 13728, ...), |X_n| = 4^n s_floor(n/2) J_ceil(n/2) with s, J as in S2-0037. S_m/2^(2m+1) = 1, 5, 429, 600457, 13569551385; |X_n|/4^n = 3, 15, 385, 33033, 12821523.",
        source="ident.py / check_cluster.py", discovery_range="m <= 7, n <= 16", truth="Tested to N", truth_detail="N = 60 (n <= 60, m <= 29) in check_cluster.py", novelty="Not found by us",
        novelty_detail="same searches as S2-0037; sequences not in OEIS (local + web)", status="duplicate", drop_reason="closed-form restatement of wave 1's S2-0006 and S2-0007; contained in S2-0037", surplus_bits=sb_d3, searches=S_CL[:8],
        script=".venv/bin/python areas/round/wave2/check_cluster.py 60")
    add(area="determinants of structured matrices", kind="product",
        statement="For the pure Fisher-Hartwig symbol sqrt((1+z)/(1-z)) + its mirror image (coefficients 1,1,1/2,1/2,3/8,3/8,... with 2 on the diagonal) the four Toeplitz+-Hankel determinants are the classical Jacobi-weight products; their odd parts are exactly Kuperberg's two 2-enumeration sequences.",
        formal=TH + "FH(k) = C(2j,j)/4^j with j = floor(k/2). TH(FH;2;+,0): 4, 6, 35/4, 1617/128 (q = (4n+1)(4n+3)/(4(2n+1)^2)); TH(FH;2;+,1): 3, 21/4, 539/64 (q = (4n+1)(4n+7)/(4(2n+1)(2n+3))); TH(FH;2;-,1): 1, 5/4, 105/64, 9009/4096 (q = (4n+3)(4n+5)/(4(2n+1)(2n+3))); TH(FH;2;-,2): 3/2, 35/16, 1617/512 (q = (4n+5)(4n+7)/(4(2n+3)^2)). "
               "Each q(n)/4 is the monic Jacobi recurrence coefficient 4k(k+a)(k+b)(k+a+b)/((2k+a+b)^2((2k+a+b)^2-1)) with (a,b) in {(1/4,3/4),(-3/4,3/4),(1/4,-1/4),...} at k = n or n+1.",
        source="scanA.py (pool entry os[1/2,1/2,1,1], a(0) = 2)", discovery_range="n = 1..12", truth="Tested to N", truth_detail="N = 60 (check_cluster.py)", novelty="Known",
        novelty_detail="Instance of a classical parametric family: for an even symbol, T_n(a) +- H_n(a) determinants are Hankel determinants of a(cos theta) times a Jacobi factor (Basor-Ehrhardt, arXiv math/0008075), here the Jacobi weights (1-t)^(-1/4 +- 1/2)(1+t)^(1/4 +- 1/2), whose Hankel determinants are products of Jacobi polynomial norms (Szego). "
                       "Numerators 1, 5, 105, 9009 = OEIS A059490; 1, 3, 35, 1617 = odd part of A059488.",
        status="known", drop_reason="classical: Jacobi-weight Hankel determinants via the T+H <-> Hankel identity", surplus_bits=0.0, searches=S_OS + S_AT[:6], script=".venv/bin/python areas/round/wave2/check_cluster.py 60")
    add(area="determinants of structured matrices", kind="structure",
        statement="If a sequence vanishes at odd indices, its Toeplitz+-Hankel determinant with an even shift splits into two half-size determinants of the same kind built from the even-indexed terms.",
        formal=TH + "If a(k) = 0 for odd k and b(k) = a(2k), then TH(a;a0;eps,2c')_n = TH(b;a0;eps,c')_ceil(n/2) * TH(b;a0;eps,c'+1)_floor(n/2).",
        source="observation while explaining the Legendre x = 0 hits", discovery_range="n <= 12", truth="Proven", truth_detail="areas/round/wave2/proofs/lemmas.md, L2 (the matrix is block diagonal after sorting indices by parity)", novelty="Known",
        novelty_detail="elementary; standard parity decoupling", status="lemma", drop_reason="short elementary proof", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/check_cluster.py 30")
    add(area="determinants of structured matrices", kind="product",
        statement="The Toeplitz+-Hankel determinants of the Legendre values P_k(0) (with 1 or 3 on the diagonal) are round, with the same odd parts as the Delannoy ones.",
        formal=TH + "P0(k) = P_k(0). TH(P0;a0;eps,c) for a0 in {1,3}: e.g. TH(P0;1;-,2) = 3/2, 15/16, 385/512, 33033/65536 and X_n = (-1)^n 2^(n^2+2n) TH(P0;1;-,2)_n; TH(P0;1;+,0)_n = TH(cb;1;+,0)_ceil(n/2) TH(cb;1;-,1)_floor(n/2).",
        source="scanA.py (geg[1/2](0))", discovery_range="n = 1..12", truth="Tested to N", truth_detail="N = 50 (families.py 24 50: all 8 ratio formulas hold; 1400+ digits)", novelty="Not found by us", novelty_detail="searches of S2-0035; reduces to S2-0035 by the proved parity-block lemma S2-0041",
        status="duplicate", drop_reason="equals products of the central-binomial determinants of S2-0035 by lemma S2-0041 (and the sign lemma S2-0043)", surplus_bits=sb_atoms, searches=S_CL[:6], script=".venv/bin/python areas/round/wave2/families.py 24 50")
    add(area="determinants of structured matrices", kind="structure",
        statement="Replacing a(k) by (-1)^k a(k) turns a Toeplitz+Hankel determinant with odd shift into the Toeplitz-Hankel one, and changes nothing for even shifts.",
        formal=TH + "With a'(k) = (-1)^k a(k): TH(a';a0;eps,c)_n = TH(a;a0;eps(-1)^c,c)_n.", source="duplicates in scan A (x and -x; P_k(0) +H1 = -H1)", discovery_range="scan A hits", truth="Proven",
        truth_detail="areas/round/wave2/proofs/lemmas.md, L1 (conjugation by diag((-1)^i))", novelty="Known", novelty_detail="elementary", status="lemma", drop_reason="one-line proof", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/check_cluster.py 30")
    add(area="determinants of structured matrices", kind="structure",
        statement="On a grid of 86 values of x and 21 diagonal values, Toeplitz+-Hankel determinants of Legendre values P_k(x) are round only at x = 0 and x = 3 (diagonal 1 or 3), plus the degenerate x = 1.",
        formal="a(k) = P_k(x), k >= 1, a(0) = a0; x in {p/q <= 10: q <= 5, p <= 30} + {17, 19, 26, 99, ...} (86 values), a0 in {-4, -7/2, ..., 6}, 8 types (eps = +-1, c = 0..3); round = (4n+12)- resp. (8n+12)-smooth for n <= 12 with 3 values > 10^5. Hits: x = 0 and x = 3 with a0 in {1,3} and (eps,c) in {(+,0),(+,1),(-,1),(-,2)}; x = 1 (P_k(1) = 1, rank-one structure). Same for the Schroeder analogue r_x(k) = [z^k](1 - z - sqrt(1-2xz+z^2))/((x-1)z): only x = 0, 3 with a0 = 0.",
        source="scanC.py", discovery_range="86 x 21 x 8 x 2 = 28728 determinant sequences, n <= 12", truth="Tested to N", truth_detail="N = 12 on the stated finite grid (a search result, not a theorem: 'only' means only on this grid)", novelty="Not found by us",
        novelty_detail="no searches beyond those of S2-0036; wave 1 had 'x = +-3 is special' for symbolic x and one type", status="weak", drop_reason="negative search result on a finite grid; recorded as context for S2-0036 (harmonic-position remark)", surplus_bits=0.0, searches=S_D3[:4],
        script="W2_SLOPE=8 .venv/bin/python areas/round/wave2/scanC.py")
    add(area="alternating-sign matrices", kind="equality",
        statement="The odd part of OEIS A059488 (1, 3, 35, 1617, ...) agrees with the values at x = 2 of Kuperberg's polynomial 'A-tilde_UU^(2)(4n;x)' as far as his table goes.",
        formal="Kuperberg, math/0008184, Table 4: tilde A_UU^(2)(4n;x) = 1, x+1, x^3+4x^2+5x+1 for n = 1,2,3; at x = 2: 1, 3, 35 = prod_{k<n} C(4k,2k)/C(2k,k) = A059488(n-1)/2^(n-1).", source="reading Table 4 against the product sequences of the cluster",
        discovery_range="n = 1..3", truth="Tested to N", truth_detail="N = 3 (only three table entries available)", novelty="Not found by us", novelty_detail="paper read (Theorems 4, 5, Table 4); the factorisation A_HT^(2)(4n;x,1) = A_UU^(2)(4n;x,1,1) tilde A_UU^(2)(4n;x) is in Theorem 4, the x = 2 value of the second factor is not stated there",
        status="weak", drop_reason="three data points; probably implicit in Kuperberg's Theorems 4-5", surplus_bits=0.0, searches=[ext_kup], script="see novelty_detail (table lookup)")
    add(area="determinants of structured matrices", kind="product",
        statement="Toeplitz+-Hankel determinants of binomial coefficients C(r,k) factor into linear factors in r.",
        formal="det[C(r,i-j) + eps*C(r,i+j+c)]_{0<=i,j<n} (C(r,k) = 0 for k < 0) for (eps,c) in {(+,0),(+,1),(-,1),(-,2)} is a product of linear factors in r, e.g. n = 4, (+,0): (r-5)(r-4)(r-3)^2(r-2)(r-1)(r+2)(r+3)(r+4)^2(r+5)(r+6)/518400.",
        source="more.py sym (sympy, symbolic r)", discovery_range="n = 2..5 symbolic", truth="Tested to N", truth_detail="N = 5 symbolic in r; numeric r = +-1/2 to n = 30 (kills.py)", novelty="Known",
        novelty_detail="Instance of a classical family: Jacobi-Trudi type determinants for symplectic/orthogonal characters of rectangular shape specialised at 1^r (Weyl dimension formula), e.g. Krattenthaler, Advanced determinant calculus, Section 3 and 'Identities for classical group characters of nearly rectangular shape'; also Basor-Ehrhardt exact T+H formulas for symbols (1+z)^r",
        status="known", drop_reason="classical binomial determinant family", surplus_bits=0.0, searches=S_OS, script=".venv/bin/python areas/round/wave2/more.py sym")
    add(area="determinants of structured matrices", kind="product",
        statement="The same holds for the coefficients of (1-z^2)^b: lower-triangular Toeplitz plus or minus Hankel determinants are round for every exponent b tried.",
        formal="a(k) = [z^k](1-z^2)^b; det[a(i-j) 1_{i>=j} + eps*a(i+j+c)]_n, (eps,c) in {(+,0),(+,1),(-,1),(-,2)}, b in {+-1/2, 1/3, -2/3, 1/4, 3/4, +-5/2, 1/5, -7/3}: all (8n+40)-smooth for n <= 30.",
        source="scanB.py 1 (one-sided symbols), kills.py", discovery_range="n <= 10, b in {+-1/2, 1/4}", truth="Tested to N", truth_detail="N = 30 for 10 exponents x 4 types", novelty="Known",
        novelty_detail="reduces by the parity-block argument (proofs/lemmas.md L2, one-sided version) to the binomial case S2-0046 with symbol (1-w)^b", status="known", drop_reason="parity blocks + classical binomial family", surplus_bits=0.0, searches=S_OS,
        script=".venv/bin/python areas/round/wave2/kills.py")
    add(area="determinants of structured matrices", kind="product",
        statement="With one or two extra factors (1+z) the one-sided determinants stay round, and for one factor they factor completely into linear factors of the exponent.",
        formal="a(k) = [z^k](1+z)^m(1-z^2)^b, m in {1,2}; det[a(i-j) 1_{i>=j} + eps*a(i+j+c)]_n. m = 1 with b = r-1 symbolic: n = 4, (+,0): (r-3)(r-2)^2(r-1)(r+1)(r+2)/12; (-,2): r(r-4)(r-3)^2(r-2)(r+1)^2(r+2)^2(r+3)/1728. m = 1, 2 numeric: (8n+40)-smooth for n <= 30, 10 exponents, 4 types (80 sequences).",
        source="scanB.py 1 (hits with exponents (r, -s): r - (-s)... i.e. (1+z)^a(1-z)^b with a - b in {0,1,2}), more.py sym, kills.py", discovery_range="n <= 10; symbolic n <= 5", truth="Tested to N", truth_detail="N = 30 (numeric), N = 5 (symbolic r, m = 1)", novelty="Not found by us",
        novelty_detail="arXiv: 'Toeplitz + Hankel + determinant + triangular + binomial' (nothing), 'Basor Ehrhardt Toeplitz+Hankel determinant computations' (arXiv 0804.3073 found, formulas not read); expected to follow from the binomial family S2-0046 by elementary row/column operations",
        status="weak", drop_reason="held, but one step from a Known family and not pursued; low surprise", surplus_bits=20.0, searches=S_OS, script=".venv/bin/python areas/round/wave2/kills.py")
    # kills
    a3 = [F(0)] * 40
    base = [binomg(F(1, 4), k // 2) * (-1) ** (k // 2) if k % 2 == 0 else F(0) for k in range(40)]
    a = base
    for _ in range(3): a = [a[k] + (a[k - 1] if k else 0) for k in range(len(a))]
    v2 = det(lambda i, j: (a[i - j] if i >= j else 0) + a[i + j + 1], 2)
    add(area="determinants of structured matrices", kind="product",
        statement="Guess: the one-sided determinants stay round for any number m of extra factors (1+z). False from m = 3.",
        formal="a(k) = [z^k](1+z)^3(1-z^2)^b; det[a(i-j) 1_{i>=j} + a(i+j+1)]_n is not smooth: b = 1/4, n = 2 gives " + str(v2) + " = " + fstr(v2, 100) + "; 11 of the 40 (b, type) combinations fail by n <= 6.",
        source="kills.py", discovery_range="m = 0, 1, 2 (120 sequences, n <= 30)", truth="Refuted", truth_detail="m = 3, b = 1/4, (eps,c) = (+,1), n = 2: determinant " + str(v2) + " has the prime factor " + fstr(v2, 100).split("[")[-1].rstrip("]") + " (bound 8n+40 = 56)",
        novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="counterexample at m = 3", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/kills.py")
    def trik(b, d, M):
        R = rows(b, d, M)
        return lambda m, p: R[m][p] if (m >= 0 and 0 <= p <= 2 * m) else 0
    t = trik(2, 2, 60); v14 = det(lambda i, j: t(i + j, 2 * i - j), 14); v12 = det(lambda i, j: t(i + j, 2 * i - j), 12)
    add(area="determinant evaluations / lattice paths", kind="round",
        statement="The determinant of the trinomial coefficients [z^(2i-j)](1+2z+2z^2)^(i+j) has only small prime factors for every size up to 13, and then a large prime appears at size 14.",
        formal="t(m,p) = [z^p](1+2z+2z^2)^m; det[t(i+j, 2i-j)]_{0<=i,j<n} is (4n+12)-smooth for n = 1..13 (n = 12: " + fstr(v12, 60) + "), not for n = 14.",
        source="scanD.py, kills.py", discovery_range="n = 1..12", truth="Refuted", truth_detail="n = 14: determinant = " + fstr(v14, 68)[-90:] + " (non-smooth cofactor shown in brackets)", novelty="Not found by us", novelty_detail="no searches run: refuted first",
        status="killed", drop_reason="large prime factor at n = 14", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/kills.py")
    t2 = trik(1, 2, 60); w14 = det(lambda i, j: t2(i + 2, i + j + 3), 14)
    add(area="determinant evaluations / lattice paths", kind="round",
        statement="Same story for [z^(i+j+3)](1+z+2z^2)^(i+2): round up to size 13, not at size 14.",
        formal="det[[z^(i+j+3)](1+z+2z^2)^(i+2)]_{0<=i,j<n} is (4n+12)-smooth for n <= 13 and not for n = 14; in total 7 of the 254 distinct round-to-12 sequences of scan D die at n = 13 or 14.",
        source="scanD.py, kills.py", discovery_range="n = 1..12", truth="Refuted", truth_detail="n = 14: determinant = " + fstr(w14, 68)[-90:], novelty="Not found by us", novelty_detail="no searches run: refuted first",
        status="killed", drop_reason="large prime factor at n = 14 (matrix is rank-deficient-like for small n: few nonzero entries)", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/kills.py")
    # G shifted variants
    def Gs(tt, e, n): return int(flint.fmpz_mat(n, n, [t22(i + j + e, 2 * i + tt) for i in range(n) for j in range(n)]).det())
    p2 = all(abs(Gs(1, 1, n)) & (abs(Gs(1, 1, n)) - 1) == 0 for n in range(1, 31)); p2b = all(abs(Gs(1, 2, n)) & (abs(Gs(1, 2, n)) - 1) == 0 for n in range(1, 31))
    assert p2 and p2b
    add(area="determinant evaluations / lattice paths", kind="product",
        statement="Shifting the power of z by one in the trinomial determinant of S2-0038 gives pure powers of 2; shifting by two (with exponent offset 1) gives the 1, 5, 105, 9009 numbers again.",
        formal="t(m,p) = [z^p](1+2z+2z^2)^m. det[t(i+j+1, 2i+1)]_n = 2, 32, 4096, 4194304, ... and det[t(i+j+2, 2i+1)]_n = 4, 128, 32768, ... are powers of 2 for n <= 30; det[t(i+j+1, 2i+2)]_n = 2, 40, 6720, 9225216 has q(n) = 2(4n+3)(4n+5)/((2n+1)(2n+3)) (odd parts A059490) for n <= 40; "
               "det[t(i+j+e, 2i)]_n is covered by S2-0038 (x = e).",
        source="gtable.py, trinom.py", discovery_range="n <= 14", truth="Tested to N", truth_detail="N = 30 (powers of 2), N = 40 (ratio formula, trinom.py)", novelty="Not found by us", novelty_detail="searches of S2-0038; powers of 2 are the expected 2-enumeration / Aztec-diamond values",
        status="weak", drop_reason="siblings of S2-0038 without a parametric formula; pure powers of 2 are unsurprising", surplus_bits=30.0, searches=S_G[:10], script=".venv/bin/python areas/round/wave2/gtable.py 14")
    g4 = Gs(2, 2, 4)
    add(area="determinant evaluations / lattice paths", kind="round",
        statement="Guess: the shift-by-two variant stays round for larger exponent offsets. False at once.",
        formal="det[t(i+j+2, 2i+2)]_{0<=i,j<n} (t as in S2-0038): 8, 440, 182784, 589095936; the n = 4 value has a prime factor > 28.", source="gtable.py", discovery_range="offset e = 1 (n <= 14)", truth="Refuted",
        truth_detail="e = 2, n = 4: " + str(g4) + " = " + fstr(g4, 28), novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="counterexample at n = 4", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/gtable.py 14")
    add(area="determinant evaluations / lattice paths", kind="closed_form",
        statement="Two triangular cases explain most of the round trinomial determinants found by the scan.",
        formal="(a) det[[z^(2i-2j+1)](1+bz+dz^2)^(2i+1)]_n = b^n (2n-1)!!; (b) det[[z^i](1+bz+dz^2)^(i+j)]_n = b^(n(n-1)/2), for all b, d.", source="scanD.py hits (247 distinct sequences survive to n = 26; most have at most 5 distinct prime factors)", discovery_range="n <= 12, 18 pairs (b,d)",
        truth="Proven", truth_detail="areas/round/wave2/proofs/lemmas.md, L3 (triangular matrix; unitriangular change of basis P^j -> (P-1)^j)", novelty="Known", novelty_detail="elementary (Riordan-array type triangularity)", status="lemma",
        drop_reason="short elementary proof", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/trinom.py 40")
    add(area="determinant evaluations / lattice paths", kind="family",
        statement="About 240 further index patterns give trinomial determinants of the form (power of small primes) x (short product), e.g. 2^a 3^b 7 11 13; they were held out to size 26 but not analysed one by one.",
        formal="Entries [z^p](1+bz+dz^2)^m, m = al*i+be*j+e0, p = m+g1*i+g2*j+s on the grid of scanD.py; 254 distinct sequences round for n <= 12, 247 still (4n+12)-smooth for all n <= 26, of which only the S2-0038 family has more than 9 distinct primes at n = 12. The list is areas/round/wave2/out/scanD.jsonl and out/kills.json.",
        source="scanD.py, kills.py", discovery_range="n <= 12", truth="Tested to N", truth_detail="N = 26", novelty="Not found by us", novelty_detail="no individual searches; batch only. Expected to be instances of lemma S2-0054-type triangularity or of binomial determinants after factoring 1+bz+dz^2 = (1+uz)(1+vz)",
        status="weak", drop_reason="low complexity (geometric times short product), not examined individually", surplus_bits=0.0, searches=S_G[-4:], script=".venv/bin/python areas/round/wave2/scanD.py && .venv/bin/python areas/round/wave2/kills.py")
    add(area="perfect matchings, square-octagon lattice", kind="round",
        statement="Calibration on a lattice wave 1 did not touch: square pieces of the square-octagon lattice with alternate boundary vertices removed (fortresses) have 5^k or 2*5^k perfect matchings.",
        formal="n x n array of 4-cycles ('cities') joined by single edges to the four neighbouring cities; the degree-2 corner vertex of every second boundary city (sorted along each side) removed. Matchings for odd n = 3, 5, 7: 2*5^2, 5^6, 2*5^12 (drop pattern 'ENWS-alt'), and 5^2, 2*5^6, 5^12 for the complementary pattern.",
        source="tilings2.py (fortress scan: 6 shapes x 11 boundary patterns, Kasteleyn determinant on a Z^2 embedding with 3-step roads, checked against brute force)", discovery_range="n = 1..8", truth="Tested to N", truth_detail="N = 8 (n = 7 is the largest odd case)", novelty="Known",
        novelty_detail="Yang's fortress theorem (B.-Y. Yang, thesis 1991; Propp, 'Generalized domino-shuffling' / urban renewal): 5^(n^2/4), 5^((n^2-1)/4) or 2*5^((n^2-1)/4)", status="known", drop_reason="known theorem (calibration of the fortress generator)", surplus_bits=0.0,
        script=".venv/bin/python areas/round/wave2/tilings2.py")
    add(area="perfect matchings, square-octagon lattice", kind="structure",
        statement="Diamond-shaped pieces of the square-octagon lattice have 2^(odd) times a perfect square matchings; no other fortress-type family in the scan is round.",
        formal="Cities (k,l) with |k|+|l| < n, no vertices removed: 2, 2^5, 2^7 3^4, 2^9 367^2, 2^11 (239*283)^2, 2^21 (17*197*1051)^2 for n = 1..6; with all four road-less corners removed: 1, 1, 3^2, 37^2, 2^12 31^2, 2^2 37^4 173^2 (squares). 66 shape x boundary combinations were counted; besides the fortress (S2-0056) and forced cases (counts 1 or 2^n) none is smooth.",
        source="tilings2.py", discovery_range="n = 1..7", truth="Tested to N", truth_detail="N = 7", novelty="Not found by us", novelty_detail="no searches; the 'power of 2 times a square' shape is what Jockusch's theorem on 4-fold rotationally symmetric bipartite planar graphs and Ciucu's factorisation theorem predict (hypotheses not checked)",
        status="weak", drop_reason="generic symmetry explanation expected; squares with large prime factors, not round", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/tilings2.py")
    add(area="spanning trees", kind="round",
        statement="Spanning-tree counts of hypercubes, rook graphs, Johnson and Kneser graphs, cocktail-party and crown graphs and half graphs have only tiny prime factors.",
        formal="Matrix-tree counts for Q_n (n <= 9), K_n x K_n, J(n,2), K(n,2), K_2n minus a perfect matching, K_{n,n} minus a perfect matching, half graphs (n <= 12): all prime factors <= max(30, 3 sqrt(|V|)+10); e.g. Q_5: 2^46 3^10 5, K_5 x K_5: 2^16 5^22.",
        source="trees.py (31 parametrised families)", discovery_range="n = 2..12", truth="Tested to N", truth_detail="N = 12 (9 for hypercubes)", novelty="Known",
        novelty_detail="Laplacian-integral graphs: tau = (1/|V|) prod of nonzero Laplacian eigenvalues, which are small integers for Cayley graphs of (Z/2)^n, Hamming and Johnson schemes, threshold-like graphs (e.g. Stanley EC2 Ex. 5.62 for the hypercube; OEIS A006237)",
        status="known", drop_reason="integral Laplacian spectrum", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/trees.py")
    add(area="spanning trees", kind="structure",
        statement="The number of spanning trees of the n x n grid is n times a square (n odd) or 2n times a square (n even); for the n x n torus it is a square (n odd) or twice a square (n even).",
        formal="tau(P_n x P_n) = 2^(n-1) n (Q/n)^2 with Q an integer; tau(C_n x C_n) = square for odd n, 2*square for even n. Checked n = 2..12 (grid: 4, 192, 100352, 557568000, ...).",
        source="trees.py (square / k*square flags)", discovery_range="n = 2..12", truth="Proven", truth_detail="areas/round/wave2/proofs/lemmas.md, L4 (pair the Laplacian eigenvalues L(a,b) = L(b,a) resp. L(-a,-b); Galois invariance of the half product)", novelty="Known",
        novelty_detail="classical consequence of the eigenvalue product formula (the grid count is OEIS A007341; the 'n times a square' form is folklore, cf. Temperley's bijection and Jockusch's squarishness theorem); the entry text of A007341 read by the engine does not state it",
        status="lemma", drop_reason="short proof by eigenvalue pairing", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/trees.py")
    add(area="spanning trees", kind="round",
        statement="No other spanning-tree family in the scan is round: grids, Aztec-diamond graphs, triangular and honeycomb pieces, cylinders, king graphs, 3D grids all show large prime factors.",
        formal="24 of 31 families in trees.py have a prime factor above the bound by n <= 6 (e.g. triangular hexagon of side 5: a 29-digit prime cofactor).", source="trees.py", discovery_range="n = 2..12", truth="Tested to N",
        truth_detail="N = 12 (negative screen)", novelty="Not found by us", novelty_detail="no searches: nothing survived the screen", status="weak", drop_reason="negative screen recorded for completeness", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/trees.py")
    Dn = delannoy(200)
    vv = [det(lambda i, j: Dn[abs(i - j)] + Dn[i + j + 1] + 2, n) for n in range(1, 41)]
    assert all(is_smooth(v, 4 * n + 12) for n, v in zip(range(1, 41), vv))
    add(area="determinants of structured matrices", kind="round",
        statement="Wave 1's lead S2-0010 extended: the determinant of D(|i-j|) + D(i+j+1) + 2 stays round up to size 40.",
        formal="det[D(|i-j|) + D(i+j+1) + 2]_{0<=i,j<n}, D = central Delannoy: 6, 72, -2400, -758912, 282686976, ...; (4n+12)-smooth for n = 1..40.", source="wave-1 lead 3; more.py lead", discovery_range="n <= 12 (wave 1)", truth="Tested to N", truth_detail="N = 40",
        novelty="Not found by us", novelty_detail="no separate searches; a rank-one perturbation (all-twos matrix) of wave 1's W_n, so its value is det W + 2 * (sum of cofactors of W)", status="weak", drop_reason="rank-one perturbation of S2-0006; no closed form fitted", surplus_bits=40.0,
        script=".venv/bin/python areas/round/wave2/more.py lead")
    c1 = [det(lambda i, j: Dn[abs(i - j)] - (Dn[i + j - 1] if i + j >= 1 else 0), n) for n in range(1, 31)]
    U = [det(lambda i, j: Dn[abs(i - j)] - Dn[i + j + 1], n) for n in range(1, 31)]
    assert all(c1[n] == 3 * U[n - 1] for n in range(1, 30))
    add(area="determinants of structured matrices", kind="equality",
        statement="The shift c = -1 gives nothing further: det[D(|i-j|) - D(i+j-1)] (with D(-1) = 0) is 3 times wave 1's U of one size less.",
        formal="det[D(|i-j|) - D(i+j-1)]_{n+1} = 3 U_n for n = 1..29, U_n = det[D(|i-j|) - D(i+j+1)]_n; similarly the 14 distinct 'T: D, H: shifted D' hits of scanB2 and the 'T: shifted Schroeder (a0 = 2), H: Schroeder' hits reproduce the X, A059490 and s^2 sequences.",
        source="scanB.py 2", discovery_range="n <= 10", truth="Tested to N", truth_detail="N = 30", novelty="Not found by us", novelty_detail="duplicate of wave-1 sequences; no separate searches", status="duplicate", drop_reason="same sequences as S2-0004..0007 up to constants and an index shift", surplus_bits=0.0,
        script=".venv/bin/python areas/round/wave2/record2.py (assertion inside)")
    add(area="determinants of structured matrices", kind="family",
        statement="Mixed determinants 'Toeplitz part from one sequence, Hankel part from another' and non-symmetric Toeplitz symbols: about 380 round sequences among 416,000 tried, all of them trivial (rational symbols, pure Hankel, rank-one) or copies of the cluster.",
        formal="scanB.py: pool of 58 sequences (powers of the Schroeder series R, R^s/g = off-diagonal Delannoy numbers D(k,k+s), g^(+-1), g^(-3), Catalan powers, C(2k+s,k), (1+z)^r/(1-z)^s for 20 exponent pairs, Motzkin, central trinomial, P_k(2), P_k(5), P_k(0), ...); (1) t(k) = p(k), t(-k) = q(k), Hankel p: 207,936 determinant sequences, 132 distinct round; "
               "(2) Toeplitz p symmetric, Hankel h != p: 207,936, 251 distinct round (bound 8n+12). Non-trivial hits: one-sided symbols (S2-0046..0048), T: Delannoy with H: shifted Delannoy and T: shifted Schroeder with H: Schroeder (S2-0062), pure Hankel determinants (T = 0).",
        source="scanB.py 1, scanB.py 2 (bounds 4n+12 and 8n+12)", discovery_range="n <= 10", truth="Tested to N", truth_detail="N = 10 (screen only)", novelty="Not found by us", novelty_detail="no individual searches; batch classification by inspection of out/scanB1.jsonl, out/scanB2.jsonl",
        status="weak", drop_reason="screen-level family; every non-trivial member is recorded separately", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/scanB.py 1; .venv/bin/python areas/round/wave2/scanB.py 2")
    add(area="domino tilings", kind="round",
        statement="Pieces of Aztec diamonds cut by staircase lines through the centre: the quarter between two diagonal staircases has 1 or 2^(k(k+1)/2) tilings; no other piece among 255 cut combinations is round.",
        formal="Cells of AD(n) with y >= x + s1 and y >= -x - 1 + s2 (s1, s2 in {-1,0,1} matched): counts 2, 1, 2^3, 1, 2^6, 1, 2^10, 1, 2^15 for n = 2..10 (pattern s1 = s2 = 0). 255 combinations of up to four cuts (two diagonal staircases, x >= s3, y >= s4), n = 2..11: 17 distinct tileable families, none smooth except these, none with odd part in the cluster sequences.",
        source="tilings2.py", discovery_range="n = 2..11", truth="Tested to N", truth_detail="N = 11", novelty="Known", novelty_detail="the tileable quarter is an Aztec diamond of half the order plus forced dominoes (Elkies-Kuperberg-Larsen-Propp 2^(k(k+1)/2)); same type as wave 1's S2-0018-style hits",
        status="known", drop_reason="Aztec diamond with forced dominoes; the Jockusch-Propp quartered Aztec diamonds were not reproduced by these cuts", surplus_bits=0.0, script=".venv/bin/python areas/round/wave2/tilings2.py")
    bud["raw_hypotheses"] = 0
print("total candidates now:", len(led.all()))
