"""Write the S2-round ledger shard.  Run once:  .venv/bin/python areas/round/record.py"""
import sys, json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(Path(__file__).parent))
from hunter import Ledger
from hunter.detect import match
from hunter.prior_art import arxiv
import flint
from check_delannoy import delannoy

led = Ledger("S2-round")
assert not led._records(), "shard already written"
HYP = 48500
# query ids by candidate tag
Q = {}
for line in (ROOT / "ledger" / "queries.jsonl").read_text().splitlines():
    try: d = json.loads(line)
    except Exception: continue
    c = d.get("candidate", "")
    if c.startswith("S2-"): Q.setdefault(c, []).append(d.get("qid") or d.get("id"))
def q(tag, k=40): return [x for x in Q.get(tag, []) if x][:k]
ext = [arxiv.log_external("websearch", "Toeplitz plus Hankel determinant central Delannoy numbers product formula alternating sign matrices 2-enumeration",
                          "no source connecting Delannoy Toeplitz+-Hankel determinants to 2-enumerations; hits: Kuperberg math/0008184, Basor-Morrison 2506.16613 (rational symbols), Aigner 1810.08022", candidate="S2-delannoy-TH"),
       arxiv.log_external("websearch", "determinant of Legendre polynomials P_{|i-j|}(x) Toeplitz matrix evaluation x=3 Delannoy closed form",
                          "nothing on det[P_|i-j|(3)]; nearest: Granville, On a class of determinants, Fib. Quart. 27 (1989)", candidate="S2-delannoy-TH"),
       arxiv.log_external("paper-read", "A. Granville, On a class of determinants, Fibonacci Quarterly 27.3 (1989) 253-256 (pages 1-2 read)",
                          "evaluates HANKEL determinants of central coefficients of (a+bx+cx^2)^n (Lehmer's problem); no Toeplitz+-Hankel statement", candidate="S2-delannoy-TH"),
       arxiv.log_external("webfetch", "arxiv.org/abs/math/0008184 (Kuperberg, Symmetry classes of alternating-sign matrices under one roof), abstract only",
                          "abstract mentions 2-enumerations via Izergin-Korepin/Tsuchiya determinants and factor exhaustion; no Delannoy/Toeplitz/Hankel; OEIS A059488, A059490 cite its Theorem 5", candidate="S2-delannoy-TH")]
SD = q("S2-delannoy-TH") + ext

D = delannoy(200)
def dets(f, lo, hi): return [int(flint.fmpz_mat(n, n, [f(i, j) for i in range(n) for j in range(n)]).det()) for n in range(lo, hi)]
hold = dets(lambda i, j: D[abs(i - j)] - D[i + j + 1], 17, 60)
sb_del = round(match.surplus_bits(hold, fitted_params=4, hypotheses_tried=HYP), 0)

common = dict(hypotheses_tried=HYP)
def add(**f):
    f = {**common, **f}
    c = led.add(**f); print(c.id, f["status"], "-", f["statement"][:90]); return c.id

DEL = "D(n) = sum_{k=0..n} C(n,k) C(n+k,k) = 1, 3, 13, 63, 321, ... (central Delannoy numbers, OEIS A001850, = Legendre P_n(3)). All matrices are n x n with rows and columns indexed 0..n-1. "
NOV_DEL = ("Local OEIS snapshot and OEIS web search on the determinant values, on values with powers of 2 removed and on the equivalent moment sequence; OEIS keyword searches (Toeplitz Delannoy, Delannoy Hankel Toeplitz); "
           "9 arXiv queries (Toeplitz+Delannoy; Toeplitz+Hankel+Legendre; Toeplitz plus Hankel product formula; central Delannoy determinant; Toeplitz Hankel alternating sign matrices; ...); 2 web searches; Granville 1989 read (Hankel only). "
           "The NUMBERS are known: {}. What we did not find anywhere is the statement that a Toeplitz+-Hankel determinant of Delannoy numbers produces them. OEIS A001850 lists Hankel-determinant facts only.")
NOTE_DEL = ("Scans: among 441 Legendre-type sequences [z^n](1+bz+dz^2)^n (0<=b<=9, -8<=d<=12) x 9 Toeplitz+-Hankel types, and 42 zoo sequences x 9 derived x 8 geometric rescalings x 9 types (5292), "
            "ONLY b=3,d=2 (Delannoy) gave round determinants; for symbolic x, det[P_|i-j|(x) - P_{i+j+1}(x)] is not a product (irreducible factor of degree 4 at n=3), x=+-3 is special. "
            "Equivalent form found: with nu(2k) = 4^k C(2k,k), nu(2k+1) = 2 C(4k+2,2k+1) (1,4,8,40,96,504,...; moments of f -> E[f(2t-4)+f(t)-f(t-4)], t arcsine on [0,4]) one has "
            "V_n = 2^(2-n) det[nu(i+j)], U_n = (-1/2)^n det[nu(i+j+1)] (checked n<=24). Expected explanation: free-fermion six-vertex model / domino tilings of Aztec diamonds with U-turn or quarter-turn symmetry (Kuperberg 2002, Thm 5). "
            "provable in principle by the holonomic ansatz for determinants (Zeilberger; Koutschan-Thanatipanonda), entries being holonomic in i, j, or by identifying the J-fraction of nu (lambda_n = -(16n^2-1)/(4n^2-1)-type coefficients).")

