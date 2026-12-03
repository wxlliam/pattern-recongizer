"""Write the S6-automata ledger shard.  Run once from the repo root:  .venv/bin/python areas/automata/record.py"""
import sys, json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "areas/automata"))
from hunter import Ledger, budget
from hunter.detect import match
from hunter.prior_art import oeis
from scan_ring import load

D = ROOT / "areas/automata/data"
S1 = json.load(open(D / "seq1d_400.json")); S2 = json.load(open(D / "seq2d_130.json")); SP = json.load(open(D / "seqpile.json"))
R = load()
P1 = json.load(open(D / "prior1.json")); P2 = json.load(open(D / "prior2.json"))
def q1(key): return P1[key][0]
def lk(terms, cid, note=""):
    return oeis.lookup_local(terms, candidate=cid, note=note)
PY = ".venv/bin/python areas/automata/"
AREA = "cellular automata and sandpiles"
E = []
def add(**f):
    f.setdefault("area", AREA); f.setdefault("searches", []); f.setdefault("notes", ""); f.setdefault("drop_reason", "")
    E.append(f)

N_ECA = 80 * 5; N_SEQ = 2613 + 1689 + 54 + 792 + 2187 * 7 + 254 * 7
HYP = N_SEQ * 8          # sequences x detector types
wt = lambda n: bin(n).count("1")

# 1
l = lk(S1["eca90.pop"][:30], "S6-0001")
add(kind="closed_form", statement="Rule 90 started from one black cell has 2^(number of 1s in the binary form of n) black cells at step n.",
    formal="a(n) = number of live cells at step n of elementary CA rule 90 (new = left XOR right) from a single live cell; a(n) = 2^popcount(n), n >= 0.",
    source="calibration of gen1d.eca (bit-parallel) ; oeis.lookup_local", discovery_range="n = 0..400",
    truth="Proven", truth_detail="Lucas' theorem / Martin-Odlyzko-Wolfram 1984; generator agrees with A001316 on n = 0..400",
    novelty="Known", novelty_detail="OEIS A001316 (Gould's sequence)", status="known", drop_reason="calibration: textbook additive rule",
    surplus_bits=round(match.surplus_bits(S1["eca90.pop"][:60]), 1), hypotheses_tried=1, searches=[l["qid"]], script=PY + "gen1d.py 400")
# 2
l = lk(S1["eca30.pop"][:30], "S6-0002")
add(kind="structure", statement="Every population, running-total, centre-column and width sequence produced by the 80 elementary rules with a blank background, started from one cell, is already an OEIS entry.",
    formal="For the 80 elementary rules with rule(000)=0, up to reflection, from a single live cell: the 5 statistics pop, cumulative pop, cells ever live, centre-column count, width for n = 0..400 give 40 distinct non-boring sequences; each matches an OEIS entry on its first 30 terms (rule 30 pop = A070952, rule 110 = A071049, rule 22 = A071044, rule 150 = A071053, ...).",
    source="gen1d.eca for 80 rules x 5 statistics; scan1d.py (oeis.lookup_local on each distinct sequence)", discovery_range="n = 0..400, 400 sequences",
    truth="Tested to N", truth_detail="40 of 40 distinct sequences matched an OEIS entry on 30 terms (N = 30 terms each); see data/scan_eca.txt",
    novelty="Known", novelty_detail="OEIS A070952, A071049, A071044, A071053, A071051, A110267, A265704, A327982 and others listed in data/scan_eca.txt",
    status="known", drop_reason="exhausted by OEIS; also calibrates the generator (rule 30 = A070952 on 400 terms)",
    surplus_bits=round(match.surplus_bits(S1["eca30.pop"][:60]), 1), hypotheses_tried=400, searches=[l["qid"]], script=PY + "scan1d.py eca")
# 3
add(kind="closed_form", statement="Rule 154 is not additive, yet running it 2^k steps has a one-line description: every cell copies the cell 2^k places to its right, flipped only when the cell 2^k places to its left is on and every second cell in between is off.",
    formal="Rule 154: F(x)_i = x_{i+1} XOR (x_{i-1} AND NOT x_i) on Z. For all k >= 0, T = 2^k: F^T(x)_i = x_{i+T} XOR ( x_{i-T} AND prod_{j odd, 0<j<2T} NOT x_{i-T+j} ). Corollary: on a ring of odd width n < 2^(k+1), F^(2^k) is the shift by 2^k, so F is a bijection and every cycle length divides n*2^floor(log2 n).",
    source="ring census (ring.c): rule 154 had tiny longest cycles; cycle histograms; boolean form of F^(2^k) computed for k <= 3 then proved", discovery_range="k = 0..3 (exhaustive truth tables); rings n = 3..22",
    truth="Proven", truth_detail="induction on k, areas/automata/proofs/S6-0003.md; machine check k <= 4 and rings n <= 33 (checks_154.py)",
    novelty="Known", novelty_detail="instance of a classical family: rule 154 is the shift composed with Coven's aperiodic block map for the word 10 (Coven, Topological entropy of block maps, Proc. AMS 78 (1980) 590-594; Blanchard and Maass, Dynamical behaviour of Coven's aperiodic cellular automata, TCS 163 (1996) 291-302). The exact identity was not located in a source (web search logged, OEIS and arXiv searches empty).",
    status="lemma", drop_reason="short induction proof; member of Coven's family of block maps",
    surplus_bits=200.0, hypotheses_tried=88 * 9, searches=[q1('"rule 154" cellular automaton'), "347aec478bb4", P2["elementary cellular automaton rule 154 cycle lengths periodic boundary"]],
    script=PY + "checks_154.py", notes="provable in principle by induction (done). Explains the Sierpinski pattern of rule 154 from one cell.")
