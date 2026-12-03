"""Write the ledger shard for S7-constants.  Was run once (python areas/constants/record.py --write); later corrections are in fixups.py."""
import sys, json, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2])); sys.path.insert(0, str(Path(__file__).resolve().parent))
from hunter import Ledger, budget
from hunter.detect import match
HERE = Path(__file__).resolve().parent
D = HERE / "data"
K = json.load(open(D / "oeis_key_lookups.json"))
PA = {}
for line in open(D / "prior_art.jsonl"):
    PA.update(json.loads(line))
def q(*keys):
    out = []
    for k in keys:
        for src in (K, PA):
            for kk, v in src.items():
                if k in kk and v["qid"] not in out:
                    out.append(v["qid"])
    return out
deep = json.load(open(D / "deep_1600000.json"))
census = json.load(open(D / "census_quad_2500_1000.json"))
quad = json.load(open(D / "quadratic_products.json"))
pcf = json.load(open(D / "pcf_verified.json"))
HYP = 1437 * 7 * 12          # constants x expansions x detectors
PY = ".venv/bin/python areas/constants/"
AREA = "expansions of constants"
RAW = 1437 * 7 * 12 + 8093 * 8092 // 2 + 1008 * 37 + 2650 + 2456 * 12 + 969 * 4
E = []
def add(**f):
    f.setdefault("area", AREA); f.setdefault("hypotheses_tried", HYP); f.setdefault("searches", [])
    E.append(f)
big = lambda bits, params=0, hyp=HYP: round(bits - 8 * params - math.log2(hyp), 1)

# ------------------------------------------------------------------ calibration (known)
add(kind="structure", statement="The continued fraction of e is 2; 1, 2, 1, 1, 4, 1, 1, 6, 1, ...: the even numbers separated by pairs of ones.",
    formal="e = [2; 1, 2k, 1]_{k>=1}: a(0)=2 and for j>=1, a(j) = 2(j+1)/3 if j = 2 mod 3, else 1.  Partial quotients certified from an arb ball of radius < 2^-3000 converted to an exact rational bracket.",
    source="calibration; detector progression_fits (quasi-polynomial in residue classes mod 3) on zoo constant exp(1/1)", discovery_range="first 150 partial quotients",
    truth="Tested to N", truth_detail="N = 562 certified partial quotients (3000-bit bracket), all equal to the formula; areas/constants/calibrate.py",
    novelty="Known", novelty_detail="Euler 1737; OEIS A003417. Hurwitz-type family e^(1/k), e^(2/k) (k odd) also rediscovered (S7-0040).",
    status="known", drop_reason="calibration target; classical", surplus_bits=big(562 * 2, 3), script=PY + "calibrate.py")
add(kind="structure", statement="The continued fraction of tanh(1) is 0; 1, 3, 5, 7, ...: the odd numbers.",
    formal="tanh(1) = [0; 1, 3, 5, ...], a(j) = 2j-1 for j>=1; certified from a 3000-bit arb bracket.",
    source="calibration; recur.polynomial on the partial quotients", discovery_range="first 150 partial quotients",
    truth="Tested to N", truth_detail="N = 209 certified partial quotients; areas/constants/calibrate.py",
    novelty="Known", novelty_detail="Lambert 1761 (continued fraction of tanh); OEIS A005408 as partial quotients of tanh(1).",
    status="known", drop_reason="calibration target; classical", surplus_bits=big(209 * 7, 2), script=PY + "calibrate.py")
add(kind="structure", statement="The Engel expansion of e - 2 is 2, 3, 4, 5, ...: every integer in turn.",
    formal="Engel expansion (x = 1/a1 + 1/(a1 a2) + ..., a_n = ceil(1/x_n), x_{n+1} = a_n x_n - 1) of e - 2 has a_n = n + 1.",
    source="calibration; recur.polynomial on Engel digits", discovery_range="first 150 digits",
    truth="Tested to N", truth_detail="N = 399 certified digits (cap of the routine) from a 3000-bit bracket; areas/constants/calibrate.py",
    novelty="Known", novelty_detail="Immediate from e = sum 1/n!; OEIS A028310 (Engel expansion of e).",
    status="known", drop_reason="calibration target; restates the series for e", surplus_bits=big(399 * 7, 2), script=PY + "calibrate.py")
add(kind="structure", statement="The continued fraction of 1/2 + 1/4 + 1/16 + 1/256 + ... (exponents doubling) is built by repeated folding: each new block is the mirror image of everything before it.",
    formal="x = sum_{n>=0} 2^(-2^n).  CF(x) = [0; 1, 4, 2, 4, 4, 6, 4, 2, ...] equals OEIS A007400 term by term; mirror-block detector lib.palindrome_info finds a block covering > 40% of the certified prefix.",
    source="calibration; palindrome (fold) detector", discovery_range="first 99 partial quotients (all A007400 terms in the snapshot)",
    truth="Tested to N", truth_detail="N = 1024 certified partial quotients (3000-bit bracket); the first 99 agree with A007400 and the fold symmetry holds on all 1024",
    novelty="Known", novelty_detail="Shallit 1979 'Simple continued fractions for some irrational numbers'; Kmosek 1979; OEIS A007400.",
    status="known", drop_reason="calibration target; classical", surplus_bits=big(1024 * 2.3), script=PY + "calibrate.py")
add(kind="closed_form", statement="1/F(1) + 1/F(2) + 1/F(4) + 1/F(8) + ... (Fibonacci numbers at powers of two) equals (7 - sqrt 5)/2.",
    formal="sum_{n>=0} 1/F(2^n) = (7 - sqrt 5)/2 = [2; 2, 1, 1, 1, ...].  Bracket from partial sums (tail <= 4 x next term).",
    source="calibration; quasi-polynomial detector on the CF (eventually constant)", discovery_range="first 150 partial quotients",
    truth="Tested to N", truth_detail="N = 2000 certified partial quotients equal to [2; 2, 1, 1, ...], and the 3000-bit bracket overlaps the arb ball of (7 - sqrt 5)/2",
    novelty="Known", novelty_detail="Millin 1974 (Fibonacci Quart. problem H-237), Good 1974; Lucas 1878 for the general identity.",
    status="known", drop_reason="calibration target; classical telescoping", surplus_bits=big(2000), script=PY + "calibrate.py")

# ------------------------------------------------------------------ Lueroth
t = deep["lueroth_beta(c=2)"]["terms"]
add(kind="structure", statement="For a family of square-root numbers the Lueroth expansion (a cousin of the decimal expansion) is completely explicit: 2, 2, big, 2, 2, bigger, ..., where each big digit is one more than a term of the sequence c -> 2c^2 - 1. Example: sqrt(3) gives 2, 3, 2, 2, 8, 2, 2, 98, 2, 2, 18818, ...",
    formal="Lueroth map on (0,1]: a(x) = floor(1/x)+1, T(x) = a(a-1)x - (a-1).  For every integer c >= 2, beta(c) = 1 - (c-1)(c - sqrt(c^2-1))/2 has Lueroth digits 2, 2, c_0+1, 2, 2, c_1+1, ... with c_0 = c, c_{n+1} = 2 c_n^2 - 1.  T^2(sqrt(3)-1) = beta(7).",
    source="detector big_terms_nonlinear on Lueroth digits of zoo constants sqrt(3), sqrt(5), prod(1+1/F(2n)) (a(n+1) = 2(a(n)-1)^2 on the large digits)",
    discovery_range="2000-bit brackets: 24-27 digits of sqrt(3), sqrt(5) (7-8 large digits)",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0006.md (6-line computation with r^2 = 2cr - 1).  Also tested: c = 2..12 and sqrt(3), 51-55 certified digits each from 1,600,000-bit brackets, all as predicted.",
    novelty="Not found by us", novelty_detail="No OEIS entry has 'Lueroth' in its name; local lookups of 2,3,2,2,8,2,2,98,... and 8,98,18818,... empty (c_n itself is A002812-type). arXiv: Luroth+quadratic, 'Luroth series', Luroth+algebraic: nothing on Lueroth expansions of quadratic irrationals (Hone-Varona 2005.14590 treat continued fractions OF Lueroth series, a different question). Analogue of Cantor's product sqrt((c+1)/(c-1)) = prod(1+1/c_n) and of Shallit's Pierce expansions.",
    status="lemma", drop_reason="short elementary proof (Chebyshev doubling, same mechanism as Cantor's product)", surplus_bits=big(1.59e6, 3),
    searches=q("S7-0006", "l(u|ue)roth", "Luroth"), script=PY + "check_S7-0006.py", notes="top item of this strategy by surprise; a lemma, not a discovery")