# ---------------- calibration
add(area="domino tilings", kind="round", statement="Calibration: the Aztec diamond of order n has exactly 2^(n(n+1)/2) domino tilings.",
    formal="AD(n) = unit cells [x,x+1]x[y,y+1] with |x+1/2|+|y+1/2| <= n. Number of perfect matchings of its dual graph = 2^(n(n+1)/2), n=1..7, by Kasteleyn-signed biadjacency determinant (areas/round/tilings.py).",
    source="tilings.selftest()", discovery_range="n = 1..7", truth="Tested to N", truth_detail="N = 7 (engine calibration only)", novelty="Known",
    novelty_detail="Elkies, Kuperberg, Larsen, Propp 1992; OEIS A006125", status="known", drop_reason="calibration target", surplus_bits=0.0,
    script=".venv/bin/python areas/round/tilings.py")
add(area="lozenge tilings", kind="product", statement="Calibration: the number of lozenge tilings of a hexagon with sides a,b,c,a,b,c is MacMahon's box product.",
    formal="Perfect matchings of the honeycomb region dual to the hexagon H(a,b,c) (tilings.hexagon, brick-wall embedding in Z^2) equal prod_{i<=a,j<=b,k<=c} (i+j+k-1)/(i+j+k-2) for (a,b,c) in {(1,1,1),(2,2,2),(2,3,4),(3,3,3),(4,2,5),(5,5,5)}.",
    source="tilings.selftest()", discovery_range="6 triples up to (5,5,5)", truth="Tested to N", truth_detail="6 triples, largest (5,5,5) (engine calibration only)", novelty="Known",
    novelty_detail="MacMahon 1916; classical", status="known", drop_reason="calibration target", surplus_bits=0.0, script=".venv/bin/python areas/round/tilings.py")
add(area="Hankel determinants", kind="closed_form", statement="Calibration: the Hankel determinants of the Catalan numbers are all 1 (and the scan rediscovers the classical Motzkin, Schroeder, Bell, secant, tangent, Genocchi evaluations).",
    formal="det[Cat(i+j)]_{0<=i,j<n} = det[Cat(i+j+1)] = 1 for n = 1..16; found by detscan.py as 'periodic 1'.",
    source="detscan.py (42 sequences x 16 derived x 21 matrix types)", discovery_range="n = 1..16", truth="Tested to N", truth_detail="N = 16", novelty="Known",
    novelty_detail="classical (e.g. Krattenthaler, Advanced determinant calculus, Thm 33); local OEIS hits for the other classical Hankel transforms, e.g. A091810 (Genocchi), A047656", status="known",
    drop_reason="calibration target", surplus_bits=0.0, searches=q("S2-scan", 10), script=".venv/bin/python areas/round/detscan.py 16")

# ---------------- Delannoy Toeplitz +- Hankel
add(area="determinants of structured matrices", kind="product",
    statement="Take the central Delannoy numbers 1, 3, 13, 63, 321, ... and form the n x n matrix whose (i,j) entry is D(|i-j|) - D(i+j+1). Its determinant is, up to sign, 2^(2n-1) times the product of the ratios C(4k,2k)/C(2k,k) for k < n; it only has prime factors below 4n.",
    formal=DEL + "U_n := det[D(|i-j|) - D(i+j+1)]. Claim: U_n = (-1)^n 2^(2n-1) prod_{k=1}^{n-1} C(4k,2k)/C(2k,k) for all n >= 1 (U = -2, 24, -1120, 206976, -152216064, ...). Equivalently |U_n| = 2^n * A059488(n-1).",
    source="toeplitz_hankel.py / detscan.py: Toeplitz+-Hankel matrix types over a zoo of 42 sequences; roundness detector, then rational fit of U(n+2)U(n)/U(n+1)^2 = (4n+1)(4n+3)/(2n+1)^2",
    discovery_range="n = 1..16", truth="Tested to N", truth_detail="N = 130 (exact determinants, python-flint; all n from 1 to 130; holdout 17..130)", novelty="Not found by us",
    novelty_detail=NOV_DEL.format("|U_n|/2^n = 1, 6, 140, 12936, 4756752, ... is OEIS A059488, Kuperberg's A_UU^(2)(4n;2,1,1) (2-enumeration of UU-symmetric alternating-sign matrices, math/0008184 Thm 5)"),
    status="survivor", surplus_bits=sb_del, searches=SD, script=".venv/bin/python areas/round/check_S2-0004.py 60", notes=NOTE_DEL)
add(area="determinants of structured matrices", kind="product",
    statement="The n x n determinant with entries D(|i-j|) + D(i+j) built from central Delannoy numbers equals, up to sign, 2^(2n-1) times 1, 1, 5, 105, 9009, ..., the numbers that count (with weight 2) one factor of the quarter-turn symmetric alternating-sign matrices.",
    formal=DEL + "V_n := det[D(|i-j|) + D(i+j)]. Claim: V_n = (-1)^floor(n/2) * 2 * prod_{m=1}^{n-1} r(m), r(m) = 4 (4m-3)!!/((2m-3)!!(2m-1)!!) with (-1)!! = 1 (V = 2, -8, -160, 13440, 4612608, ...); equivalently V(n+2)V(n)/V(n+1)^2 = -(4n-1)(4n+1)/((2n-1)(2n+1)) and |V_n| = 2^(2n-1) * A059490(n-1).",
    source="same scan as S2-0004", discovery_range="n = 1..16", truth="Tested to N", truth_detail="N = 130 (all n from 1 to 130)", novelty="Not found by us",
    novelty_detail=NOV_DEL.format("|V_n|/2^(2n-1) = 1, 1, 5, 105, 9009, 3128697, ... is OEIS A059490, Kuperberg's A_QT^(1)(4n;2) (math/0008184 Thm 5); matched on 8 terms by local lookup and by the product formula to n = 130"),
    status="survivor", surplus_bits=sb_del, searches=SD, script=".venv/bin/python areas/round/check_S2-0005.py 60", notes=NOTE_DEL)