# 4
c154 = R["ring154.cyc"]
l = lk(c154[:20], "S6-0004")
add(kind="closed_form", statement="On a ring of odd width every state of rule 154 recurs; on a ring of width 2m exactly 4^m - 2^(m+1) + 2^(m+1-q) states recur, where q is the largest power of 2 dividing m.",
    formal="c(n) = number of states of {0,1}^n lying on a cycle of rule 154 on the ring Z_n. c(n) = 2^n for n odd; c(2m) = 4^m - 2^(m+1) + 2^(m+1-q), q = 2^(v_2(m)). Terms n = 3..: 8,10,32,56,128,226,512,992,2048,4000,8192,16256,...",
    source="ring.c census of the 88 inequivalent elementary rules, n = 3..22; formula guessed from 2^n - c(n)", discovery_range="n = 3..22",
    truth="Proven", truth_detail="areas/automata/proofs/S6-0004.md (collisions only between sparse states; sparse states carry the additive rule 1+X); machine check n = 3..26 full graph, n <= 33 non-sparse part",
    novelty="Not found by us", novelty_detail="OEIS term search empty (" + q1("8,10,32,56,128,226,512,992,2048,4000,8192,16256") + "), local snapshot empty (" + l["qid"] + "); arXiv search empty",
    status="lemma", drop_reason="proved in 20 lines once the sparse states are identified; additive part is Martin-Odlyzko-Wolfram",
    surplus_bits=round(match.surplus_bits(c154, fitted_params=2, hypotheses_tried=HYP), 1), hypotheses_tried=HYP,
    searches=[q1("8,10,32,56,128,226,512,992,2048,4000,8192,16256"), l["qid"], P2["elementary cellular automaton rule 154 cycle lengths periodic boundary"]], script=PY + "checks_154.py")
# 5
add(kind="closed_form", statement="The longest cycle of rule 154 on a ring of width n looked like n times a power of two for every width up to 37, and then is not.",
    formal="L(n) = longest cycle of rule 154 on Z_n. Hypothesis: L(n) = n * 2^floor(log2 u), u = odd part of n. Holds for n = 3..33 by enumeration (n = 34..37 by the proved bound and the sparse-state periods).",
    source="ring.c census, statistic 'longest cycle', rule 154", discovery_range="n = 3..22",
    truth="Refuted", truth_detail="fails at n = 38: the sparse state with live cells {1,5} lies on a cycle of length 1022 = 2*(2^9-1) > 38*16 = 608 (sparse states follow rule 90 on 19 cells). Found by theory, confirmed by direct iteration (checks_154.py).",
    novelty="Not found by us", novelty_detail="OEIS term search empty (" + q1("6,4,20,12,28,8,72,40,88,24,104,56,120,16,272") + ")",
    status="killed", drop_reason="counterexample at n = 38, beyond the 2^n enumeration frontier (n = 33): 35 consecutive confirmations, then false",
    surplus_bits=0.0, hypotheses_tried=HYP, searches=[q1("6,4,20,12,28,8,72,40,88,24,104,56,120,16,272")], script=PY + "checks_154.py")
# 6
add(kind="closed_form", statement="On a ring of odd width n, rule 154 shuffles all 2^n states in cycles whose lengths all divide n times the largest power of two below n, and a cycle of exactly that length always seems to exist.",
    formal="n odd, F = rule 154 on Z_n. Proved: every cycle length divides n*2^floor(log2 n). Claim tested: some cycle has length exactly n*2^floor(log2 n) (n >= 3). For even n the corrected statement is L(n) = max(n*2^floor(log2 u), 2*P90(n/2)), P90 = longest cycle of rule 90.",
    source="ring.c and r154.c (bitset cycle enumeration)", discovery_range="odd n = 3..21",
    truth="Tested to N", truth_detail="attainment holds for every n from 3 to N = 33 (odd and even non-sparse part); divisibility is proved (S6-0003)",
    novelty="Not found by us", novelty_detail="OEIS term search empty (" + q1("6,4,20,12,28,8,72,40,88,24,104,56,120,16,272") + "); the odd-n values n*2^floor(log2 n) equal the rule 26 seed periods in A334504",
    status="weak", drop_reason="upper bound is a lemma (S6-0003); only attainment is open and the rule 26 single-cell orbit (A334504, proved there) very likely supplies it",
    surplus_bits=round(match.surplus_bits([n * 2 ** (n.bit_length() - 1) for n in range(23, 34, 2)], hypotheses_tried=HYP), 1), hypotheses_tried=HYP,
    searches=[q1("6,4,20,12,28,8,72,40,88,24,104,56,120,16,272")], script="areas/automata/r154 3 33   (C; source r154.c)")
# 7
sp = R["ring26.seedperiod"]
add(kind="closed_form", statement="Start rule 26 from one cell on a ring of odd width n: it returns after exactly n times the largest power of two not exceeding n steps.",
    formal="p(n) = eventual period of the single-cell orbit of rule 26 on Z_n; p(n) = n*2^floor(log2 n) for odd n >= 3; p(2m) = period of rule 90 quantities (A268754).",
    source="ring.c census, statistic 'period of the single-cell orbit'", discovery_range="n = 3..26",
    truth="Proven", truth_detail="proved in the link of OEIS A334504 (Chi Hsia 2026, machine-checked); our data agree for n = 3..26",
    novelty="Known", novelty_detail="OEIS A334504 (comment by A. Zabolotskii 2024, proof 2026)", status="known", drop_reason="in the OEIS with formula and proof",
    surplus_bits=round(match.surplus_bits(sp), 1), hypotheses_tried=HYP, searches=[q1("6,1,20,2,28,1,72,6,88,4,104,14,120")], script="areas/automata/ring 26 3 26")
# 8
c18 = R["ring18.cyc"]
l = lk(c18[:20], "S6-0008")
add(kind="equality", statement="Rules 18 and 126 are different rules, not mirror images or negatives of each other, but on every ring they have the same number of recurring states, the same number of cycles and the same cycle lengths.",
    formal="For every n >= 3 the multiset of cycle lengths of rule 18 on Z_n equals that of rule 126 on Z_n. Common count of states on cycles, n = 3..: 1,5,11,7,1,29,73,81,89,191,287,197,101,557,1123,...",
    source="match.cluster_equal on ring statistics of the 88 inequivalent rules (ring.c)", discovery_range="n = 3..22",
    truth="Proven", truth_detail="areas/automata/proofs/S6-0008.md: rule 126 = E o D and rule 18 = D o E with D the difference map; machine check n = 3..26",
    novelty="Not found by us", novelty_detail="OEIS term search for the common count empty (" + q1("1,5,11,7,1,29,73,81,89,191,287,197,101,557") + "), local snapshot empty (" + l["qid"] + "), arXiv search (" + P2["rule 126 rule 18 cellular automaton factor map cycles periodic boundary"] + ") nothing relevant. That rule 18 is the 'derivative' of rule 126 is folklore.",
    status="lemma", drop_reason="one rule is a factor of the other through the difference map; three-line proof",
    surplus_bits=round(match.surplus_bits(c18 + R["ring18.ncycles"], hypotheses_tried=792 * 791), 1), hypotheses_tried=792 * 791,
    searches=[q1("1,5,11,7,1,29,73,81,89,191,287,197,101,557"), l["qid"], P2["rule 126 rule 18 cellular automaton factor map cycles periodic boundary"]], script=PY + "checks_misc.py")