nl = len(json.load(open(D / "census_quad_2500_1000.json"))["lueroth frac"])
add(kind="structure", statement="Among square roots of the non-square numbers up to 1500, exactly 28 have a sparse (explicit) Lueroth expansion, starting 3, 5, 8, 12, 24, 32, 42, 80, 96, 105; all others look random. Every sparse one falls into the single family of S7-0006.",
    formal="For non-square d <= 1500, frac(sqrt d) has fewer than 100 Lueroth digits certified by a 3000-bit bracket iff d in {3,5,8,12,24,32,42,80,96,105,128,135,156,288,320,384,410,432,512,540,600,810,875,1088,1152,1280,1305,1500}; in each case the tail is (2,2,c_n+1) with c_{n+1}=2c_n^2-1.  1 - frac(sqrt d) is never sparse for d <= 1000.  Of 1185 numbers (a + b sqrt d)/q mod 1 (d in {2,..,23} squarefree-ish list, q <= 7, b <= 4), 76 are sparse, all with the same (2,2) block.",
    source="areas/constants/probe_b2.py, probe_b3.py, census_quad.py", discovery_range="d <= 60 (7 sparse values)",
    truth="Tested to N", truth_detail="N = 1500 for d (holdout d = 61..1500 found 21 more sparse d and no other block pattern); 399 digits or 3000 bits per number",
    novelty="Not found by us", novelty_detail="OEIS local lookup of the list of d: no hit; no Lueroth entries in OEIS names; arXiv searches as for S7-0006.",
    status="weak", drop_reason="explained: the orbit lands on beta(c) of S7-0006 within the first few digits or (heuristically) never, because the sqrt(d)-coefficient grows by a(a-1) per step; density of sparse d falls (13, 5, 3, 2 per 250)",
    surplus_bits=40.0, searches=q("S7-0007", "l(u|ue)roth"), script=PY + "probe_b2.py 3000 1500", notes="provable in principle for each fixed d by following finitely many digits; the 'never later' part is heuristic")

# ------------------------------------------------------------------ Pierce squares
add(kind="structure", statement="Take 3, then keep squaring and subtracting one: 3, 8, 63, 3968, ...  The alternating sum 1/3 - 1/8 + 1/63 - ... has a Pierce expansion made only of perfect squares: 4, 9, 16, 441, 246016, ...",
    formal="c >= 3 integer, x_0 = c, x_{n+1} = x_n^2 - 1, S = sum_{n>=0} (-1)^n/x_n.  Pierce digits (x = 1/p1 - 1/(p1p2) + ..., p = floor(1/x), x -> 1 - px): c+1, c^2, (c+1)(c-1)^2, then (x_2/x_0)^2, (x_3/x_1)^2, ...: the k-th digit (k = 1 first) is (x_{k-2}/x_{k-4})^2 for k >= 4, where x_{n+2}/x_n = x_n(x_n^2-2).  All digits are perfect squares exactly when c+1 is a square (c = 3, 8, 15, ...).",
    source="detector all_perfect_powers on Pierce digits of zoo constant QS-[3,0,-1]", discovery_range="c = 3, 8 digits (2000-bit bracket)",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0008.md (telescoping: 1/(x_n x_{n+1})^2 = 1/x_{n+1}^2 - 1/x_{n+1} + 1/x_n^2).  Tested for c = 3..12: 17-18 certified digits each (1,600,000-bit brackets).",
    novelty="Not found by us", novelty_detail="OEIS local: 4,9,16,441,246016,... ; 21,496,249921,... ; 5,16,45,3136,...: no hits. arXiv 'Pierce expansion'+quadratic, 'Pierce expansions': nothing matching. Same genre as Shallit, 'Some predictable Pierce expansions' (Fibonacci Quart. 1984) and Sondow 2009.14644.",
    status="lemma", drop_reason="telescoping identity, four lines", surplus_bits=big(1.59e6, 3), searches=q("S7-0008", "pierce expansion", "Pierce"),
    script=PY + "check_S7-0008.py")
add(kind="structure", statement="First guess from the previous item: for every starting value the Pierce digits of this alternating sum are all perfect squares.",
    formal="For x_0 = c >= 2, x_{n+1} = x_n^2 - 1: every Pierce digit of sum (-1)^n/x_n is a perfect square.",
    source="generalisation of the c = 3 data (8 square digits)", discovery_range="c = 3, digits 1..8",
    truth="Refuted", truth_detail="c = 4: third digit is 45 = 5*9 (and the first is 5); c = 2: digits 3, 5, 7, 65, 88, ... no squares among 166 certified digits.  Correct statement is S7-0008.",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="counterexample c = 4 (digit 45)", surplus_bits=0.0, hypotheses_tried=HYP,
    script=PY + "probe_a.py 20000")

# ------------------------------------------------------------------ Fermat sums
add(kind="equality", statement="The reciprocals of the Fermat numbers 3, 5, 17, 257, ... and the reciprocals of 3, 15, 255, 65535, ... (one less than the same powers of two) add up to exactly 1.",
    formal="sum_{n>=0} 1/(2^(2^n)+1) + sum_{n>=1} 1/(2^(2^n)-1) = 1.  Found as: CF of the first is [0;1,1,2,9,1,3,5,...], of the second [0;2,2,9,1,3,5,...] (equal tails).",
    source="tail-class matcher (tails.py) on continued fractions of zoo constants S+[2^+1|2^n] and S+[2^-1|2^n]", discovery_range="654 certified partial quotients (2000-bit brackets)",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0010.md (compare coefficients of 2^-m).  Bracket check: 1 lies in a bracket of width < 2^-1599992.",
    novelty="Not found by us", novelty_detail="OEIS A048650 (CF of sum 1/(2^2^m - 1), 20000 terms) read: no mention of Fermat numbers or of this complement; A173995 is about Fermat primes only. arXiv 'Fermat numbers'+'continued fraction'+reciprocals: only 1503.02797 (irrationality exponent 2). Elementary; very likely folklore (it is 1/(x-1) - 1/(x+1) = 2/(x^2-1) in disguise).",
    status="lemma", drop_reason="two-line elementary proof", surplus_bits=big(654 * 2.3), searches=q("S7-0010", "fermat", "Fermat numbers"), script=PY + "deep.py 1600000 relations")