add(area="determinants of structured matrices", kind="closed_form",
    statement="The n x n determinant with entries D(|i-j|) + D(i+j+1) (central Delannoy numbers) is zero whenever n is even, and for odd n it is plus or minus a perfect square with only small prime factors (4, -1600, 188457984, ...).",
    formal=DEL + "W_n := det[D(|i-j|) + D(i+j+1)]. Claim: W_n = 0 for even n; W_{2m+1} = (-1)^m S_m^2 with S_0 = 2, S_1 = 40 and S_{m+2} S_m / S_{m+1}^2 = (8m+7)(8m+9)(8m+11)(8m+13)/((4m+3)(4m+5)^2(4m+7)) for m >= 0 (S = 2, 40, 13728, 76858496, ...).",
    source="same scan as S2-0004; square root and rational fit on n <= 44", discovery_range="n = 1..44 (zeros and squares seen on n <= 16; the degree-4 ratio formula fitted on n <= 44)",
    truth="Tested to N", truth_detail="N = 130 (all n from 1 to 130; holdout 45..130 for the ratio formula)", novelty="Not found by us",
    novelty_detail=NOV_DEL.format("S_m/2^(2m+1) = 1, 5, 429, 600457, ... is NOT in the OEIS (local + web search); the sibling determinants S2-0004/5 give A059488/A059490"),
    status="survivor", surplus_bits=round(sb_del - 40, 0), searches=SD, script=".venv/bin/python areas/round/check_S2-0006.py 60",
    notes=NOTE_DEL + " The vanishing for even n means the 2n x 2n symmetric Toeplitz matrix [D(|i-j|)] is singular exactly when 4 | size (S2-0008). A short proof of the vanishing (an explicit null vector) was not found in the time available.")
add(area="determinants of structured matrices", kind="product",
    statement="The n x n determinant with entries D(|i-j|) - D(i+j+2) (central Delannoy numbers) is again a product of small primes, with a two-step pattern: -12, 240, -24640, 8456448, ...",
    formal=DEL + "X_n := det[D(|i-j|) - D(i+j+2)]. Claim: X_1 = -12, X_2 = 240 and X(n+2)X(n)/X(n+1)^2 = (4n+e)(4n+e+4)/((2n+1)(2n+3)) with e = 3 for odd n, e = 1 for even n (n >= 1).",
    source="same scan as S2-0004; parity-split rational fit on n <= 44", discovery_range="n = 1..44", truth="Tested to N", truth_detail="N = 130 (all n from 1 to 130; holdout 45..130)",
    novelty="Not found by us", novelty_detail=NOV_DEL.format("|X_n|/4^n = 3, 15, 385, 33033, 12821523, ... is NOT in the OEIS (local + web search)"),
    status="survivor", surplus_bits=round(sb_del - 40, 0), searches=SD, script=".venv/bin/python areas/round/check_S2-0007.py 60", notes=NOTE_DEL)
add(area="determinants of structured matrices", kind="closed_form",
    statement="The symmetric Toeplitz matrix with entries D(|i-j|) (central Delannoy numbers) has determinant 1, -8, 48, 0, -19200, 1792000, -165580800, 0, ...: zero exactly when the size is a multiple of 4, and a product of small primes otherwise.",
    formal=DEL + "T_N := det[D(|i-j|)]_{N x N}. T_{2n} = U_n W_n and T_{2n+1} = V_{n+1} X_n / 2 with U, V, W, X as in S2-0004..0007; hence T_N = 0 iff 4 | N.",
    source="detscan.py matrix type Tsym", discovery_range="N = 1..16", truth="Tested to N", truth_detail="N = 130", novelty="Not found by us",
    novelty_detail="no OEIS match for 1,8,48,0,19200,1792000 (local + web); same searches as S2-0004", status="duplicate",
    drop_reason="follows from S2-0004..0007 by the general factorisation of a symmetric Toeplitz determinant into Toeplitz+-Hankel determinants (proofs/short_lemmas.md, toeplitz_split)",
    surplus_bits=sb_del, searches=SD, script=".venv/bin/python areas/round/check_delannoy.py 60")
add(area="Hankel determinants", kind="equality",
    statement="The Delannoy Toeplitz+-Hankel determinants are the same thing as the Hankel determinants of the mixed sequence 1, 4, 8, 40, 96, 504, 1280, 6864, ... (even terms 4^k C(2k,k), odd terms 2 C(4k+2,2k+1)).",
    formal="nu(2k) = 4^k C(2k,k), nu(2k+1) = 2 C(4k+2,2k+1). Then det[D(|i-j|)+D(i+j)]_n = 2^(2-n) det[nu(i+j)]_n and det[D(|i-j|)-D(i+j+1)]_n = (-1/2)^n det[nu(i+j+1)]_n.",
    source="derived by hand: Toeplitz+-Hankel = Hankel in w = z + 1/z; generating function sum mu_m t^m = 1/sqrt((1-2t)(1-6t)) + 1/sqrt((1+2t)(1-6t)) - 1/sqrt(1-4t^2), shifted by 2",
    discovery_range="n = 1..24", truth="Tested to N", truth_detail="N = 24 (derivation sketched in notes of S2-0004, not written out as a proof)", novelty="Not found by us",
    novelty_detail="nu and its Hankel transforms are not in the OEIS (local + web search)", status="duplicate", drop_reason="reformulation of S2-0004 and S2-0005, kept because it is the simplest object for a second implementation",
    surplus_bits=sb_del, searches=SD, script=".venv/bin/python areas/round/nu_scan.py")