# 9
add(kind="equality", statement="Rule 146 always has exactly one more recurring state than rule 18, and rule 122 has two more on even rings and none more on odd rings.",
    formal="c_R(n) = number of states on cycles of rule R on Z_n. c_146(n) = c_18(n) + 1; c_122(n) = c_18(n) + 2*[n even]; also c_134(n) = c_6(n) + 1.",
    source="match.cross_match / differences between ring statistics", discovery_range="n = 3..22",
    truth="Tested to N", truth_detail="holds for every n from 3 to N = 26 (holdout 23..26 reached the planned frontier of the full-graph census)",
    novelty="Not found by us", novelty_detail="no direct search; sequences absent from the local OEIS snapshot (" + l["qid"] + ")",
    status="weak", drop_reason="the extra states are the all-ones fixed point (rules 146, 134) and a 2-cycle (rule 122); expected to be a short lemma, not chased",
    surplus_bits=round(match.surplus_bits(R["ring146.cyc"][20:], hypotheses_tried=792 * 791 * 3), 1), hypotheses_tried=792 * 791 * 3, script=PY + "checks_misc.py",
    notes="provable in principle: finite-state argument on defects; holdout smaller than discovery range (compute frontier of ring.c census at n = 26)")
# 10
add(kind="equality", statement="Rule 164 looks dull, but on a ring of even width its longest cycle is twice the longest cycle of rule 90 on a ring of half the width.",
    formal="L_164(n) = longest cycle of rule 164 on Z_n. L_164(n) = 1 if n is odd or n/2 is a power of 2; otherwise L_164(n) = 2*L_90(n/2).",
    source="ring.c census; comparison with rule 90 column", discovery_range="n = 3..22",
    truth="Tested to N", truth_detail="holds for every n from 3 to N = 26. The inequality >= is proved: on states with x_{2j} = 1 for all j the odd cells evolve by XNOR of neighbours and the two sublattices swap.",
    novelty="Not found by us", novelty_detail="local OEIS lookup of 1,1,1,2,1,1,1,6,1,4,1,14,... empty; no web search (dropped as lemma-type)",
    status="weak", drop_reason="embedding of (complemented) rule 90 on an alternating background is an obvious simulation; only 'nothing longer exists' is untested beyond 26",
    surplus_bits=round(match.surplus_bits([6, 4, 14, 14, 12, 62, 8, 126], hypotheses_tried=HYP), 1), hypotheses_tried=HYP, script=PY + "checks_misc.py")
# 11
add(kind="equality", statement="Several unrelated-looking elementary rules have exactly the same number of unreachable (Garden-of-Eden) states on every ring.",
    formal="g_R(n) = number of states of Z_n without a preimage under rule R. Among the 88 classes there are 32 groups with equal g on n = 3..26; 6 groups are not explained by reflection, input complement or output complement: {3,11,19,136,138,200}, {4,12,32,34}, {7,35,140,168}, {13,33,132,162}, {14,28,42,50,56,76}, {15,51,170,204}.",
    source="match.cluster_equal on Garden-of-Eden counts (ring.c)", discovery_range="n = 3..22",
    truth="Proven", truth_detail="both sides are C-finite of order <= s (s = size of the monoid of 4x4 boolean preimage matrices, 5..71 for these rules); goe_tm.py computes the counts exactly by a DP over the monoid and checks agreement on s + s' + 1 consecutive terms for every pair in the 6 groups (and in 20 of the 26 symmetry-explained groups). The DP agrees with the brute-force census for all 88 rules, n = 3..26. See proofs/S6-0011.md.",
    novelty="Not found by us", novelty_detail="no search run: transfer-matrix lemma by construction",
    status="lemma", drop_reason="C-finite by construction (de Bruijn / subset monoid); images are the same subshift of finite type up to complement",
    surplus_bits=round(match.surplus_bits(R["ring3.goe"], hypotheses_tried=88 * 87), 1), hypotheses_tried=88 * 87, script=PY + "goe_tm.py",
    notes="decidable class: equality of two C-finite sequences, proved by the order bound (done)")
# 12
add(kind="recurrence", statement="The number of unreachable states of rule 90 on a ring of width n is 4 times the number two widths earlier; similar exact rules are certified for 56 of the 88 rule classes.",
    formal="g_90(n) = 4 g_90(n-2) (n >= 5), g_90 = 4,12,16,48,...; generally g_R satisfies a linear recurrence of order <= s+1, s = size of the monoid generated by the two 4x4 boolean preimage matrices; certified for the 56 classes with s <= 80 (orders 0..12, e.g. rule 30 order 6, rule 110 order 10, rule 126 order 12); for the other 32 classes (s up to 2375, rule 22) the recurrence is only guessed.",
    source="recur.cfinite on Garden-of-Eden counts + explain.cfinite_recurrence_certificate with the monoid order bound", discovery_range="n = 3..26",
    truth="Proven", truth_detail="order bound from the finite monoid (proofs/S6-0011.md); goe_tm.py generates 2(s+1)+6 exact terms per rule by the monoid DP and fits the recurrence on them",
    novelty="Known", novelty_detail="OEIS A084221 (rule 90), A000225 (rule 0), A027973 (rule 4); transfer-matrix method (Jen; Voorhees)", status="lemma",
    drop_reason="transfer matrix; C-finite by construction", surplus_bits=50.0, hypotheses_tried=88, script=PY + "goe_tm.py")
# 13
l = lk(R["ring1.cyc"][:20], "S6-0013")
add(kind="equality", statement="The number of recurring states of rule 1, of rule 19, and the number of fixed points of the majority rule 232 are the same on every ring.",
    formal="c_1(n) = c_19(n) = fix_232(n) for n >= 3 (2,6,12,20,30,46,74,122,200,324,...), where c = states on cycles, fix = fixed points; the sequence satisfies a(n) = 2a(n-1) - a(n-2) + a(n-4) on the data.",
    source="match.cluster_equal on ring statistics", discovery_range="n = 3..22",
    truth="Tested to N", truth_detail="holds for every n from 3 to N = 26; fix_232 is C-finite by transfer matrix, the cyclic-state counts are not certified",
    novelty="Known", novelty_detail="OEIS A007039 matches (" + l["qid"] + "); the fixed points of the majority rule are the cyclic words without isolated cells",
    status="known", drop_reason="value sequence is A007039; the cyclic states of rules 1 and 19 are the period-2 partners of those words (not written out)",
    surplus_bits=round(match.surplus_bits(R["ring1.cyc"], hypotheses_tried=792 * 791), 1), hypotheses_tried=792 * 791, searches=[l["qid"]], script=PY + "checks_misc.py")