add(kind="structure", statement="The continued fraction of the sum of reciprocals of the Fermat numbers is full of mirrors: around positions 44, 88, 171, 331, 658, 1267, 2538, 4990, 9891 the partial quotients read the same forwards and backwards, each time over a stretch about as long as the distance back to the previous mirror.",
    formal="x = sum_{n>=0} 1/(2^(2^n)+1), CF = [0; a1, a2, ...].  Maximal blocks a[s..s+L-1] symmetric about a 4-term core (indices 0-based from a0): (s,L) = (23,44), (45,86), (90,162), (171,322), (333,650), (659,1218), (1269,2538), (2539,4904), and one more cut by the end of data at (7733, >= 4318).  Largest partial quotient among the first 12051 is 2600.",
    source="palindrome detector; areas/constants/probe_c.py", discovery_range="654 partial quotients (blocks up to (171,322))",
    truth="Tested to N", truth_detail="N = 12051 certified partial quotients (40000-bit bracket): five further mirror blocks appear, sizes roughly doubling",
    novelty="Not found by us", novelty_detail="A048650 has the terms but no comment on symmetry; Bugeaud-Han-Wen-Yao 1503.02797 and Coons 2013 prove irrationality exponent 2 by Hankel determinants, no CF structure stated; arXiv 'folding lemma' search: nothing relevant.",
    status="weak", drop_reason="no exact rule for block lengths found; qualitatively explained by the folding lemma with a non-integer fold (new term = 1/(q(q+2)) instead of 1/(t q^2)), which preserves only about half of the mirrored block",
    surplus_bits=big(12051 * 1.2), searches=q("S7-0010", "Fermat numbers", "folding lemma"), script=PY + "probe_c.py 40000 'S+[2^+1|2^n]'")

add(kind="structure", statement="Besides the Engel and Lueroth rules there are other 'greedy' ways to expand a number, depending on a multiplier rule. Trying eight further rules on about 300 numbers turned up nothing that is not an Engel expansion in disguise.",
    formal="Oppenheim-type expansion: a = floor(1/x)+1, x -> r(a)(x - 1/a), for r(a) in {a-1, (a-1)^2, 2(a-1), a(a-1)/2, a+1, a^2-a-1, 2a, a^2-2a} (Engel is r = a, Lueroth r = a(a-1)).  Targets: sqrt(d), (1+sqrt d)/2 for non-square d < 40 and the arb-ball constants of the zoo (307 numbers, 2456 number-rule pairs).  Flagged (sparse or passing a detector): 30 pairs, all with r = 2a on constants whose Engel series has digits in arithmetic or polynomial progression (e^(1/k), sinh, cosh, Bessel values).",
    source="areas/constants/oppenheim.py with the detectors of lib.detect_all", discovery_range="2000-bit brackets, up to 300 digits per expansion",
    truth="Tested to N", truth_detail="N = 2000 bits per bracket (compute frontier of this side scan; no holdout run): 30 flagged of 2456, 0 flagged for the six rules other than r = 2a and for all quadratic irrationals",
    novelty="Known", novelty_detail="Oppenheim 1972 ('The representation of real numbers by infinite series of rationals', Acta Arith. 21); Galambos, 'Representations of real numbers by infinite series' (LNM 502). The 30 hits are the classical Engel series of S7-0041 rescaled.",
    status="duplicate", drop_reason="all hits are rescalings of the Taylor-series Engel expansions (S7-0041); nothing else flagged", surplus_bits=0.0, hypotheses_tried=2456 * 12,
    script=PY + "oppenheim.py 2000")

# ------------------------------------------------------------------ more Engel / Pierce lemmas
add(kind="structure", statement="The product (2/4)(4/6)(16/18)(256/258)... has Engel expansion 4, 6, 18, 258, 65538, ...: the same numbers as its own denominators.",
    formal="P = prod_{n>=0} y_n/(y_n+2), y_n = 2^(2^n) (equivalently prod (1 - 1/(2^(2^n - 1)+1))).  Engel digits a_n = y_n + 2.",
    source="detector nonlinear (a(n+1) = a(n)^2 - 4a(n) + 6) on Engel digits of zoo constant P-[2^+1|2^n-1]", discovery_range="8 digits (2000 bits)",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0013.md (P_k - E_k = 1/Q_k by induction).  Tested: 18 certified digits (1,600,000 bits).",
    novelty="Not found by us", novelty_detail="OEIS local lookup of 4,6,18,258,65538: only A073096 (a different object with the same values 2^(2^n)+2). Telescoping genre (Shallit; Erdos-Shallit).",
    status="lemma", drop_reason="telescoping product, short proof", surplus_bits=big(1.59e6, 3), searches=q("S7-0013"), script=PY + "deep.py 1600000 engel_prod")
add(kind="structure", statement="For 2, 6, 42, 1806, ... (each term is the previous one times itself plus one), the alternating sum of reciprocals has a continued fraction whose terms are all perfect squares.",
    formal="x_0 = c, x_{n+1} = x_n^2 + x_n; CF of sum (-1)^n/x_n is [0; c, 1, c^2, (c+1)^2, squares...]; c = 2 gives 1 - Cahen's constant.",
    source="detector big_terms_perfect_powers on CF of zoo constants QS-[2,1,0], QS-[3,1,0]", discovery_range="10 partial quotients (2000 bits)",
    truth="Tested to N", truth_detail="N = 18-20 certified partial quotients for each c = 2..8 (1,600,000-bit brackets), all squares from the 4th on",
    novelty="Known", novelty_detail="Davison & Shallit, 'Continued fractions for some alternating series', Monatsh. Math. 111 (1991); OEIS A006280 (Cahen's constant: 0,1,1,1,4,9,196,16641,...) matches c = 2 after the first term.",
    status="known", drop_reason="Davison-Shallit theorem (general starting value included)", surplus_bits=big(1.59e6), searches=q("cahen", "Cahen"), script=PY + "deep.py 1600000 cahen")
add(kind="structure", statement="For 2, 5, 29, 869, ... (square plus itself minus one), the sum of reciprocals has an Engel expansion in which every term of the sequence appears twice: 2, 3, 3, 5, 5, 29, 29, 869, 869, ...",
    formal="x_0 = c >= 2, x_{n+1} = x_n^2 + x_n - 1.  Engel digits of sum_{n>=0} 1/x_n: c, c+1, c(c+1)/2, x_1, x_1, x_2, x_2, ...",
    source="detector nonlinear on Engel digits of zoo constants QS+[c,1,-1], c = 2..5", discovery_range="16-18 digits (2000 bits)",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0015.md.  Tested: c = 2..12, 34-37 certified digits each (1,600,000 bits).",
    novelty="Not found by us", novelty_detail="OEIS local lookup of 2,3,3,5,5,29,29,869,869: no hit (the orbit 2,5,29,869 is A005267-related). Hone 1508.07438 and Hone-Varona 1810.10127 treat continued fractions of related Engel series, not this expansion.",
    status="lemma", drop_reason="telescoping (x_{n+1}+1 = x_n(x_n+1)), short proof", surplus_bits=big(1.59e6, 3), searches=q("engel doubled", "x^2+x-1", "Engel series"), script=PY + "deep.py 1600000 engel_dbl")