add(area="determinants of structured matrices", kind="round",
    statement="Adding 2 to every entry of the matrix D(|i-j|) + D(i+j+1) keeps the determinant a product of small primes (6, 72, -2400, -758912, ...), so the sum of all cofactors of that matrix is round too.",
    formal=DEL + "det[D(|i-j|) + D(i+j+1) + 2] has all prime factors <= 4n+12 for n = 1..40. (By multilinearity this determinant is W_n + 2*(sum of all cofactors).)",
    source="th_zoo.py (derived sequence a+1)", discovery_range="n = 1..12", truth="Tested to N", truth_detail="N = 40 (largest prime factor <= 4n+12 for every n <= 40)", novelty="Not found by us",
    novelty_detail="no closed form extracted, no dedicated search; sibling of S2-0006", status="weak", drop_reason="sibling of S2-0006 without a guessed closed form; roundness only",
    surplus_bits=0.0, searches=SD[:4], script=".venv/bin/python areas/round/misc_checks.py")
add(area="determinants of structured matrices", kind="structure",
    statement="Among several thousand sequences tried, the central Delannoy numbers are the only ones whose Toeplitz+-Hankel determinants factor into small primes.",
    formal="Scan 1: a(n) = [z^n](1+bz+dz^2)^n, 0<=b<=9, -8<=d<=12, d != 0, 9 types det[a(|i-j|) + s a(i+j+r)], n<=12, criterion: all prime factors <= 4n+12 and > 40 bits. Scan 2: 42 zoo sequences x 9 derived x 8 rescalings a(n)t^n. Only (b,d)=(3,2) and its trivial variants pass. Scan 3 (nu-transform of 91 base sequences): only C(2n,n) and 4^n/(n+1).",
    source="toeplitz_hankel.py scan, th_zoo.py, nu_scan.py", discovery_range="1800 + 5292 + 252 determinant sequences, n <= 12", truth="Tested to N", truth_detail="7344 determinant sequences screened, each to n = 12",
    novelty="Not found by us", novelty_detail="not a statement one can look up; no searches beyond those of S2-0004", status="weak", drop_reason="a negative scan result, not a theorem; recorded because it says x = 3 is isolated",
    surplus_bits=0.0, script=".venv/bin/python areas/round/th_zoo.py")
# ---------------- kills
add(area="determinants of structured matrices", kind="round",
    statement="Guess: the same Toeplitz-minus-Hankel determinant built from P_n(5) = 1, 5, 37, 305, ... instead of P_n(3) is also a product of small primes. It is for n up to 4 and then stops.",
    formal="a(n) = sum_k C(n,k) C(n+k,k) 2^k (Legendre P_n(5)). det[a(|i-j|) - a(i+j+1)]_n has largest prime factor <= 13 for n = 1..4.",
    source="toeplitz_hankel.py", discovery_range="n = 1..4", truth="Refuted", truth_detail="n = 5: determinant = -2^10 3^4 7 11^2 13^2 * 1279; n = 7 contains the prime 2865683",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="fails at n = 5", surplus_bits=0.0, script=".venv/bin/python areas/round/misc_checks.py")
add(area="determinants of structured matrices", kind="round",
    statement="Guess: the Toeplitz determinant of the numbers D(n)+1 (Delannoy plus one) is a product of small primes. It is for sizes up to 12 and fails at 13.",
    formal="det[D(|i-j|) + 1]_{n x n} has all prime factors <= 4n+12 for n = 1..12 (2, -12, 0, 1728, -69120, 2688000, ...).",
    source="th_zoo.py flagged it as round on n <= 12", discovery_range="n = 1..12", truth="Refuted", truth_detail="n = 13: determinant = -2^25 11^5 13^5 17^2 19^3 * 1699",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="fails at n = 13 (prime 1699)", surplus_bits=0.0, script=".venv/bin/python areas/round/misc_checks.py")
add(area="domino tilings", kind="closed_form",
    statement="Guess: from order 6 on, exactly one quarter of the tilings of an Aztec diamond contain a given central domino. True for orders 6 and 7, false for 8.",
    formal="P(n) = M(AD(n) minus the two cells [-1,0]x[-1,0], [0,1]x[-1,0]) / 2^(n(n+1)/2). Guess P(n) = 1/4 for all n >= 6.",
    source="holes_scan.py / aztec_holes.py", discovery_range="n = 3..7", truth="Refuted", truth_detail="n = 8: P = 55/256 (and n = 9: 73/256); the true pattern is S2-0029",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="fails at n = 8", surplus_bits=0.0, script=".venv/bin/python areas/round/aztec_holes.py 12")
add(area="determinants of structured matrices", kind="closed_form",
    statement="Guess: the Toeplitz determinant of Legendre polynomials det[P_|i-j|(x)] splits into linear factors (x-1), (x+1), (x-3), (x+3) with rational roots. True for sizes 1 to 4, false for 5.",
    formal="det[P_{|i-j|}(x)]_{n x n} as a polynomial in x: n=2: -(x-1)(x+1); n=3: 3(x-1)^2(x+1)^2/4; n=4: (x-3)(x-1)^3(x+1)^3(x+3)/16.",
    source="sympy factorisation", discovery_range="n = 1..4", truth="Refuted", truth_detail="n = 5: -5 (x-1)^4 (x+1)^4 (x^2+3)(3x^2-7)/256",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="fails at n = 5", surplus_bits=0.0,
    script=".venv/bin/python (see REPORT.md, 'Legendre symbolic' snippet)")