# 14
l = lk(R["ring6.cyc"][:20], "S6-0014")
add(kind="structure", statement="Rule 6 is a simple 'class 2' rule, yet its count of recurring states on rings satisfies no short linear recurrence in our data.",
    formal="c_6(n), n = 3..26: 1,11,11,27,15,51,55,133,111,263,287,633,671,1363,1599,3159,3839,7141,9087,16481,21759,38103,51711,88585. No constant-coefficient recurrence of order <= 9 fits; all cycles have length n or 2n; c_134 = c_6 + 1.",
    source="recur.cfinite (negative), ring.c", discovery_range="n = 3..22",
    truth="Tested to N", truth_detail="no recurrence of order <= 9 on N = 24 terms (n = 3..26)",
    novelty="Not found by us", novelty_detail="local OEIS snapshot lookup empty (" + l["qid"] + "); no web search",
    status="weak", drop_reason="negative statement with little evidence (24 terms); the cycles are shift orbits so the count is a necklace-type sum, expected to be a Moebius transform of a C-finite sequence",
    surplus_bits=0.0, hypotheses_tried=HYP, searches=[l["qid"]], script="areas/automata/ring 6 3 26")
# 15
add(kind="equality", statement="For rule 15 the number of different cycle lengths on a ring of width n is the number of divisors of n.",
    formal="Rule 15 (x_i' = NOT x_{i-1}) on Z_n: #{cycle lengths} = d(n) for all n >= 1.",
    source="oeis.lookup_local on 'number of distinct cycle lengths' (hit A000005)", discovery_range="n = 3..26",
    truth="Proven", truth_detail="areas/automata/proofs/S6-0015.md (complemented shift); data n = 3..26",
    novelty="Known", novelty_detail="OEIS A000005 as a number sequence; the statement is an exercise on the complemented shift",
    status="lemma", drop_reason="rule 15 is the shift composed with complement", surplus_bits=round(match.surplus_bits(R["ring15.ndistinct"], hypotheses_tried=HYP), 1),
    hypotheses_tried=HYP, script=PY + "checks_misc.py")