ps = census["pierce frac"]
add(kind="structure", statement="For 363 of the 969 non-square numbers d up to 1000, the Pierce expansion of sqrt(d) is sparse (its terms explode doubly exponentially in a regular way); for the rest it looks random. The share of sparse cases falls as d grows.",
    formal="frac(sqrt d): number of Pierce digits certified by a 2500-bit bracket is < 30 (generic: about 59) for 363 values of d <= 1000 (131, 91, 79, 62 in the four quarters); first: 2,3,5,6,7,8,10,11,12,13,15,17,18,20,21,22,24,26,...; first generic: 14,19,23,29,31,34,43,46,47,53.  Same set for 1 - frac(sqrt d).",
    source="areas/constants/census_quad.py after seeing sqrt(2), sqrt(3), sqrt(5), sqrt(7) in the zoo", discovery_range="d <= 300 (151 sparse of 283)",
    truth="Tested to N", truth_detail="N = 1000 (holdout 301..1000: 212 sparse of 686)",
    novelty="Not found by us", novelty_detail="OEIS local lookup of both lists of d: no hits. Individual expansions are known: A006275 (sqrt(2)-1), A006276; Shallit 1984; Paradis-Viader-Bibiloni (Fibonacci Quart. 1998) for families like p - sqrt(p^2-1).",
    status="weak", drop_reason="coincidence set: sparse iff the orbit hits a Shallit-type number (y - sqrt(y^2-4))/2 scaled, in the first steps; no arithmetic characterisation found (not a function of the CF period: d = 26, 50 are Pierce-sparse, 14, 23, 47 are not)",
    surplus_bits=30.0, searches=q("pierce-sparse", "pierce-generic", "pierce expansion of"), script=PY + "census_quad.py 2500 1000")
add(kind="structure", statement="The Engel expansion of the fractional part of sqrt(d) never looks regular (0 cases out of 969 for d up to 1000), but the Engel expansion of the distance from sqrt(d) up to the next integer is sparse and regular in 318 cases.",
    formal="For non-square d <= 1000 and 2500-bit brackets: Engel digits certified for sqrt(d) - floor(sqrt d) always >= 30; for ceil(sqrt d) - sqrt(d) fewer than 30 for 318 values of d (118, 73, 64, 63 per quarter).",
    source="areas/constants/census_quad.py", discovery_range="d <= 300",
    truth="Tested to N", truth_detail="N = 1000",
    novelty="Not found by us", novelty_detail="OEIS has Engel expansions of sqrt(2), sqrt(3), sqrt(5), sqrt(7), sqrt(10) (A028254, A028257, A059176, A161368, A059177), all irregular, consistent with this; local lookup of the list of d: no hit; arXiv 'Engel expansion'+quadratic logged.",
    status="weak", drop_reason="half explained by a one-line argument: the Engel map x -> ax - 1 keeps the sign of the sqrt(d)-coefficient, and the known regular family (c - sqrt(c^2-4))/2 = 1/c + 1/(c(c^2-2)) + ... has a negative coefficient; the rest is the same coincidence mechanism as S7-0016",
    surplus_bits=30.0, searches=q("engel-sparse", "engel-generic", "engel expansion of", "Engel expansion"), script=PY + "census_quad.py 2500 1000")
add(kind="structure", statement="The sum 1/2 + 1/6 + 1/46 + 1/2206 + ... (one less than the Lucas numbers L(2), L(4), L(8), ...) has Engel expansion 2, 3, 8, 16, then pairs (half a term, twice the term): 23, 92, 1103, 4412, ...",
    formal="x_n = L(2^(n+1)) - 1 (n >= 0).  Engel digits of sum_{n>=0} 1/x_n: 2, 3, 8, 16, then x_n/2, 2 x_n for n = 2, 3, ...",
    source="sparse-expansion listing of the zoo (QS+[2,2,-2]); pattern read off by hand", discovery_range="16 digits (2000 bits)",
    truth="Tested to N", truth_detail=f"N = {deep['engel_lucas']['terms']} certified digits (1,600,000-bit bracket)",
    novelty="Not found by us", novelty_detail="OEIS local lookup of 2,3,8,16,23,92,1103,4412: no hit.",
    status="lemma", drop_reason="telescoping class (y -> y^2 - 2); not written out", surplus_bits=big(1.59e6, 4), searches=q("engel L(2^n)-1"),
    script=PY + "deep.py 1600000 engel_lucas", notes="provable in principle by the same telescoping as S7-0015/S7-0019 (Lucas-sequence identities)")
add(kind="equality", statement="The sum of 1/(L-1) over the Lucas numbers L = 3, 7, 47, 2207, ... is three times the sum of 1/(L+1) over the same numbers, minus one half.",
    formal="A = sum_{n>=1} 1/(L(2^n)-1), B = sum_{n>=1} 1/(L(2^n)+1): A = 3B - 1/2.",
    source="tail-class matcher: Engel expansions of QS+[2,2,-2] and QS+[4,-2,0] share a tail", discovery_range="16 Engel digits each",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0019.md; bracket check at 1,600,000 bits",
    novelty="Not found by us", novelty_detail="no targeted search beyond the OEIS lookups of the two digit sequences; elementary (1/(y-1) - 1/(y+1) = 2/(y^2-1))",
    status="lemma", drop_reason="two-line telescoping", surplus_bits=big(3000), searches=q("engel L(2^n)-1"), script=PY + "deep.py 1600000 relations")
add(kind="structure", statement="The product (1/2)(2/3)(4/5)(8/9)(16/17)... has Engel expansion 5, 21, 51, 279, 975, ... given by a closed formula: (2^k -+ 1)(2^(k+2) +- 1).",
    formal="prod_{n>=0} (1 - 1/(2^n+1)) = (1/2) / prod_{n>=1} (1 + 2^-n).  Engel digits: 5, then (2^k - (-1)^k)(2^(k+2) + (-1)^k) for k = 1, 2, ...",
    source="detector cfinite (order 4) on Engel digits of zoo constant P-[2^+1|n]", discovery_range="42 digits (2000 bits)",
    truth="Tested to N", truth_detail=f"N = {deep['engel_q_prod']['terms']} certified digits (30000-bit bracket)",
    novelty="Not found by us", novelty_detail="OEIS local lookup of 5,21,51,279,975,4191: no hit.",
    status="lemma", drop_reason="q-series class: Euler's expansion of 1/(-q;q)_inf at q = 1/2 with consecutive terms paired", surplus_bits=big(170 * 60, 6),
    searches=q("engel P-[2^+1|n]"), script=PY + "deep.py 30000 engel_q", notes="provable in principle by Euler's q-series identities (not written out)")
add(kind="structure", statement="The sum of reciprocals of the Fibonacci numbers F(3), F(9), F(27), ... has Pierce expansion 1, 2, 16, then alternately L-1 and (L+1)^2 for the Lucas numbers L = L(6), L(18), L(54), ...",
    formal="S = sum_{n>=1} 1/F(3^n).  Pierce digits: 1, 2, 16, then y_n - 1, (y_n + 1)^2 for n = 1, 2, ... with y_n = L(2*3^n).  Engel digits: 2, then y_n - 1.",
    source="sparse-expansion listing of the zoo (S+[F|3^n]); pattern read off by hand", discovery_range="11 Pierce digits, 5 Engel digits (2000 bits)",
    truth="Tested to N", truth_detail=f"N = {deep['pierce_f3']['terms']} Pierce digits and {deep['engel_f3']['terms']} Engel digits (1,600,000-bit bracket)",
    novelty="Not found by us", novelty_detail="OEIS local lookup of 1,2,16,17,361,5777,33396841: no hit.",
    status="lemma", drop_reason="Engel part is F(3m) = F(m)(L(2m)-1) for odd m; Pierce part is a telescoping rewrite of it", surplus_bits=big(1.59e6, 4),
    searches=q("sum1/F(3^n) pierce"), script=PY + "deep.py 1600000 pierce_f3", notes="provable in principle by Lucas-sequence identities")