# ---------------- a(2i+j) lemmas
add(area="determinants of structured matrices", kind="product",
    statement="For the up-down (Euler zigzag) numbers 1, 1, 1, 2, 5, 16, 61, ... the determinant of the matrix with entries E(2i+j) is the product of k!(2k)!/2^k for k < n, although the ordinary Hankel determinants of E vanish infinitely often.",
    formal="E = A000111. det[E(2i+j)]_{0<=i,j<n} = prod_{k=0}^{n-1} k!(2k)!/2^k and det[E(2i+j+1)]_{0<=i,j<n} = prod_{k=0}^{n-1} k!(2k+1)!/2^k.",
    source="detscan.py matrix types A21_0, A21_1; ratio-of-ratios (2n+1)(n+1)^2", discovery_range="n = 1..16", truth="Proven",
    truth_detail="areas/round/proofs/zigzag21.md (E(k) = 2 i^(k+1) Li-type moment with half weight at 0; Cauchy identity for even orthogonal characters at the identity); also checked for n <= 30 and the general-q identity for n <= 7",
    novelty="Not found by us", novelty_detail="OEIS web + local: no entry for 1,1,12,6480,391910400 or 1,3,180,680400; 2 arXiv queries (Euler numbers + orthogonal characters / Cauchy identity) returned nothing relevant",
    status="lemma", drop_reason="short proof from a named theorem (Cauchy identity for orthogonal characters + Weyl dimension formula)", surplus_bits=round(match.surplus_bits([math.factorial(k) for k in range(17, 30)], 2, HYP), 0),
    searches=q("S2-zigzag21"), script=".venv/bin/python areas/round/check_zigzag21.py 30")
add(area="determinants of structured matrices", kind="product",
    statement="For the Fubini (ordered Bell) numbers 1, 1, 3, 13, 75, ... the determinant of the matrix with entries F(2i+j+1) is a product of small primes (1, 36, 311040, ...), but the one with entries F(2i+j) is not.",
    formal="Fub = A000670. d(n) = det[Fub(2i+j+1)]_{0<=i,j<n}: d(1)=1, d(2)=36, d(n+2)d(n)/d(n+1)^2 = 12(n+1)^2(2n+3).",
    source="detscan.py matrix type A21_1", discovery_range="n = 1..16", truth="Tested to N", truth_detail="N = 28; proof sketch in proofs/zigzag21.md (symplectic Cauchy identity at q = 1/2), not checked line by line",
    novelty="Not found by us", novelty_detail="OEIS web search 1,36,311040,2031663513600: no entry", status="lemma",
    drop_reason="same mechanism as S2-0016 with symplectic instead of orthogonal characters; explains why the unshifted determinant is not round", surplus_bits=0.0, searches=q("S2-fubini21"),
    script=".venv/bin/python areas/round/misc_checks.py")
add(area="determinants of structured matrices", kind="product",
    statement="The determinants of Catalan numbers C(2i+j) (1, 3, 32, 1232, 172032, ...) and of central binomial coefficients with the same index pattern factor into small primes.",
    formal="det[Cat(2i+j)]_{0<=i,j<n} and det[C(2(2i+j), 2i+j)]; instance a_i = 2i of det[Cat(a_i+j)] = prod_{i<j}(a_j-a_i) prod_i (i+n)!(2a_i)!/((2i)! a_i! (a_i+n)!).",
    source="detscan.py matrix types A21_0/1 on catalan, cbinom, cbinom_odd", discovery_range="n = 1..16", truth="Tested to N", truth_detail="N = 16 for roundness; the general formula checked for n <= 12 with a_i = 2i, 3i+1, i^2",
    novelty="Known", novelty_detail="classical parametric family: C. Krattenthaler, Determinants of (generalised) Catalan numbers, J. Statist. Plann. Inference 140 (2010), formula for det(C_{alpha_i+j}); itself a case of Lemma 3 of Advanced determinant calculus. Not in the OEIS as a sequence (local + web search on 1,3,32,1232,172032).",
    status="known", drop_reason="instance of Krattenthaler's det[C(alpha_i+j)] formula", surplus_bits=0.0, searches=q("S2-catalan21"), script=".venv/bin/python areas/round/misc_checks.py")
add(area="determinants of structured matrices", kind="product",
    statement="The determinants of factorials (2i+j)! and of double factorials with the same index pattern are products of small primes.",
    formal="det[(2i+j)!]_{0<=i,j<n} = prod_i (2i)! * prod_{i<j}(2j-2i); likewise det[(2(2i+j)-1)!!].", source="detscan.py A21 on fact, dfact", discovery_range="n = 1..16",
    truth="Proven", truth_detail="proofs/short_lemmas.md (vandermonde)", novelty="Known", novelty_detail="textbook: det[(x_i+j)!] is a Vandermonde determinant (e.g. Krattenthaler, Advanced determinant calculus, Section 2)",
    status="known", drop_reason="Vandermonde", surplus_bits=0.0, script=".venv/bin/python areas/round/detscan.py 16")