# 16  SURVIVOR
tot = S1["tot3c1749.total"]
l = lk(tot[:30], "S6-0016"); l2 = lk([(x - 1) // 2 for x in tot[:30]], "S6-0016", "(a-1)/2")
ig = lambda n: n ^ ig(n >> 1) if n else 0
add(kind="closed_form", statement="A three-colour cellular automaton (totalistic code 1749) started from one cell: add up all cell values at step n and you get twice the n-th number of the inverse Gray code, plus one.",
    formal="Cells in {0,1,2} on Z; new cell = f(left+centre+right) with f(0..6) = 0,1,2,1,0,1,2 (Wolfram 3-colour totalistic code 1749). Start: one cell of value 1. T(n) = sum of all cell values at step n. Claim: T(n) = 2*A006068(n) + 1 for all n >= 0, where A006068(n) = n XOR (n>>1) XOR (n>>2) XOR ... ; equivalently T(0) = 1, T(2^k + m) = 2^(k+2) - T(m) for 0 <= m < 2^k. T = 1,3,7,5,15,13,9,11,31,29,25,27,17,19,23,21,...",
    source="census of the 729 quiescent 3-colour totalistic codes (gen1d.totalistic, 200 steps); 2-regularity rank test (rank 3); variant_lookup.py: (a-1)/2 hits A006068 in the local OEIS snapshot",
    discovery_range="n = 0..200",
    truth="Tested to N", truth_detail="holds for every n from 0 to N = 20000 (check_S6-0016.py); holdout 201..20000",
    novelty="Not found by us", novelty_detail="OEIS: term search (" + q1("1,3,7,5,15,13,9,11,31,29,25,27,17,19") + ") returns only A309790 (a signed relative, no CA); A006068 entry read, mentions no cellular automaton (word 'automat' occurs only in a reference title, Profinite automata); searches '\"Rule 1749\"', 'totalistic cellular automaton Gray code' empty (e75c33bc0f3a, " + q1("totalistic cellular automaton Gray code") + ", 560cc7a9587b, e1d2fae19c0a); arXiv: " + P2["three-color totalistic cellular automaton Gray code"] + ", " + P2["cellular automaton single seed sum of cell values binary reflected Gray code 2-regular sequence"] + " nothing relevant; web search 708b2f4e8da1 (NKS, Wolfram Atlas, MathWorld pages) no mention of Gray code",
    status="survivor", surplus_bits=round(match.surplus_bits(tot[:201], fitted_params=2, hypotheses_tried=193 * 7 * 390000), 1), hypotheses_tried=193 * 7 * 390000,
    searches=[l["qid"], l2["qid"], q1("1,3,7,5,15,13,9,11,31,29,25,27,17,19"), q1("totalistic cellular automaton Gray code"), "560cc7a9587b", "e1d2fae19c0a", "e75c33bc0f3a",
              P2["three-color totalistic cellular automaton Gray code"], P2["cellular automaton single seed sum of cell values binary reflected Gray code 2-regular sequence"], "708b2f4e8da1"],
    script=PY + "check_S6-0016.py 20000", scores={"surprise": 3.5},
    notes="provable in principle by induction on the nested pattern (2-automatic). Partial argument found: the rule commutes with v -> 2-v, the centre column is always 1, row 2^k is 1 2..2 1 2..2 1, and for m < 2^(k-1) the three seeds evolve independently, which gives T(2^k+m) = 2^(k+2) - T(m) on that half-range; the other half needs the collision analysis. Parity of cells follows rule 150, so #cells equal to 2 = A006068(n) - (A071053(n)-1)/2.")
# 17
d2 = S1["tot2r2c2.pop"]
l = lk(d2[:30], "S6-0017")
add(kind="closed_form", statement="The 5-neighbour rule 'a cell is on exactly when one cell of its 5-cell window was on' has 2^(ones in n) cells at even steps 2n and five times that at odd steps.",
    formal="2-colour radius-2 totalistic code 2 (new = 1 iff the 5-cell sum is 1), single cell: a(2n) = 2^popcount(n), a(2n+1) = 5*2^popcount(n).",
    source="census of the 32 quiescent radius-2 totalistic codes; 2-regularity test", discovery_range="n = 0..200",
    truth="Tested to N", truth_detail="holds for every n from 0 to N = 4096 (kill_r2.py)",
    novelty="Not found by us", novelty_detail="local OEIS snapshot lookup of 1,5,2,10,2,10,4,20,... empty (" + l["qid"] + "); no web search (dropped as weak)",
    status="weak", drop_reason="no surprise: at even steps the live cells are isolated and form the rule-90 pattern at scale 2 (blocking argument); provable in principle by induction on the nested pattern",
    surplus_bits=round(match.surplus_bits(d2[:200], fitted_params=2, hypotheses_tried=HYP), 1), hypotheses_tried=HYP, searches=[l["qid"]], script=PY + "kill_r2.py 4096")
# 18
add(kind="recurrence", statement="About sixty three-colour totalistic rules and five 5-neighbour rules grow from one cell in nested patterns whose cell counts obey fixed doubling rules.",
    formal="For radius-2 codes 6, 14, 30, 34, 42 (population) and 3-colour codes 15, 57, 75, 129, 291, 426, 453, 723, 1482, 1533, 1911 (sum of cell values): every sequence a(16n+r), 0 <= r < 16, is a fixed rational combination of 1 and a(2^e n + r'), e <= 3 (2-regular, rank 3..7).",
    source="detect.kregular_rank on 729 + 32 sequences; detect.kregular_kill", discovery_range="relations fitted on n < 384",
    truth="Tested to N", truth_detail="relations fitted on steps < 384 hold on every step up to N = 4096 for all 17 listed rules (kill_r2.py)",
    novelty="Not found by us", novelty_detail="variant_lookup.py: affine variants of 193 structured sequences against the local OEIS snapshot gave hits only for codes 186, 1482 (rule 126/150 doubled), 1749 (S6-0016); no web search",
    status="weak", drop_reason="generic: nested (substitution) patterns give 2-regular counts; no single member is surprising",
    surplus_bits=100.0, hypotheses_tried=761 * 2, script=PY + "kill_r2.py 4096", notes="provable in principle by the substitution-system description of each pattern")
# 19
add(kind="equality", statement="Three two-dimensional rules on the 9-cell square neighbourhood have, at every step, a perfect-square number of cells: the square of the count for one-dimensional rules 22, 126 and 150.",
    formal="Moore totalistic rule 'ON iff the sum of the 3x3 block is in C', single cell: C={1}: pop = (A071044(n))^2; C={1,2,4}: pop = (A071051(n))^2; C={1,3,9}: pop = (A071053(n))^2; adding 5, 7, 8 to C changes nothing.",
    source="roundness scan (perfect squares) over 1689 2D sequences, then match against the 1D census", discovery_range="n = 0..130",
    truth="Proven", truth_detail="tensor-product argument, areas/automata/proofs/S6-0019.md; data n = 0..130",
    novelty="Not found by us", novelty_detail="no search run: forced by an obvious simulation (outer product of two 1D configurations)",
    status="lemma", drop_reason="the 2D rule is the tensor square of the 1D rule", surplus_bits=300.0, hypotheses_tried=1689 * 2613, script=PY + "gen2d.py 130")
# 20
add(kind="equality", statement="For 'odd-count' rules on the square, king-move and hexagonal grids, it makes no difference from a single cell whether live cells survive on odd counts or always die.",
    formal="Neighbourhood N inside {-1,0,1}^2 without the origin. Rule A: ON iff odd number of ON neighbours. Rule B: ON iff currently OFF and odd number of ON neighbours. From a single cell A and B produce the same configuration at every step.",
    source="comparison of B/S-empty with B/S=B for all birth sets (kill2d_surv.py)", discovery_range="n = 0..130",
    truth="Proven", truth_detail="areas/automata/proofs/S6-0020.md (supports of P^t and P^(t+1) over GF(2) are disjoint); data to 400 steps",
    novelty="Known", novelty_detail="polynomial arithmetic over GF(2) (Martin-Odlyzko-Wolfram 1984 framework); population is OEIS A160239 (Fredkin replicator)",
    status="lemma", drop_reason="additive rule; parity of the sublattice", surplus_bits=300.0, hypotheses_tried=255 + 63, script=PY + "kill2d_surv.py 400")
# 21
l = lk(S2["moore.B1.S"][:24], "S6-0021")
add(kind="equality", statement="On the king-move grid, 'born with exactly one neighbour, never survive' and 'born with one, survive with one' give the same picture from one cell.",
    formal="Moore neighbourhood, B1/S(empty) and B1/S1 from a single cell: identical configurations; population a(2n) = 4^popcount(n), a(2n+1) = 8*4^popcount(n).",
    source="match.cluster_equal over 2D census", discovery_range="n = 0..130",
    truth="Tested to N", truth_detail="identical for every step up to N = 400; live cells only ever have 0, 2 or 4 live neighbours",
    novelty="Known", novelty_detail="OEIS A213178 (B1/S1), whose comments note that isolated cells cannot satisfy the survival rule", status="known",
    drop_reason="in the OEIS", surplus_bits=round(match.surplus_bits(S2["moore.B1.S"][:60]), 1), hypotheses_tried=255, searches=[l["qid"]], script=PY + "kill2d_surv.py 400 moore:1")
# 22
a, b = S2["moore.B168.S"], S2["moore.B168.S168"]
k = next(i for i in range(len(a)) if a[i] != b[i])
add(kind="equality", statement="On the king-move grid the rules B168/S(none) and B168/S168 have identical populations from one cell for 49 steps, and differ at step 50.",
    formal="Moore neighbourhood, birth on 1, 6 or 8 live neighbours; S = {} versus S = {1,6,8}; single cell. Hypothesis: equal populations for all n.",
    source="comparison of B/S-empty with B/S=B for all 255 Moore birth sets", discovery_range="n = 0..49",
    truth="Refuted", truth_detail=f"fails at n = {k}: populations {a[k]} (no survival) vs {b[k]} (survival on 1,6,8). Siblings: B167 fails at 36, B158 at 20, B156 at 13.",
    novelty="Not found by us", novelty_detail="no searches run: refuted first", status="killed", drop_reason="counterexample at step 50 after 50 agreeing terms",
    surplus_bits=0.0, hypotheses_tried=255 + 63, script=PY + "kill2d_surv.py 100 moore:168")
# 23
add(kind="structure", statement="For 26 other birth sets on the king-move grid (such as 16, 18, 136, 178) and 8 on the hexagonal grid, a live cell never has a 'birth' number of live neighbours, so survival-like-birth changes nothing from one cell.",
    formal="Moore: B in {16, 18, 136, 138, 178, 1356, 1358, 1367, 1368, 1378, 13567, 13568, 13578, 13678, 135678, and those inside {1,3,5,7}}; hex: B in {1,13,15,16,135,136,156,1356}. In the B/S-empty evolution from one cell no live cell has a live-neighbour count in B (observed counts: 0,2,4, and 3 for B16; hex: 0,2).",
    source="kill2d_surv.py", discovery_range="n = 0..130",
    truth="Tested to N", truth_detail="no live cell with count in B at any step up to N = 400 for all 30 Moore and 8 hex birth sets listed in data/kill2d_surv.txt",
    novelty="Not found by us", novelty_detail="arXiv search " + P2["outer totalistic cellular automaton single cell birth without survival neighbour counts Moore"] + " nothing relevant; no OEIS search",
    status="weak", drop_reason="siblings B156/B158/B167/B168 fail at steps 13-50 (S6-0022), so 400 steps is thin evidence for the non-nested members; the nested members are provable in principle",
    surplus_bits=20.0, hypotheses_tried=255 + 63, searches=[P2["outer totalistic cellular automaton single cell birth without survival neighbour counts Moore"]], script=PY + "kill2d_surv.py 400")
# 24
z = SP["pile.Z2.otop"]; f4 = lambda n: sum(n // 4 ** j for j in range(1, 12))
k = next(n for n in range(len(z)) if z[n] != f4(n))
l = lk(z[:24], "S6-0024")
add(kind="closed_form", statement="Drop n grains on one square of an infinite grid: the number of times that square topples looked like n/4 + n/16 + n/64 + ... (rounded down each time), for the first 27 values.",
    formal="Abelian sandpile on Z^2 (topple at >= 4), n chips at the origin; o(n) = number of topplings of the origin. Hypothesis: o(n) = sum_{j>=1} floor(n/4^j) (OEIS A054893).",
    source="oeis.lookup_local on sandpile statistics (hit A054893 on 24 terms)", discovery_range="n = 0..23",
    truth="Refuted", truth_detail=f"fails at n = {k}: sandpile gives {z[k]}, formula gives {f4(k)}", novelty="Not found by us", novelty_detail="no searches run: refuted first (the numeric coincidence with A054893 is recorded in " + l["qid"] + ")",
    status="killed", drop_reason="accidental agreement of 28 terms", surplus_bits=0.0, hypotheses_tried=54 * 4, searches=[l["qid"]], script=PY + "gen_pile.py")
# 25
z = SP["pile.hexl.otop"]; f6 = lambda n: sum(n // 6 ** j for j in range(1, 12)); zt = SP["pile.hexl.topp"]
k1 = next(n for n in range(len(z)) if z[n] != f6(n)); k2 = next(n for n in range(len(zt)) if zt[n] != f6(n))
add(kind="closed_form", statement="The same guess on the triangular lattice (each site has 6 neighbours): topplings of the centre = n/6 + n/36 + ... holds for 54 values, then fails.",
    formal="Sandpile on the triangular lattice (degree 6), n chips at the origin. Hypotheses: origin topplings = total topplings = sum_{j>=1} floor(n/6^j) (A054895).",
    source="oeis.lookup_local (A054895 on 24 terms)", discovery_range="n = 0..23",
    truth="Refuted", truth_detail=f"origin topplings fail at n = {k1} ({z[k1]} vs {f6(k1)}); total topplings fail at n = {k2}", novelty="Not found by us",
    novelty_detail="no searches run: refuted first", status="killed", drop_reason="accidental agreement", surplus_bits=0.0, hypotheses_tried=54 * 4, script=PY + "gen_pile.py")
# 26
t3, hn = SP["pile.tree3.topp"], SP["pile.honey.topp"]
k = next(n for n in range(len(hn)) if hn[n] != t3[n])
add(kind="equality", statement="A sandpile on the honeycomb lattice needs exactly as many topplings as one on the infinite 3-branching tree, for up to 32 grains.",
    formal="n chips at one vertex; total topplings on the honeycomb lattice (degree 3) versus the infinite 3-regular tree. Hypothesis: equal for all n.",
    source="match.cluster_equal across sandpile graphs", discovery_range="n = 0..32",
    truth="Refuted", truth_detail=f"fails at n = {k}: honeycomb {hn[k]}, tree {t3[k]} (the pile first wraps around a hexagon)", novelty="Not found by us",
    novelty_detail="no searches run: refuted first", status="killed", drop_reason="the honeycomb has girth 6; agreement is forced only while the pile stays inside a tree-like ball",
    surplus_bits=0.0, hypotheses_tried=54 * 53, script=PY + "gen_pile.py")
# 27
ot = SP["pile.tree3.otop"]
add(kind="closed_form", statement="On the infinite tree where every vertex has 3 neighbours, the number of times the starting vertex topples has a formula in the binary digits of the number of grains.",
    formal="n chips at a vertex of the 3-regular tree, K = floor(n/3) + 1: root topplings = 2K - s_2(K) - floor(log2 K) - 1 (s_2 = binary digit sum). Values at n = 0,3,6,...: 0,1,2,4,5,7,8,11,12,14,15,18,...",
    source="gen_pile.pile('tree3'); differences depend on trailing binary digits", discovery_range="n = 0..300",
    truth="Proven", truth_detail="proofs/S6-0028.md; simulation agrees for n <= 300", novelty="Known",
    novelty_detail="OEIS A376116 (formula by Chai Wah Wu, 2024); Inagaki, Khovanova, Luo, On chip-firing on undirected binary trees, Ann. Comb. 2025; arXiv:2501.06675",
    status="known", drop_reason="in the OEIS with the same formula", surplus_bits=round(match.surplus_bits(ot[0::3][:60]), 1), hypotheses_tried=54 * 4,
    searches=[q1("0,1,2,4,5,7,8,11,12,14,15,18,19,21,22,26"), P2["chip-firing infinite binary tree stable configuration binary expansion"]], script=PY + "checks_misc.py")
# 28
add(kind="structure", statement="The final sandpile on the 3-neighbour tree spells out the number of grains: the heights by distance from the start are the digits of floor(n/3) written in base 2 with digits 1 and 2.",
    formal="n chips at o in the 3-regular tree. Final height at distance r >= 1 is h_r, with floor(n/3) = sum_{r>=1} h_r 2^(r-1), h_r in {1,2} for r <= L = floor(log2(floor(n/3)+1)), 0 beyond; h_0 = n mod 3. Each vertex at distance r topples u_r = sum_{i=r..L} (floor(K/2^i) - 1) times, K = floor(n/3)+1; total topplings = u_0 + sum_{r>=1} 3*2^(r-1) u_r.",
    source="gen_pile.pile('tree3'): support sizes 3(2^L - 1) and toppling increments 1,5,15,37,83,177", discovery_range="n = 0..300",
    truth="Proven", truth_detail="least action principle argument, areas/automata/proofs/S6-0028.md; simulation n <= 300 (root topplings, total topplings, support)",
    novelty="Known", novelty_detail="classical family: chip-firing on binary trees (Inagaki-Khovanova-Luo 2025, arXiv:2410.00039; Agrawal et al. arXiv:2501.06675; OEIS A376116). The total-toppling sequence 1,2,7,8,13,14,29,... was not found in the OEIS (" + q1("1,2,7,8,13,14,29,30,35,36,51,52,57,58,95") + ").",
    status="lemma", drop_reason="short proof; same model as the cited chip-firing papers", surplus_bits=200.0, hypotheses_tried=54 * 4,
    searches=[q1("1,2,7,8,13,14,29,30,35,36,51,52,57,58,95"), q1("sandpile tree bijective base"), P2["chip-firing infinite binary tree stable configuration binary expansion"]], script=PY + "checks_misc.py")
# 29
l = lk(S1["lin4_011.nonzero"][:30], "S6-0029")
add(kind="structure", statement="For 'add your neighbours modulo m' rules (m = 3, 4, 5, 6) the counts of non-zero cells from one cell are the known digit-product sequences.",
    formal="Additive rules new_i = sum_j c_j old_{i+j} mod m, radius 1, all coefficient triples up to reflection, m in {3,4,5,6}: nonzero counts, sums and counts of 1s for n = 0..200 (723 sequences, 241 distinct). E.g. (1+x)^n mod 3: A006047; mod 4: A382723; mod 5: A194459; mod 6: A382724.",
    source="gen1d.linear_mod, scan1d.py lin", discovery_range="n = 0..200",
    truth="Proven", truth_detail="coefficients of a polynomial power over Z_m; p-regular by Lucas-type theorems (m prime power), CRT for m = 6; data n = 0..200",
    novelty="Known", novelty_detail="OEIS A006047, A051638, A206424, A382723, A384715, A194459, A385825, A382724; Martin-Odlyzko-Wolfram 1984",
    status="lemma", drop_reason="polynomial arithmetic over a finite ring", surplus_bits=100.0, hypotheses_tried=723, searches=[l["qid"]], script=PY + "scan1d.py lin")
# 30  SURVIVOR
_cv = {}
for _f in ("coven_all_16.txt", "coven_all_23.txt"):
    for _ln in open(D / _f):
        _p = _ln.split()
        if len(_p) >= 9 and _p[1].isdigit(): _cv[(_p[0], int(_p[1]))] = [int(x) for x in _p[2:8]]
# evidence: the statistics of 1100 predicted from those of 1000 (not related by reversal or complement), n = 7..23
assert all(_cv[("1000", n)] == _cv[("1100", n)] for n in range(7, 24))
SB30 = round(match.surplus_bits([x for n in range(7, 24) for x in _cv[("1100", n)][:3]], hypotheses_tried=46 * 20), 1)
add(kind="equality", statement="Take a ring of cells and a binary word B; at each step flip every cell that sees B written immediately to its right. How the states flow into cycles (how many states are unreachable, how many recur, all cycle lengths, the longest run-in) depends only on which shifts of B overlap B itself, not on the word.",
    formal="For B = b_1..b_r in {0,1}^r and n > r let G_B: {0,1}^(Z_n) -> itself, G_B(x)_i = x_i XOR [x_{i+1} = b_1, ..., x_{i+r} = b_r]. Autocorrelation set AC(B) = {k in 0..r-1 : b_{k+1..r} = b_{1..r-k}}. Claim: if |B| = |B'| and AC(B) = AC(B') then for every n > r the functional graphs of G_B and G_B' have the same number of states without preimage, the same number of states on cycles, the same multiset of cycle lengths and the same maximal transient length. (Known base case: fixed points = ring words avoiding B, Guibas-Odlyzko.) Rule 154 is shift o G_10 up to reflection.",
    source="follow-up of the rule 154 lemma: census of Coven-type toggle maps for all words (coven.py, then coven.c); grouping by autocorrelation (coven_autocorr.py)",
    discovery_range="unbordered words of length <= 5, n <= 14 (30 word-pairs)",
    truth="Tested to N", truth_detail="all 254 words of length 2..8 starting with 1 (46 length/autocorrelation classes, 27 with more than one word, many not related by reversal or complement): identical statistics for every n up to N = 23 (lengths <= 6) and N = 19 (lengths 7, 8); 3166 (word, n) functional graphs, 0 differences. Two independent implementations (C and pure Python).",
    novelty="Not found by us", novelty_detail="arXiv searches " + ", ".join(P2[k] for k in ["cellular automaton autocorrelation word cycle structure periodic configurations toggle", "Coven aperiodic cellular automata periodic points", "block maps x_0 + product (x_i + b_i) autocorrelation polynomial conjugacy"]) + " nothing relevant; OEIS searches " + ", ".join(P2[k] for k in ["cellular automaton toggle word autocorrelation ring cycles", "256,512,1009,2048", "32,55,128,256,500,1024,2048,4051,8192,16384,32720"]) + " empty; web searches on Coven 1980 and Blanchard-Maass 1996 (logged 347aec478bb4, 824383cfad1e, 5ea8ea2000ff) describe the family (aperiodic words only, entropy, equicontinuity) but no ring statistics. The maps themselves are Coven's block maps; the fixed-point case is Guibas-Odlyzko 1981.",
    status="survivor", surplus_bits=SB30, hypotheses_tried=46 * 20,
    searches=[P2[k] for k in ["cellular automaton autocorrelation word cycle structure periodic configurations toggle", "Coven aperiodic cellular automata periodic points", "block maps x_0 + product (x_i + b_i) autocorrelation polynomial conjugacy", "cellular automaton toggle word autocorrelation ring cycles", "256,512,1009,2048", "32,55,128,256,500,1024,2048,4051,8192,16384,32720"]] + ["347aec478bb4", "824383cfad1e", "5ea8ea2000ff"],
    script=PY + "check_S6-0030.py 5 13   (full range: areas/automata/run_coven_all.sh 2 6 7 23 | " + PY + "coven_autocorr.py /dev/stdin)", scores={"surprise": 4.0},
    notes="We found no conjugacy: the set of occurrences of B does not evolve autonomously. Not explained by symmetry: e.g. 1000 vs 1100, 1001 vs 1011, 100001 vs 100101 vs 100111. Words with different autocorrelation give different statistics. A proof might go through a Guibas-Odlyzko style count of periodic points of every period.")
# 31
add(kind="closed_form", statement="When the word B never overlaps itself, the flip-if-you-see-B map on a ring of n cells shuffles all states perfectly unless the length of B divides n, and then the number of recurring states is given by a short formula.",
    formal="B unbordered (AC(B) = {0}), |B| = r, G_B as in S6-0030. If r does not divide n, G_B is a bijection of {0,1}^n. If n = r m then exactly 2^n - r (2^m - 2^(m-q)) states are on cycles, q = 2^(v_2(m)). (r = 2 is rule 154, S6-0004.)",
    source="coven.c census for the 42 unbordered words of length 2..7", discovery_range="r <= 5, n <= 14",
    truth="Tested to N", truth_detail="holds for all 42 unbordered words of length 2..7 and every n from 8 to N = 20 (546 cases, coven_analyze.py)",
    novelty="Not found by us", novelty_detail="OEIS term searches (" + P2["256,512,1009,2048"] + ", " + P2["32,55,128,256,500,1024,2048,4051,8192,16384,32720"] + ") empty; family is Coven's aperiodic block maps",
    status="weak", drop_reason="for B = 1 0^(r-1) the rule 154 argument (S6-0004) should carry over with r sparse classes; for other unbordered words it would follow from S6-0030. Kept as a corollary-type entry, not a separate survivor.",
    surplus_bits=round(match.surplus_bits([4051, 262000, 244, 4080, 65476, 1048512, 1009, 32748, 1048501, 4078, 262120, 16363], fitted_params=2, hypotheses_tried=HYP), 1), hypotheses_tried=HYP,
    searches=[P2["256,512,1009,2048"], P2["32,55,128,256,500,1024,2048,4051,8192,16384,32720"]], script="areas/automata/run_coven.sh 2 7 8 20 > out.txt; " + PY + "coven_analyze.py out.txt",
    notes="provable in principle for B = 10^(r-1) by the method of proofs/S6-0004.md")
# 32
add(kind="round", statement="Among all 2187 three-colour totalistic rules on rings, the only ones whose number of recurring states is always a product of 2s and 3s are the additive ones.",
    formal="3-colour radius-1 totalistic codes 0..2186 on rings n = 3..11: c(n) = states on cycles. Codes with c(n) 3-smooth for all n and non-constant: 588 (sum mod 3) and its relatives 420, 925, 1261 (c = 1,27,81,27,729,2187,1,19683,59049), and 27 codes reducing to rule 150 mod 2 (c = 2,16,32,4,128,...). No code is a bijection on all rings.",
    source="ring3.c census, series.roundness-style filter", discovery_range="n = 3..11",
    truth="Tested to N", truth_detail="exhaustive over 2187 codes for n = 3..N = 11 (compute frontier chosen: 3^11 states per code)",
    novelty="Known", novelty_detail="additive rules over Z_3 / Z_2: Martin-Odlyzko-Wolfram 1984", status="lemma", drop_reason="the round counts come from linear algebra over a finite field",
    surplus_bits=10.0, hypotheses_tried=2187, script="areas/automata/ring3 0 2186 3 11")
# 33
l = lk(R["ring30.seedperiod"][:22], "S6-0033"); l2 = lk(R["ring90.longest"][:22], "S6-0033")
add(kind="structure", statement="Our ring computations reproduce the OEIS tables of single-cell periods for rules 30, 45, 73, 110, 126 and others, and the Martin-Odlyzko-Wolfram cycle lengths for rules 90 and 150.",
    formal="ring.c, n = 3..26: single-cell eventual period of rule 30 = A334496, rule 45 = A334508, rule 110 = A180001, rule 126 = A334506, rule 73 = A334510, rule 41 = A334509, rule 22 = A174444; longest cycle rule 90 = A085587, rule 150 = A085588, rule 30 = A334497, rule 45 = A401854; cyclic states of rule 60 = A059991.",
    source="scan_ring.py --lookup (oeis.lookup_local on 330 distinct ring sequences; 78 with hits)", discovery_range="n = 3..26",
    truth="Tested to N", truth_detail="agreement with the OEIS data on all N = 22 looked-up terms of each listed sequence", novelty="Known",
    novelty_detail="OEIS A334496-A334515, A180001, A085587, A085588, A059991, A401854", status="known", drop_reason="calibration of ring.c",
    surplus_bits=round(match.surplus_bits(R["ring30.seedperiod"]), 1), hypotheses_tried=792, searches=[l["qid"], l2["qid"]], script=PY + "scan_ring.py --lookup")
# 34
l = lk(SP["pile.Z2.supp"][:24], "S6-0034")
add(kind="structure", statement="n grains on a line spread to n consecutive sites (with a hole in the middle when n is even), and the toppling count is a sum of squares; on the square grid the number of occupied sites is the OEIS sequence for that model.",
    formal="Sandpile on Z (topple at >= 2), n chips at 0: support size n, visited sites 2*floor(n/2)+1, topplings T(2j) = T(2j+1) = j(j+1)(2j+1)/6. Z^2: support = A349990; triangular lattice: support = A349991.",
    source="gen_pile.py calibration; recur.cfinite (order 7 for T)", discovery_range="n = 0..400 (Z), 0..1500 (Z^2)",
    truth="Proven", truth_detail="Z: the final configuration is forced by conservation of the centre of mass and of chips; toppling count from the second moment. Z^2 values match A349990 on 24 terms.",
    novelty="Known", novelty_detail="OEIS A349990, A349991; textbook 1D sandpile", status="known", drop_reason="calibration", surplus_bits=50.0, hypotheses_tried=54,
    searches=[l["qid"]], script=PY + "gen_pile.py")

if __name__ == "__main__":
    led = Ledger("S6-automata")
    if led.all():
        print("shard already has", len(led.all()), "records; not adding again"); sys.exit(0)
    with budget("S6-automata", "census of CA / ring / sandpile sequences and candidate recording") as b:
        b["raw_hypotheses"] = HYP + 1770 * 1769 * 6 // 1000   # sequence-level detectors + (cross-match pairs / 1000, prefix-hashed)
        for f in E:
            c = led.add(**f)
            print(c.id, c.status, c.truth, "|", c.statement[:80])