add(kind="structure", statement="The product (1+1/3)(1+1/27)(1+1/243)... has Pierce expansion 2, 4, 8, 10, 26, 28, 80, 82, ...: the neighbours of the powers of 3.",
    formal="prod_{n>=0} (1 + 3^-(2n+1)) - 1 has Pierce digits 2, 4, then 3^k - 1, 3^k + 1 for k = 2, 3, ...",
    source="detector cfinite on Pierce digits of zoo constant P+[3^|2n+1]", discovery_range="67 digits (2000 bits)",
    truth="Tested to N", truth_detail=f"N = {deep['pierce_q_prod3']['terms']} certified digits (30000-bit bracket)",
    novelty="Not found by us", novelty_detail="OEIS local lookup of 2,4,8,10,26,28,80,82,242,244: no hit.",
    status="lemma", drop_reason="q-series class (Euler/Gauss product-to-sum at q = 1/3)", surplus_bits=big(271 * 100, 4), searches=q("pierce P+[3^|2n+1]"),
    script=PY + "deep.py 30000 engel_q", notes="provable in principle by q-series identities (not written out)")
add(kind="equality", statement="The product over n of (1 - 1/(2^(2n+1) - 1)) equals 1/2 + 1/4 + 1/16 + 1/128 + ... with triangular-number exponents.",
    formal="prod_{n>=1} (1 - 1/(2^(2n+1)-1)) = sum_{n>=0} 2^(-1-n(n+1)/2); found as Engel digits 2, 2, 4, 8, 16, ... of the product.",
    source="detector cfinite on Engel digits of zoo constant P-[2^-1|2n+1]; tail matcher links it to S+[2^|T(n)]", discovery_range="61 Engel digits (2000 bits)",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0023.md. Gauss: sum x^(n(n+1)/2) = prod (1-x^(2n))/(1-x^(2n-1)); at x = 1/2 the left product is (1-x) times the right side. Tested to 61 digits.",
    novelty="Known", novelty_detail="Gauss's triangular-number identity (Jacobi triple product), e.g. Hardy & Wright Thm 354.",
    status="known", drop_reason="instance of Gauss's identity", surplus_bits=big(61 * 30, 2), script=PY + "run_zoo.py 2000 /dev/stdout 'P-[2^-1|2n+1]'")
add(kind="equality", statement="Several products of the form prod(1 +- 1/2^n), prod(1 +- 1/3^n) have Engel or Pierce expansions equal to simple exponential sequences such as 2^n - 1, and pairs of such products have continued fractions with the same tail.",
    formal="E.g. prod_{n>=1}(1+2^-n): Engel digits 2^n - 1 after the integer part; = Pierce digits of prod(1-2^-n); CF tails equal for prod_{n>=1}(1+3^-n) and prod_{n>=0}(1+1/(3^(2n+1)-1)) (they are equal numbers), and for prod(1+2^-n) and prod(1-2^-(2n+1)) (reciprocals).",
    source="detectors cfinite/nonlinear on Engel and Pierce digits; match.cluster_equal; tails.py", discovery_range="about 20 zoo constants, 40-60 digits each",
    truth="Tested to N", truth_detail="N = 40-60 digits or 600+ partial quotients per pair at 2000 bits, confirmed at 6000 bits (flags kept)",
    novelty="Known", novelty_detail="Euler's identities prod(1+q^n) = sum q^(n(n+1)/2)/((1-q)...(1-q^n)), prod(1+q^n) = 1/prod(1-q^(2n-1)); classical q-series family.",
    status="known", drop_reason="instances of Euler's q-series identities at q = 1/2, 1/3", surplus_bits=big(2000), script=PY + "tails.py areas/constants/data/zoo_2000.jsonl")
add(kind="equality", statement="The Engel expansion of e^(1/k) and the continued fraction of a ratio of Bessel functions are the same list of numbers: k, 2k, 3k, 4k, ...",
    formal="For k = 1..5: Engel digits of e^(1/k) - 1 are k, 2k, 3k, ...; partial quotients of I_1(2/k)/I_0(2/k) are [0; k, 2k, 3k, ...] (k=1: of I_2(2)/I_1(2) shifted).",
    source="match.cluster_equal across expansion kinds (prong 3)", discovery_range="2000-bit brackets: 150+ common terms",
    truth="Tested to N", truth_detail="N >= 200 common terms for each k = 1..5 (6000-bit brackets)",
    novelty="Known", novelty_detail="Both sides classical: e^(1/k) = sum 1/(k^n n!) is already an Engel series; I_1(2/k)/I_0(2/k) = [0; k, 2k, ...] (Lambert/Euler; Lehmer 1973, 'Continued fractions containing arithmetic progressions').",
    status="lemma", drop_reason="two classical facts that happen to produce the same arithmetic progression", surplus_bits=big(200 * 8, 2, 8581 ** 2), hypotheses_tried=8581 ** 2,
    script=PY + "cross.py areas/constants/data/zoo_2000.jsonl")
add(kind="equality", statement="The continued fraction of tanh(1/2) and the Engel expansion of a confluent hypergeometric value are the same list: 2, 6, 10, 14, ...",
    formal="tanh(1/2) = [0; 2, 6, 10, ...]; Engel digits of 1F1(1; 1/2; 1/4) - 1 are 2, 6, 10, ... (1F1(1;1/2;x) = sum (2x)^n/(2n-1)!!).  Similarly tanh(1/3) and 1F1(1;1/2;1/6): 3, 9, 15, ...",
    source="match.cluster_equal across expansion kinds (prong 3)", discovery_range="2000-bit brackets",
    truth="Tested to N", truth_detail="N >= 150 common terms (2000-bit brackets), flags kept at 6000 bits",
    novelty="Known", novelty_detail="Lambert's continued fraction for tanh; termwise Engel form of the 1F1 series.",
    status="lemma", drop_reason="two classical facts giving the same arithmetic progression", surplus_bits=big(150 * 8, 2, 8581 ** 2), hypotheses_tried=8581 ** 2,
    script=PY + "cross.py areas/constants/data/zoo_2000.jsonl")
qp = quad
add(kind="closed_form", statement="Several infinite products over Fibonacci-type numbers are quadratic irrationals, e.g. (1+1/3)(1+1/8)(1+1/21)... = golden ratio, and the same value comes out when only the Fibonacci numbers F(3), F(7), F(15), F(31), ... are used.",
    formal="prod_{n>=2}(1+1/F(2n)) = prod_{n>=2}(1+1/F(2^n-1)) = (1+sqrt5)/2; prod_{n>=2}(1-1/F(2n)) = (1+sqrt5)/6; prod_{n>=1}(1-1/L(2^n)) = sqrt5/4; prod_{n>=2}(1+1/F(2^n+1)): x^2+3x-9=0; with U = (0,1,4,15,...): prod_{n>=2}(1+1/U(n)) = (1+sqrt3)/2; and 10 more listed in data/quadratic_products.json.",
    source="quasi-polynomial (periodic) detector on CFs; equal Cantor/Lueroth expansions (cluster_equal); PSLQ for the quadratic, then exact check", discovery_range="2000-bit brackets (600-2000 periodic partial quotients)",
    truth="Tested to N", truth_detail="N = 6000 bits: for each of 15 products the quadratic polynomial changes sign across the exact rational bracket of width < 2^-6000",
    novelty="Known", novelty_detail="Telescoping products of Lucas sequences (U_{n+1}U_{n-1} - U_n^2 = -Q^(n-1)); e.g. Melham & Shannon 1995, Kurosawa-Tachiya-Tanaka 2010 list such products; classical parametric family.",
    status="known", drop_reason="classical telescoping family", surplus_bits=big(6000, 3), script=PY + "run_zoo.py 6000 /dev/stdout 'P+[F|2n]'",
    notes="provable in principle: finite identities between Lucas sequences (C-finite), decidable")