add(area="determinants of structured matrices", kind="product",
    statement="For walk-counting sequences that are products of two neighbouring Catalan-like numbers, such as 1, 1, 2, 4, 10, 25, 70, 196 (Young tableaux with at most 4 rows) or 1, 2, 6, 18, 60, 200 (quarter-plane walks), the determinants of a(2i+j) are products of small primes involving factors 3m+1, 3m+2.",
    formal="y(n) = Cat(floor((n+1)/2)) Cat(floor((n+2)/2)) (A005817), w(n) = C(n,floor(n/2)) C(n+1,floor((n+1)/2)) (A005566). det[y(2i+j)] = 1, 2, 10, 140, 8400, 1155000, ...; det[w(2i+j)] = 1, 6, 120, 5040, 1693440, ...; det[w(2i+j+1)] = 2, 12, 200, 23520, .... "
           "Ratios Q(n) = d(n+2)d(n)/d(n+1)^2 are the parity-split rational functions listed in the docstring of areas/round/check_a21.py. Family: a(n) = b(floor((n+s)/2)) c(floor((n+t)/2)), |s-t| = 1, b and c with ratio of the form const*(k+u)/(k+v).",
    source="detscan.py (syt4, midbinom a*a+), then interleave_scan.py (2160 screened, 96 distinct round instances)", discovery_range="n = 1..40 (rational fits)", truth="Proven",
    truth_detail="proofs/interleaved.md: reduction to Krattenthaler's Lemma 3; for y the resulting product is compared exactly with the determinant for n <= 30 (check_interleave_lemma.py); the three ratio formulas are verified for n <= 78 (check_a21.py)",
    novelty="Not found by us", novelty_detail="the four value sequences are not in the OEIS (web + local); 3 arXiv queries (Hankel + quarter plane walks; Gouyou-Beauchamps determinant; ...) nothing. The mechanism is Krattenthaler's Lemma 3, so an expert would not call it unknown.",
    status="lemma", drop_reason="direct application of Krattenthaler's Lemma 3 (Advanced determinant calculus)", surplus_bits=0.0, searches=q("S2-a21-walks"), script=".venv/bin/python areas/round/check_a21.py 60")
add(area="determinants of structured matrices", kind="round",
    statement="The same index pattern still gives products of small primes when one of the two interleaved factors is C(3k,k) or C(4k,2k), where the simple lemma no longer applies as stated.",
    formal="a(n) = Cat(floor((n+1)/2)) * C(3 floor(n/2), floor(n/2)); d(n) = det[a(2i+j)]_{0<=i,j<n} = 1, 3, 45, 15876, 6286896, ... has all prime factors <= 4n+12.",
    source="interleave_scan.py", discovery_range="n = 1..12", truth="Tested to N", truth_detail="N = 35 (roundness only; no closed form fitted)", novelty="Not found by us",
    novelty_detail="no dedicated search (sibling of S2-0020); presumably a multi-factor version of the same lemma (Krattenthaler's Lemmas 4-6)", status="weak",
    drop_reason="sibling of lemma S2-0020, no closed form extracted; provable in principle by the same determinant lemmas", surplus_bits=0.0, script=".venv/bin/python areas/round/misc_checks.py")
add(area="determinants of structured matrices", kind="product",
    statement="For the involution numbers 1, 1, 2, 4, 10, 26, 76, ... the determinant of the matrix with entries I(2i+j) is the product of 2^k k! for k < n.",
    formal="I = A000085. det[I(2i+j)]_{0<=i,j<n} = prod_{k=0}^{n-1} 2^k k! = 2^(n(n-1)/2) det[I(i+j)].", source="detscan.py A21 on invol", discovery_range="n = 1..16", truth="Proven",
    truth_detail="proofs/short_lemmas.md (invol21): Jacobi-Trudi determinant of the staircase, which is a 2-core, so the Schur function does not see p_2; checked n <= 40",
    novelty="Not found by us", novelty_detail="OEIS: the values are A108400 (Product 2^k k!), found by web search on 1,2,16,768,294912; the determinant link was not checked in the entry text", status="lemma",
    drop_reason="short proof (staircase is a 2-core)", surplus_bits=0.0, searches=q("S2-invol21"), script=".venv/bin/python areas/round/misc_checks.py")
add(area="Hankel determinants", kind="product",
    statement="The Hankel determinants of (2n+1) times the secant numbers (1, 3, 25, 427, ...) are 4^(n(n-1)) times the product of k!^4.",
    formal="s(n) = (2n+1) E_{2n}, E_{2n} = 1, 1, 5, 61, 1385 (A000364). det[s(i+j)]_{0<=i,j<n} = 4^(n(n-1)) prod_{k<n} k!^4.", source="detscan.py: secant / (2n+1)a / H0", discovery_range="n = 1..16",
    truth="Tested to N", truth_detail="N = 30", novelty="Known",
    novelty_detail="classical parametric family: s(n)/4^n are the moments of the continuous dual Hahn polynomials with a=b=c=1/2 (weight |Gamma(1/2+ix)^3/Gamma(2ix)|^2); the product is read off lambda_k = 16 k^4. No OEIS entry found by local lookup.",
    status="known", drop_reason="J-fraction of a classical orthogonal polynomial family", surplus_bits=0.0, searches=q("S2-scan", 5), script=".venv/bin/python areas/round/misc_checks.py")
add(area="Hankel determinants", kind="closed_form",
    statement="Adding 1 to every Delannoy (or Schroeder, or Narayana-type) number changes the Hankel determinant from a power of 2 to that power of 2 times a small number growing like n: 2, 3, 3, 4, 6, 7, 7, 8, 10, 11, 11, 12, ...",
    formal="det[D(i+j)+1]_{0<=i,j<n} = 2^(n(n+1)/2-1) * c(n), c = 2,3,3,4,6,7,7,8,10,11,11,12,14,15,15,16,... (c(n+4) = c(n)+4). Similar quasi-polynomial cofactors for large/small Schroeder numbers and for sum_k N(n,k)3^k.",
    source="detscan.py: derived a+1 / matrix H0, and H0+J", discovery_range="n = 1..16", truth="Tested to N", truth_detail="N = 24", novelty="Not found by us",
    novelty_detail="local OEIS lookup on 2,12,96,2048,98304,7340032: no entry", status="lemma",
    drop_reason="rank-one update: det(H+J) = det(H)(1 + K_n(1,1)) with K_n the Christoffel-Darboux kernel at x = 1 of (shifted) Legendre polynomials; quasi-polynomial because P_k(-1/sqrt2)^2 2^k is 8-periodic up to scale. Not written out.",
    surplus_bits=0.0, searches=q("S2-scan", 5), script=".venv/bin/python areas/round/misc_checks.py")