add(kind="closed_form", statement="1/F(3) + 1/F(6) + 1/F(12) + 1/F(24) + ... is a quadratic irrational (its continued fraction is periodic).",
    formal="sum_{n>=0} 1/F(3*2^n) is the root near 0.632 of 16x^2 - 56x + 29 = 0; CF = [0; 1, 1, 1, 2, 1, 1, 6, 1, 1, 2, 1, 2, ...] periodic.",
    source="palindrome/periodicity detector on zoo constant S+[F|3*2^n]", discovery_range="990 partial quotients (2000 bits)",
    truth="Tested to N", truth_detail="N = 6000 bits: sign change of the quadratic across the bracket; CF periodic on all certified partial quotients",
    novelty="Known", novelty_detail="Lucas 1878; Hoggatt & Bicknell, 'A reciprocal series of Fibonacci numbers with subscripts 2^n k', Fibonacci Quart. 14 (1976).",
    status="known", drop_reason="classical", surplus_bits=big(6000, 3), script=PY + "run_zoo.py 6000 /dev/stdout 'S+[F|3*2^n]'")
add(kind="structure", statement="The continued fraction of 1/F(3) + 1/F(9) + 1/F(27) + ... contains long mirror-image stretches around a few gigantic terms, and each gigantic term is close to a simple fraction (1, 4, 1/2, 2, 2/7) times F(3^(n+1))/F(3^n)^2.",
    formal="x = sum_{n>=1} 1/F(3^n) = [0;1,1,7,1,678,1,3,4,982089,1,3,4,339,1,1,2,2,1,757785..,...].  Partial quotients > 10^4 at indices 9, 19, 27, 37, 46, 55, 63, 75, ...; a_i F(3^n)^2/F(3^(n+1)) = 0.999999, 4.0, 0.499999, 1.0, 0.499999, 2.0, 0.285713, 4.0 (to 6 digits) for the matching n.",
    source="palindrome detector on zoo constants S+-[u|3^n]; areas/constants/probe_d.py", discovery_range="83 partial quotients (2000 bits)",
    truth="Tested to N", truth_detail="N = 342 certified partial quotients (12000-bit bracket)",
    novelty="Not found by us", novelty_detail="OEIS local lookup of the CF: no hit. Related theory: Shallit, van der Poorten ('Folded continued fractions'), Cohn 1996 ('Symmetry and specializability...'), Hone 1508.07438 (needs x_n^2 | x_{n+1}, which fails here).",
    status="weak", drop_reason="no exact rule extracted; qualitatively the folding lemma with rational fold t = F(3^(n+1))/F(3^n)^2", surplus_bits=20.0, searches=q("sum1/F(3^n) cf", "folding lemma"),
    script=PY + "probe_d.py 12000 'S+[F|3^n]'")

# ------------------------------------------------------------------ PCF
def pc(consts):
    return [h for h in pcf if h["const"] in consts]
mind = min(h["digits"] for h in pcf)
add(kind="constant", statement="Continued fractions whose numerators and denominators are both simple arithmetic progressions give e, e^2 or e^3 in disguise: for example 1 + 1/(2 + 2/(3 + 3/(4 + ...))) = 1/(e-2).",
    formal="x = a(0) + b(1)/(a(1) + b(2)/(a(2)+...)), a(n) = n + a0 (a0 = 1..4), b(n) = c n + b0 (c = 1, 2, 3; 0 <= b0 <= 3): 13 instances are Moebius transforms of e (c = 1), 8 of e^2 (c = 2, b0 even), 4 of e^3 (c = 3, b0 in {0,3}), and a = 2n+1 or 2n+3 with b = 2n(+2): sqrt(e); integer relations in data/pcf_verified.json, e.g. (a,b) = (n+1, n): x(e-2) = 1... [-1 - 2x + xe = 0].",
    source="pcf.py explore: grid of 1008 positive polynomial continued fractions, mpmath PSLQ against 37 constants", discovery_range="70 decimal digits",
    truth="Numerical", truth_detail=f"{mind} digits: exact rational bracket from two consecutive convergents (all elements positive) against a 1200-bit arb ball of the closed form, for each of the 28 instances",
    novelty="Known", novelty_detail="Euler's continued fractions for e; confluent hypergeometric (Kummer 1F1) family, see Perron vol. 2, Jones & Thron; Ramanujan Machine (Raayoni et al. 2021) lists such identities and they were recognised as classical.",
    status="known", drop_reason="instances of Euler/Kummer continued fractions", surplus_bits=round(205 * 3.32 - 4 * 9 - math.log2(1008 * 37), 1), hypotheses_tried=1008 * 37,
    searches=q("polynomial continued fractions"), script=PY + "pcf.py verify", notes="provable in principle: the three-term recurrence has hypergeometric-type solutions (Petkovsek/Zeilberger class)")
add(kind="closed_form", statement="If each numerator of a continued fraction is a fixed multiple of the product of the two neighbouring denominators, the value is a quadratic irrational; e.g. 1 + 2/(2 + 6/(3 + 12/(4 + ...))) is the golden ratio.",
    formal="b(n) = k a(n-1) a(n) for n >= 1 implies x = a(0)(1 + sqrt(1+4k))/2.  Found: a = n+1, b = n^2+n -> (1+sqrt5)/2; b = 2n^2+2n -> 2; b = 3n^2+3n -> (1+sqrt13)/2; a = 2n+2, b = n^2+n -> 1+sqrt2; a = 3n+3, b = n^2+n -> (3+sqrt13)/2; ...",
    source="pcf.py explore (PSLQ on 1, x, x^2)", discovery_range="70 digits",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0031.md (equivalence transformation); also 205 digits numerically",
    novelty="Known", novelty_detail="Equivalence transformations of continued fractions (Perron; Jones & Thron ch. 2).",
    status="lemma", drop_reason="equivalence transformation of a periodic continued fraction", surplus_bits=round(205 * 3.32 - 27 - 15, 1), hypotheses_tried=1008 * 37, script=PY + "pcf.py verify")
add(kind="constant", statement="Continued fractions with denominators n + const (or 2n + const) and a constant numerator give ratios of Bessel functions or tanh values.",
    formal="a = n + a0, b = c (c = 1, 2, 3): Moebius transforms of sqrt(c) I_1(2 sqrt c)/I_0(2 sqrt c); a = 2n+1 or 2n+3, b = c: sqrt(c) tanh(sqrt c) (c = 1: (e^2+1)/(e^2-1)); a = 2n+2, 2n+4, b = 1: I_1(1)/I_0(1); a = n + a0, b = 2n + odd: also Moebius transforms of I_1(1)/I_0(1). 27 instances in data/pcf_verified.json.",
    source="pcf.py explore", discovery_range="70 digits",
    truth="Numerical", truth_detail=f"{mind} digits (exact convergent brackets vs arb balls) for each instance",
    novelty="Known", novelty_detail="Lambert 1761 (tanh), Euler; Bessel-ratio continued fraction I_{v+1}(z)/I_v(z) (Perron; Gauss's 0F1 fraction); Kummer relations 1F1(a;2a;z) for the b = 2n+odd cases.",
    status="known", drop_reason="instances of Gauss's 0F1 / Kummer 1F1 continued fractions", surplus_bits=round(205 * 3.32 - 36 - 15.2, 1), hypotheses_tried=1008 * 37, script=PY + "pcf.py verify",
    notes="provable in principle by Gauss's contiguous relations")