add(area="determinants of structured matrices", kind="product",
    statement="For any sequence a, the determinant of the matrix with entries a(max(i,j)) is a(n-1) times the product of the differences a(i)-a(i+1); the scan flagged 30 such round cases.",
    formal="det[a(max(i,j))]_{0<=i,j<n} = a(n-1) prod_{i=0}^{n-2}(a(i)-a(i+1)).", source="detscan.py matrix type Hmax", discovery_range="n = 1..16", truth="Proven", truth_detail="proofs/short_lemmas.md (hmax)",
    novelty="Known", novelty_detail="folklore row reduction", status="lemma", drop_reason="one-line row reduction", surplus_bits=0.0, script=".venv/bin/python areas/round/detscan.py 16")
add(area="Hankel determinants", kind="product",
    statement="The determinant of the matrix with entries (2i+2j)!/((i+j)! i! j!) is a product of small primes: 1, 8, 768, 983040, ...",
    formal="det[C(2(i+j), i+j) C(i+j, i)]_{0<=i,j<n}.", source="detscan.py: cbinom / Hbin", discovery_range="n = 1..16", truth="Tested to N", truth_detail="N = 16", novelty="Known",
    novelty_detail="classical parametric family: after dividing rows and columns by i!, j! this is the Hankel determinant of Gamma(n+1/2) 4^n/sqrt(pi) (Laguerre moments), a Vandermonde-type evaluation",
    status="known", drop_reason="Laguerre moments", surplus_bits=0.0, script=".venv/bin/python areas/round/detscan.py 16")
add(area="Hankel determinants", kind="product",
    statement="The numbers E(n)+E(n+2) built from the zigzag numbers (2, 3, 7, 18, 77, ...) have Hankel determinants that are products of small primes, although those of E itself keep vanishing.",
    formal="b(n) = E(n)+E(n+2), E = A000111. d(n) = det[b(i+j+1)]_{0<=i,j<n} = 3, 18, 540, 145800, 551124000, ...: d(n+2)d(n)/d(n+1)^2 = (n+1)(n+4)/2.",
    source="detscan.py: zigzag / a+a++ / H1", discovery_range="n = 1..24", truth="Tested to N", truth_detail="N = 38", novelty="Known",
    novelty_detail="classical parametric family: E(n+1) are the moments of the Meixner-Pollaczek weight |Gamma(1+ix)|^2 (lambda = 1) and (1+x^2)|Gamma(1+ix)|^2 = |Gamma(2+ix)|^2, so b(n+1) are Meixner-Pollaczek moments with lambda = 2 and lambda_m = m(m+3)/2. OEIS web search on 3,18,540,145800,551124000: no entry.",
    status="known", drop_reason="J-fraction of Meixner-Pollaczek polynomials", surplus_bits=0.0, searches=q("S2-zigzagsum"), script=".venv/bin/python areas/round/misc_checks.py")
# ---------------- Prong A
add(area="domino tilings", kind="round",
    statement="A grammar of 19,862 one-parameter polygon regions on the square grid produced 75 regions with exactly as many domino tilings as an Aztec diamond; all 75 are an Aztec diamond plus forced dominoes.",
    formal="Regions = rows [L(y),R(y)], boundaries words of <= 4 blocks (step in {-1,0,1}) x (count in {1,n-1,n}), first row width in {1,2,n,n+1,2n} (domino_scan.py). 75 regions have M = 2^((n+1)(n+2)/2) for n=2..6; after repeatedly removing cells with exactly one neighbour (and the neighbour) each is AD(n+1).",
    source="domino_scan.py 4, domino_reduce.py", discovery_range="n = 2..6", truth="Tested to N", truth_detail="N = 6 for the counts; reduction to AD checked at n = 4", novelty="Known", novelty_detail="Aztec diamond theorem (EKLP 1992)",
    status="duplicate", drop_reason="same object as the Aztec diamond after forced dominoes", surplus_bits=0.0, script=".venv/bin/python areas/round/domino_scan.py 4 && .venv/bin/python areas/round/domino_reduce.py 4")
add(area="domino tilings", kind="product",
    statement="The only other round family in that grammar has (n+1) 2^(n(n+1)/2) tilings: 24, 256, 5120, 196608, ...",
    formal="Region(n): rows y=0..2n, L steps -1 (n times), 0, +1 (n-1 times); R steps +1 (n-1 times), 0, -1 (n-1 times), 0; first row width 2 (domino_scan.region). M = (n+1) 2^(n(n+1)/2).",
    source="domino_scan.py 4 (16 grammar words, one core region)", discovery_range="n = 2..6", truth="Tested to N", truth_detail="N = 14", novelty="Known",
    novelty_detail="OEIS A095340 (comment: number of perfect matchings of an n x (n+1) Aztec rectangle with the second vertex in the topmost row removed, = n 2^(n(n-1)/2)); Mills-Robbins-Rumsey / EKLP Aztec rectangle with one defect",
    status="known", drop_reason="Aztec rectangle with one defect", surplus_bits=0.0, searches=q("S2-aztec-strip"), script=".venv/bin/python areas/round/misc_checks.py")
add(area="domino tilings", kind="closed_form",
    statement="The chance that a random domino tiling of the Aztec diamond of order n contains a fixed central domino is exactly 1/4 when n leaves remainder 2 or 3 mod 4, and 1/4 minus or plus (C(2k,k)/2^(2k+1))^2 when n = 4k or 4k+1.",
    formal="P(n) = M(AD(n) minus cells [-1,0]x[-1,0] and [0,1]x[-1,0]) / 2^(n(n+1)/2). P(n) = 1/4 for n = 2,3 mod 4; P(4k) = 1/4 - e_k, P(4k+1) = 1/4 + e_k, e_k = (C(2k,k)/2^(2k+1))^2.",
    source="holes_scan.py (Aztec diamond minus 2 or 4 cells at 21 landmark positions; 614 regions), aztec_holes.py", discovery_range="n = 3..16", truth="Tested to N", truth_detail="N = 30",
    novelty="Known", novelty_detail="classical parametric family: placement probabilities of Cohn-Elkies-Propp, Local statistics for random domino tilings of the Aztec diamond (1996), given by Krawtchouk-type coefficients of (1+z)^a(1-z)^b; the centre is a special case (the formula in this form was not looked up)",
    status="known", drop_reason="instance of the Cohn-Elkies-Propp placement probability formula", surplus_bits=0.0, script=".venv/bin/python areas/round/misc_checks.py")
add(area="domino tilings", kind="equality",
    statement="Removing the central 2 x 2 block from an Aztec diamond leaves a region whose tiling count times the count for the full diamond is twice the square of the count with one central domino removed.",
    formal="M(AD(n)) * M(AD(n) minus the 4 central cells) = 2 * M(AD(n) minus 2 adjacent central cells)^2 for all n >= 2.", source="aztec_holes.py (ratios 1/8, 9/128, 25/128, 1/8, ...)", discovery_range="n = 3..16",
    truth="Proven", truth_detail="proofs/short_lemmas.md (holey_aztec): Kuo condensation on the central face + quarter-turn symmetry; checked n <= 28", novelty="Known",
    novelty_detail="Kuo, Applications of graphical condensation for enumerating matchings and tilings (2004); the holey Aztec diamond is in Propp's problem list", status="lemma",
    drop_reason="Kuo condensation plus symmetry", surplus_bits=0.0, script=".venv/bin/python areas/round/misc_checks.py")
add(area="lozenge tilings", kind="round",
    statement="In hexagons with one up- and one down-pointing unit triangle removed near the centre, the tiling count is a product of small primes exactly when the two triangles touch at a point (a 'bowtie') in suitable position; never when they are adjacent or apart.",
    formal="H(a,b,c) for 12 one-parameter shapes ((n,n,n), (n,n,n+1), (n,n,2n), (n,n+2,n), ...), U and D unit triangles at 9 x 9 offsets from the centre (lozenge_scan.py); criterion: largest prime <= a+b+c+2. 91 hits = 37 distinct sequences, all bowties, all still round at n = 9 or 10.",
    source="lozenge_scan.py, lozenge_kill.py (761 families screened)", discovery_range="n = 2..6", truth="Tested to N", truth_detail="N = 10 (9 for the shapes with a side 2n)", novelty="Known",
    novelty_detail="classical parametric family: T. Eisenkoelbl, Rhombus tilings of a hexagon with two triangles missing on the symmetry axis (Electron. J. Combin. 6 (1999) R30), solving a problem of Propp; later bowtie results of Ciucu, Krattenthaler, Lai, Rohatgi. Individual instances were not matched to her parametrisation.",
    status="known", drop_reason="Eisenkoelbl's bowtie-on-the-axis family", surplus_bits=0.0, script=".venv/bin/python areas/round/lozenge_scan.py && .venv/bin/python areas/round/lozenge_kill.py")
add(area="domino tilings", kind="round",
    statement="Removing two or four cells at the tips of an Aztec diamond gives powers of 2 again; removing cells near the centre gives a power of 2 times an erratic small number, with no product pattern.",
    formal="holes_scan.py: AD(n) minus 2 or 4 cells from 21 landmarks; 126 tip-removal regions have M = 2^(k(k+1)/2) for a smaller k (forced dominoes); the centre removals have cofactors like 3, 5, 7, 11, 23, 29 that do not persist (e.g. pair {(-1,-1),(0,1)}: ratio to 2^(n(n+1)/2) = 1/8, 5/32, 9/64, 3/16, 9/64, 657/4096, ...).",
    source="holes_scan.py", discovery_range="n = 3..7", truth="Tested to N", truth_detail="N = 16 for seven centre configurations (aztec_holes.py)", novelty="Known",
    novelty_detail="tip removals reduce to smaller Aztec diamonds; centre removals are correlation functions computable from the inverse Kasteleyn matrix (Helfgott 2000; Cohn-Elkies-Propp 1996)",
    status="duplicate", drop_reason="tip removals are Aztec diamonds with forced dominoes; centre removals are not round beyond small n", surplus_bits=0.0, script=".venv/bin/python areas/round/aztec_holes.py 16")
add(area="determinants of structured matrices", kind="round",
    statement="Adding the identity matrix to a two-index array and asking for a round determinant only rediscovers the binomial case (cyclically symmetric plane partitions 2, 5, 20, 132, 1452, ...); Delannoy, Schroeder, ballot, Narayana arrays give nothing.",
    formal="det[c delta_ij + A(i+r,j+s)]_{0<=i,j<n}, c in {1,-1,2,-2,3}, r,s in {0,1,2}, 18 arrays A (iplus_scan.py), n <= 12, criterion largest prime <= 4n+12 and > 40 bits. Hits: A = C(i+j,i) only (8 parameter choices).",
    source="iplus_scan.py (810 screened)", discovery_range="n = 1..12", truth="Tested to N", truth_detail="N = 12", novelty="Known",
    novelty_detail="Andrews 1979 (cyclically symmetric plane partitions, OEIS A005157) and its relatives (Ciucu-Eisenkoelbl-Krattenthaler-Zare; Koutschan-Kauers-Zeilberger)", status="known",
    drop_reason="Andrews' determinant; calibration of the scan", surplus_bits=0.0, script=".venv/bin/python areas/round/iplus_scan.py")
print("total", len(led._records()))