add(kind="constant", statement="Continued fractions with odd-number denominators and quadratic numerators give pi and logarithms, e.g. 1 + 1/(3 + 4/(5 + 9/(7 + ...))) = 4/pi.",
    formal="(a,b) = (2n+1, n^2): 4/pi; (2n+3, n^2+2n), (2n+3, (n+1)^2): Moebius of pi; (2n+1, 3n^2), (2n+4, 3n^2+3n): pi sqrt3; (2n+1, 2n^2): sqrt2 atan(sqrt2); (n+2, 2n^2), (n+4, 2n^2+2n): log(3/2); (n+2, 2n^2+3n+1), (n+3, 2n^2+n): sqrt3 log(2+sqrt3).",
    source="pcf.py explore", discovery_range="70 digits",
    truth="Numerical", truth_detail=f"{mind} digits (exact convergent brackets vs arb balls) for each of the 10 instances",
    novelty="Known", novelty_detail="Brouncker/Euler for 4/pi; Gauss's continued fraction for 2F1 ratios (arctan, log); these shapes are in the Ramanujan Machine tables and were identified as classical.",
    status="known", drop_reason="instances of Gauss's continued fraction", surplus_bits=round(205 * 3.32 - 36 - 15.2, 1), hypotheses_tried=1008 * 37, searches=q("polynomial continued fractions"), script=PY + "pcf.py verify",
    notes="provable in principle by Gauss's contiguous relations / Euler's series-to-fraction correspondence")
add(kind="constant", statement="Continued fractions with constant denominator 2 and numerators n + const give the tail of the bell curve (complementary error function) in disguise.",
    formal="(a,b) = (2, n): x = 2/(sqrt(2 pi) e^2 erfc(sqrt2)); (2, n+1), (2, n+2), (2, n+3): Moebius transforms of the same constant; (2, 2n), (2, 2n+2): of sqrt(pi) e erfc(1).",
    source="pcf.py explore", discovery_range="70 digits",
    truth="Numerical", truth_detail=f"{mind} digits (exact convergent brackets vs arb balls); convergence is slow, up to 40000 steps were allowed",
    novelty="Known", novelty_detail="Laplace's continued fraction for the Mills ratio sqrt(pi/2) e^(x^2/2) erfc(x/sqrt2) = 1/(x + 1/(x + 2/(x + 3/...))).",
    status="known", drop_reason="Laplace continued fraction at x = 2 and x = sqrt2", surplus_bits=round(205 * 3.32 - 36 - 15.2, 1), hypotheses_tried=1008 * 37, script=PY + "pcf.py verify")
add(kind="closed_form", statement="If the numerators of a continued fraction are always one more than the denominators at the same position, the value is a whole number: 1 + 3/(2 + 4/(3 + 5/(4 + ...))) = 2.",
    formal="a(n) = kn + m, b(n) = kn + m + 1 (k >= 0, m >= 1): x = m + 1.  Found for (k,m) = (1,1), (1,2), (2,1), (2,2), (3,1), (3,2).",
    source="pcf.py explore (PSLQ on 1, x, x^2 returned a rational)", discovery_range="70 digits",
    truth="Proven", truth_detail="areas/constants/proofs/S7-0035.md (tail sequence t_n = a(n)+1, monotonicity, Seidel-Stern); also 205 digits numerically",
    novelty="Known", novelty_detail="Classical 'tail sequence' argument (Perron; Lorentzen & Waadeland, tail sequences); e.g. Ramanujan-type fractions 1 + 3/(2 + 4/(3 + ...)).",
    status="lemma", drop_reason="tail-sequence argument, short proof", surplus_bits=round(205 * 3.32 - 18 - 15.2, 1), hypotheses_tried=1008 * 37, script=PY + "pcf.py verify")
add(kind="closed_form", statement="Two continued fractions with quadratic numerators n(n+3) turn out to be quadratic irrationals: (21 + 15 sqrt 5)/19 and (15 + 12 sqrt 2)/7.",
    formal="(a,b) = (n+2, n^2+3n): 19x^2 - 42x - 36 = 0, x = (21+15 sqrt5)/19; (2n+4, n^2+3n): 7x^2 - 30x - 9 = 0, x = (15+12 sqrt2)/7.  Also (n+2, n^2+3n+2) -> 1+sqrt5, (2n+4, n^2+3n+2) -> 2+2 sqrt2 (these two are S7-0031 instances), (n+1, n+3) -> 9/4.",
    source="pcf.py explore (PSLQ on 1, x, x^2)", discovery_range="70 digits",
    truth="Numerical", truth_detail=f"{mind} digits (exact convergent bracket vs arb ball of the algebraic number)",
    novelty="Known", novelty_detail="Gauss continued fraction for 2F1 ratios with algebraic value (binomial-type 2F1); classical parametric family, exact instances not located in print.",
    status="lemma", drop_reason="inside Gauss's family; algebraic 2F1 values", surplus_bits=round(205 * 3.32 - 27 - 15.2, 1), hypotheses_tried=1008 * 37, script=PY + "pcf.py verify",
    notes="provable in principle by solving the second-order recurrence in closed form (Petkovsek's algorithm Hyper) or Bauer-Muir transformation")

# ------------------------------------------------------------------ kills
add(kind="structure", statement="Guess: the continued fraction of 1/U(2!) + 1/U(3!) + 1/U(4!) + ... (U = 0, 1, 3, 10, 33, ...) is a folded one, with a mirror-image block covering at least 40% of what has been computed (as for Shallit's number).",
    formal="x = sum_{n>=2} 1/U(n!), U(k+1) = 3U(k) + U(k-1).  Hypothesis: for every certified prefix (length <= 600) the longest block symmetric about a core of <= 5 terms has length >= 0.4 x prefix length.  Same hypothesis for prod(1-1/V(n!)) (x^2-4x+1), sum 1/x_n with x -> x^2+x from 3, and two more.",
    source="palindrome detector flags at 2000 bits", discovery_range="26 partial quotients (block of 14)",
    truth="Refuted", truth_detail="at 6000 bits there are 136 certified partial quotients and the longest mirror block is still the same 14 terms (10%); likewise 46 of 275, and 238 of 600 for the others",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="fold does not persist: counterexample at 136 partial quotients",
    surplus_bits=0.0, script=PY + "run_zoo.py 6000 /dev/stdout 'S+[U3m1|n!]'")
add(kind="recurrence", statement="Guess: in the continued fraction of 2e/3 the large terms (above 50) satisfy 'each one is 18 more than the one two places before'.",
    formal="CF of 2e/3; subsequence of partial quotients > 50: a(n+1) = a(n-1) + 18.",
    source="detector big_terms_nonlinear on zoo constant mob_e(2,0,0,3)", discovery_range="441 partial quotients (33 check equations)",
    truth="Refuted", truth_detail="counterexample at partial quotient index 510 (0-based): value 51, while the large term two places before is 454; 182 failures among the 228 terms > 50 of the first 1118 partial quotients (6000-bit bracket). 2e/3 has slower Hurwitz progressions (3, 5, 7, ... and 2, 4, 6, ...) that cross the threshold 50 later",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="threshold artefact of the detector; the true structure is Hurwitz's theorem (S7-0040)",
    surplus_bits=0.0, script=PY + "kill_check.py")
add(kind="structure", statement="Guess: for the sequence 'square plus itself minus one' started at any c, the Pierce expansion of the sum of reciprocals is 1, c+1, c+2, then pairs (x, x+2).",
    formal="x_0 = c, x_{n+1} = x_n^2 + x_n - 1; Pierce digits of sum 1/x_n: 1, c+1, c+2, x_1, x_1+2, x_2, x_2+2, ... (true for c = 2: 1, 3, 4, 5, 7, 29, 31, 869, 871, ...).",
    source="sparse-expansion listing, zoo constant QS+[2,1,-1]", discovery_range="c = 2, 18 digits",
    truth="Refuted", truth_detail="c = 3: Pierce digits are 2, 7, 21, 87, 250, 330, ... (52 generic digits); c = 4: 3, 11, 13, 27, 41, ...  The c = 2 pattern is a coincidence of small digits (the Engel statement S7-0015 is the one that holds for all c).",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="counterexample c = 3, first digit", surplus_bits=0.0,
    script=PY + "show.py areas/constants/data/zoo_2000.jsonl pierce 'QS+[3,1,-1]'")

# ------------------------------------------------------------------ classical families rediscovered
add(kind="structure", statement="Hurwitz-type continued fractions: for e^(1/k), e^(2/k), tan(1/k), tanh(1/k) and ratios of Bessel functions the partial quotients run through arithmetic progressions.",
    formal="CF partial quotients are polynomials of degree <= 1 on residue classes mod m <= 6 for: exp(1/k) k=1..5, exp(2), exp(2/3), exp(2/5), exp(2/7), tanh(1/k), tan(1/k), I_1/I_0(2/k), I_2/I_1(2/k), J_1/J_0(2/k), I_1/I_0(1/k) (k = 1..7), (e+1)/(e-1), e/2, (e-1)/(e+1), e^2.",
    source="detector progression_fits on CFs of the 300 arb-ball constants", discovery_range="first 150 partial quotients",
    truth="Tested to N", truth_detail="N = 200-1100 certified partial quotients per constant (6000-bit brackets); all 59 flags kept from 2000 to 6000 bits",
    novelty="Known", novelty_detail="Euler, Lambert, Hurwitz 1896, Lehmer 1973; Komatsu's Hurwitz/Tasoev papers; OEIS A003417 etc.",
    status="known", drop_reason="classical Hurwitz continued fractions", surplus_bits=big(200 * 3, 6), script=PY + "run_zoo.py 6000 /dev/stdout 'tan(1/'")
add(kind="structure", statement="For sinh, cosh, sin, cos and Bessel functions at 1/k the Engel (or Pierce) expansion is a polynomial sequence, e.g. Engel of I_0(2) - 2 is 4, 9, 16, 25, ... and Pierce of sin(1) is 1, 6, 20, 42, ...",
    formal="Engel digits polynomial in n for sinh(1/k), cosh(1/k), I_0(2/k), I_1(2/k), I_0(1/k), sum 1/n!^j (j=2..7: n^j), several 0F1/1F1 values; Pierce digits polynomial for sin(1/k), cos(1/k), J_0(2/k), J_1(2/k), k = 1..7; and Engel(I_0(2)) = Pierce(J_0(2)) digit for digit.",
    source="detector progression_fits on Engel/Pierce digits; match.cluster_equal", discovery_range="first 150 digits",
    truth="Tested to N", truth_detail="N = 100-400 certified digits per constant; flags kept at 6000 bits",
    novelty="Known", novelty_detail="Termwise from the Taylor series (consecutive term ratios are integers); OEIS has e.g. Engel expansions of sinh(1), cosh(1), I_0(2).",
    status="known", drop_reason="restates the Taylor series", surplus_bits=big(100 * 10, 3), script=PY + "run_zoo.py 2000 /dev/stdout 'sinh(1/'")
add(kind="equality", statement="Sylvester or Engel digits of some Fibonacci-type sums reappear among the convergent denominators of other Fibonacci-type products (e.g. 3, 7, 47, 2207, ... inside the convergents of a product over F(2^n - 1) of x^2-3x+1 type).",
    formal="E.g. Engel digits of sum 1/F(2^n) (= L(2^n)) occur among the CF convergent denominators q_j of prod_{n>=2}(1 - 1/F(2(2^n-1))); Cantor digits of sqrt(3) (7, 97, 18817, ...) among numerators of convergents of sqrt(3) and of prod(1-1/V(2^n)); 23 such groups in the zoo.",
    source="cross2.py: digits > 1000 of every Engel/Pierce/Sylvester/Cantor/Lueroth expansion looked up among 600 convergents of every CF", discovery_range="first 5 large digits",
    truth="Tested to N", truth_detail="N = 5 consecutive large digits (up to 10^40) found among the first 600 convergents, 2000-bit brackets; no holdout run",
    novelty="Known", novelty_detail="All pairs live in one real quadratic field; convergents of quadratic irrationals are Lucas sequences (Pell equation), classical.",
    status="lemma", drop_reason="both sides are Lucas sequences of the same quadratic field", surplus_bits=big(300, 0, 2780 * 9949), hypotheses_tried=2780 * 9949, script=PY + "cross2.py areas/constants/data/zoo_2000.jsonl",
    notes="provable in principle: identities between C-finite sequences (decidable)")
add(kind="equality", statement="Many pairs of the products in the zoo have continued fractions with identical tails; every pair examined is a reciprocal pair such as prod(1+1/2^k) and prod(1-1/(2^k+1)).",
    formal="57 classes of zoo constants with distinct fractional parts share a 14-term CF window (hence are GL2(Z)-equivalent): P+[b^|f] with P-[b^+1|f], P+[b^-1|f] with P-[b^|f], QP+[x0,a,b] with QP-[x0+1,a-2,b-a+1] (1 - 1/(u+1) = 1/(1+1/u)); 28 Engel-tail and 35 Pierce-tail classes are scalings by small rationals or the telescoping relations S7-0010, S7-0019.",
    source="tails.py (window hashing of CF/Engel/Pierce tails over 1437 constants)", discovery_range="2000-bit brackets",
    truth="Tested to N", truth_detail="N = 600 partial quotients or 40 digits per class at 2000 bits; classes examined by hand, none left unexplained",
    novelty="Known", novelty_detail="definition restated (reciprocals) or Euler/Gauss q-series identities (S7-0023, S7-0024).",
    status="duplicate", drop_reason="same objects written twice (reciprocal products, shifted orbits); the non-trivial classes are recorded as S7-0010, S7-0019, S7-0023, S7-0024", surplus_bits=big(600), hypotheses_tried=1437 ** 2,
    script=PY + "tails.py areas/constants/data/zoo_2000.jsonl")

if __name__ == "__main__":
    for i, f in enumerate(E, 1):
        print(f"S7-{i:04d}", f["status"], "|", f["truth"], "|", f["novelty"], "|", f["statement"][:90])
    print(len(E))
    if "--write" in sys.argv:
        led = Ledger("S7-constants")
        with budget("S7-constants", "ledger entries + re-run of calibration and 3000-bit kill checks (zoo, PCF, holdout runs were timed in their own logs, see REPORT.md)") as b:
            b["raw_hypotheses"] = RAW
            import subprocess
            subprocess.run([sys.executable, str(HERE / "calibrate.py")], check=True, capture_output=True)
            subprocess.run([sys.executable, str(HERE / "deep.py"), "3000"], check=True, capture_output=True)
            for f in E:
                c = led.add(**f)
        print("written", len(led.all()))
