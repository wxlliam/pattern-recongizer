"""Candidate definitions for the S3-patterns shard (data only; record.py writes the ledger)."""
PW = ("Words: w = w_1..w_n over nonnegative integers. Inversion sequence: 0 <= w_i <= i-1. Ascent sequence: w_1 = 0 and "
      "w_i <= 1 + asc(w_1..w_{i-1}), asc = #{j : w_j < w_{j+1}}. RGF (restricted growth function = set partition): w_1 = 0 and "
      "w_i <= 1 + max(w_1..w_{i-1}). A vincular pattern p = p_1..p_k (dashes separate letters that may be far apart; letters "
      "written without a dash must be adjacent) occurs in w if there are i_1 < .. < i_k with w_{i_a} <,=,> w_{i_b} exactly when "
      "p_a <,=,> p_b, and i_{a+1} = i_a + 1 whenever p_a p_{a+1} has no dash. X(P,Q) = set of length-n objects of type X containing "
      "no occurrence of P or Q. ")
PP = ("Permutations sigma of [n] in one-line notation sigma(1)..sigma(n); vincular patterns as usual (e.g. 23-1: i < k with "
      "sigma(k) < sigma(i) < sigma(i+1); 3-2-1 classical; 132 without dashes = three consecutive entries). Av_n(S) = permutations "
      "of [n] with no occurrence of any pattern of S. Cycle structure refers to sigma as a map i -> sigma(i). ")
NPAIR = 8080 * 8079 // 2          # pairs of non-boring symmetry orbits compared
NOEIS = 4274 * 390000             # distinct sequences x OEIS entries
NREL = 30000                      # within-class relations screened by scan_rel.py
FRONT = "holdout shorter than the discovery range n<=8: compute frontier of the one-core census reached"
C = []
def E(**k): C.append(k)

# ------------------------------------------------------------------ survivors
E(tag="cycinv", status="survivor", kind="equality",
  statement="Among permutations in which every adjacent pair is followed only by entries larger than the smaller of the two, those that form a single cycle are exactly as numerous as the self-inverse permutations of a set with two fewer elements.",
  formal=PP + "Claim: for n >= 3, #{sigma in Av_n(23-1, 32-1) : sigma is an n-cycle} = I(n-2), where I(m) = number of involutions of [m] (A000085 = 1,1,2,4,10,26,76,...). (|Av_n(23-1,32-1)| = I(n), so equivalently cyc(n) = all(n-2).)",
  source="scan_rel.py: relations between the 12 filters (all, n-cycles, derangements, ...) of each of 1020 permutation classes; class = vincular pair (23-1, 32-1)",
  discovery_range="n = 1..10", truth="Tested to N", truth_detail="n <= 16 (discovery n<=10, holdout n = 11..16; 2390480 cycles at n=16)",
  novelty="Not found by us", seqs=[("P|23-1,32-1|cyc", 4)], hyp=NREL,
  nd="OEIS A000085 lists Av(consecutive 123, 132)-type results but nothing on n-cycles; arXiv hits (Li 2107.12353 on circular permutations, 2505.05651 on cycle-form avoidance, Archer-Laudone 2603.04218 arrow patterns) concern different objects as far as their abstracts show; papers not read in full.",
  tags=["S3-cycinv"],
  notes="Proof attempt: the class is the set of words built from blocks [m] or [x,m] with m the minimum of the unused values (gives I(n) = I(n-1)+(n-1)I(n-2)). An n-cycle must start x,1; contracting the element 1 leaves 'one free letter followed by a block word' on n-1 letters, and the claim becomes: among the (n-1)*I(n-2) such words exactly I(n-2) are cyclic. This is NOT uniform: the number of cyclic choices of the free letter per block word ranges over 0..5 (t3-type brute force, n<=10), so no one-line argument; not closed.",
  jobs=["P 15 23-1 32-1"], checks=[("eq", "P|23-1,32-1|cyc", "P|23-1,32-1|all", 2, 2)])

E(tag="uddu-fix", status="survivor", kind="equality",
  statement="Take the permutations with no three entries in decreasing order (anywhere) and no three consecutive entries in the order low-high-middle. On average such a permutation has exactly one fixed point, for every size.",
  formal=PP + "Claim: for all n >= 1, sum over sigma in Av_n(3-2-1, 132) [132 consecutive] of #{i : sigma(i) = i} equals |Av_n(3-2-1, 132)|. Both equal 1,2,4,9,23,63,178,514,1515,4545,13827,42540,132124,413741 for n=1..14.",
  source="scan_rel.py (totfix == all) over 1020 permutation classes; mixed classical + consecutive pair",
  discovery_range="n = 1..10", truth="Tested to N", truth_detail="n <= 14 (discovery n<=10, holdout n = 11..14; frontier of the generic generator)",
  novelty="Not found by us", seqs=[("P|132,3-2-1|totfix", 4)], hyp=NREL,
  nd="The same holds for Av(132) and Av(321) (Catalan; known, see the 'known' entry) and for Av(1-32,3-2-1) (trivial). For this class the count is OEIS A135307 (Dyck paths with no UDDU), whose entry does not mention permutations. arXiv searches on consecutive patterns + 321-avoiding + fixed points returned nothing relevant.",
  tags=["S3-uddu"],
  notes="Fixed points of a 321-avoider are its sum-components of size 1, but this class is NOT closed under direct sum (1 (+) 21 = 132), so the Catalan argument x*A^2 = A-1 does not apply: here it would force A = Catalan. Equivalent form: A = 1 + x*A*B with B = members not starting with a descent. Decidable in principle if the class has an algebraic generating tree (not established).",
  jobs=["P 13 132 3-2-1"], checks=[("eq", "P|132,3-2-1|totfix", "P|132,3-2-1|all", 0, 0)])

E(tag="X1", status="survivor", kind="equality",
  statement="Two differently defined families of integer words have the same counts: ascent sequences that never have a descent a>b preceded somewhere by a letter bigger than a, and inversion sequences avoiding two small vincular patterns.",
  formal=PW + "Claim: |A_n(2-10)| = |I_n(01-1, 2-01)| for all n. Both: 1,2,5,15,52,204,893,4313,22767,130299,802982,5297165 (n=1..12).",
  source="cluster_equal over 8080 symmetry orbits of pattern classes (inversion/ascent sequences, RGFs, Cayley permutations, permutation subsets); vincular singles and pairs of length 3",
  discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12 (holdout n = 9..12; " + FRONT + ")",
  novelty="Not found by us", seqs=[("A|2-10|all", 4)], hyp=NPAIR,
  nd="Sequence not in the OEIS snapshot (local lookup and web search by terms). I_n(01-1) alone is counted by the Fishburn numbers like all ascent sequences (A022493, matches n<=11; vincular patterns in inversion sequences: Lin-Yan 2020, Auli-Elizalde arXiv 2003.11533), so a bijection I_n(01-1) -> A_n transporting 2-01 to 2-10 would explain it; Lin-Fu arXiv 2003.11813 treat 12-0 in both families; we found no statement of this pair (papers known to us only through abstracts and OEIS citations).",
  tags=["S3-X1", "S3-xIA"], notes="One of a family (see next entry). Likely provable by a refined bijection between I_n(01-1) and ascent sequences; not attempted beyond that remark.",
  jobs=["A 11 2-10", "I 11 01-1 2-01"], checks=[("eq", "A|2-10|all", "I|01-1,2-01|all", 0, 0)])

E(tag="X2", status="survivor", kind="equality",
  statement="Two more coincidences of the same kind: inversion sequences avoiding the vincular pattern 01-1 together with a second pattern are equinumerous with ascent sequences avoiding an unrelated-looking pair.",
  formal=PW + "Claims, for all n: (a) |I_n(01-1, 12-0)| = |A_n(100, 21-0)| = |A_n(110, 21-0)| = 1,2,5,14,45,164,669,3012,14789,78430,445793,2698842; (b) |I_n(01-1, 021)| = |A_n(101, 201)| = 1,2,5,14,44,154,597,2547,11880,60188,329223,1933832 (n=1..12; 100, 110, 101, 201, 021 are consecutive patterns).",
  source="cluster_equal over 8080 symmetry orbits (same census)", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 for both (holdout n = 9..12; " + FRONT + ")",
  novelty="Not found by us", seqs=[("A|100,21-0|all", 4), ("A|101,201|all", 4)], hyp=NPAIR,
  nd="Neither sequence is in the OEIS snapshot or found by web term search; arXiv queries on inversion+ascent sequences with vincular patterns gave only Lin-Fu 2003.11813 (pattern 12-0).",
  tags=["S3-X2", "S3-xIA"], notes="Family with S3 X1: all three have I_n(01-1, .) on one side. A_n(100,21-0) = A_n(110,21-0) is itself not a symmetry.",
  jobs=["I 11 01-1 12-0", "A 11 100 21-0", "A 11 110 21-0", "I 11 01-1 021", "A 11 101 201"],
  checks=[("eq", "I|01-1,12-0|all", "A|100,21-0|all", 0, 0), ("eq", "A|110,21-0|all", "A|100,21-0|all", 0, 0), ("eq", "I|01-1,021|all", "A|101,201|all", 0, 0)])

E(tag="X4", status="survivor", kind="equality",
  statement="Inversion sequences with no 'rise later followed by something bigger' pattern 0-12 and no consecutive 010 are as numerous as permutations avoiding the vincular pattern 1-23 and the consecutive pattern 231.",
  formal=PW + PP + "Claim: |I_n(0-12, 010)| = |Av_n(1-23, 231)| for all n (231 consecutive, 010 consecutive). Both: 1,2,4,9,25,83,307,1242,5516,26659,138345,765867 (n=1..12).",
  source="cluster_equal over 8080 symmetry orbits (same census); cross object type", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 (holdout n = 9..12; " + FRONT + ")",
  novelty="Not found by us", seqs=[("I|0-12,010|all", 4)], hyp=NPAIR,
  nd="Sequence not in OEIS (local + web term search). Av(1-23) is Bell-counted (Claesson 2001) and so are several inversion-sequence classes, so a Bell-type bijection restricted by a consecutive pattern is the likely mechanism; no source found.",
  tags=["S3-X4"], notes="",
  jobs=["I 11 0-12 010", "P 11 1-23 231"], checks=[("eq", "I|0-12,010|all", "P|1-23,231|all", 0, 0)])

E(tag="X8", status="survivor", kind="equality",
  statement="Set partitions written as restricted growth words with no three consecutive strictly decreasing letters are as numerous as inversion sequences that avoid the pattern 011 and also have no three consecutive strictly decreasing letters.",
  formal=PW + "Claim: |R_n(210)| = |I_n(0-1-1, 210)| for all n, with 210 the consecutive pattern on both sides and 0-1-1 classical. Both: 1,2,5,15,51,192,789,3504,16689,84717,455985,2591109 (n=1..12).",
  source="cluster_equal over 8080 symmetry orbits (same census); cross object type", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 (holdout n = 9..12; " + FRONT + ")",
  novelty="Not found by us", seqs=[("R|210|all", 4)], hyp=NPAIR,
  nd="Sequence not in OEIS (local + web term search). I_n(011) is in bijection with set partitions via arc diagrams (e_i = predecessor of i in its block), so both sides are set partitions; the claim is that 'no consecutive 210 in the predecessor word' and 'no consecutive 210 in the RGF' cut out equally many partitions. No source found (arXiv: set partitions + consecutive/vincular patterns).",
  tags=["S3-X8", "S3-xIR"], notes="",
  jobs=["R 12 210", "I 11 0-1-1 210"], checks=[("eq", "I|0-1-1,210|all", "R|210|all", 0, 0)])

E(tag="X5", status="survivor", kind="equality",
  statement="Three further coincidences between inversion sequences avoiding 011 plus one more pattern and set partitions (restricted growth words) avoiding consecutive or vincular patterns.",
  formal=PW + "Claims for all n: (a) |I_n(0-1-1, 021)| = |R_n(101, 201)| = 1,2,5,14,44,153,582,2399,10633,50352,253380,1348745; (b) |I_n(0-1-1, 120)| = |R_n(100, 201)| = 1,2,5,14,44,152,572,2325,10142,47219,233540,1221985; (c) |I_n(0-1-1, 21-0)| = |R_n(2-01)| = |R_n(2-10)| = 1,2,5,15,51,190,762,3256,14718,69996,348689,1812810 (n=1..12; three-letter patterns without dashes are consecutive).",
  source="cluster_equal over 8080 symmetry orbits (same census)", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 for all three (holdout n = 9..12; " + FRONT + ")",
  novelty="Not found by us", seqs=[("R|101,201|all", 4), ("R|100,201|all", 4), ("R|2-01|all", 4)], hyp=NPAIR,
  nd="None of the three sequences is in the OEIS snapshot or found by web term search; arXiv queries (inversion sequences + set partitions + 011; RGF + consecutive patterns; set partitions + vincular) found Yan-Lin 1912.03674 (pairs of classical patterns) but not these mixed pairs.",
  tags=["S3-X5", "S3-xIR"], notes="Family with the 210 entry; R_n(2-01) = R_n(2-10) is a within-type Wilf-type equality not explained by symmetry (RGFs have none).",
  jobs=["I 11 0-1-1 021", "R 12 101 201", "I 11 0-1-1 120", "R 12 100 201", "I 11 0-1-1 21-0", "R 12 2-01", "R 12 2-10"],
  checks=[("eq", "I|0-1-1,021|all", "R|101,201|all", 0, 0), ("eq", "I|0-1-1,120|all", "R|100,201|all", 0, 0), ("eq", "I|0-1-1,21-0|all", "R|2-01|all", 0, 0), ("eq", "R|2-10|all", "R|2-01|all", 0, 0)])

E(tag="X9", status="survivor", kind="equality",
  statement="Inversion sequences avoiding 021 and the vincular pattern 10-2 are counted by the same numbers as permutations avoiding the four patterns 1342, 2341, 1423 and 4123.",
  formal=PW + PP + "Claim: |I_n(0-2-1, 10-2)| = |Av_n(1-3-4-2, 2-3-4-1, 1-4-2-3, 4-1-2-3)| for all n. Both: 1,2,6,20,67,223,742,2484,8399,28731,99451,348127 (n=1..12). (The permutation class is {sigma : sigma and sigma^-1 avoid 1342 and 2341}.)",
  source="cluster_equal over 8080 symmetry orbits (same census); the permutation side came from the filter 'sigma and sigma^-1 avoid S'", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 (holdout n = 9..12; " + FRONT + ")",
  novelty="Not found by us", seqs=[("I|0-2-1,10-2|all", 4)], hyp=NPAIR,
  nd="Sequence not in OEIS (local + web term search). I_n(021) is Schroeder-counted like Av(1342,2341)-type classes (Corteel et al.; Kremer), so a common generating tree is plausible; quadruples of length-4 patterns are covered by automatic methods (PermPAL / Combinatorial Exploration) which we could not query.",
  tags=["S3-X9"], notes="provable in principle by Combinatorial Exploration if both classes have finite specifications (very likely for the permutation class; unknown to us for the inversion sequences).",
  jobs=["I 11 0-2-1 10-2", "P 11 1-3-4-2 2-3-4-1 1-4-2-3 4-1-2-3"], checks=[("eq", "I|0-2-1,10-2|all", "P|1-3-4-2,2-3-4-1,1-4-2-3,4-1-2-3|all", 0, 0)])

E(tag="X10", status="survivor", kind="equality",
  statement="Inversion sequences avoiding the vincular patterns 0-12 and 01-2 are as numerous as ascent sequences avoiding 0-21 and 10-2.",
  formal=PW + "Claim: |I_n(0-12, 01-2)| = |A_n(0-21, 10-2)| for all n. Both: 1,2,5,13,34,90,243,672,1906,5544,16526,50441 (n=1..12). (A_n(0-21,10-2) = R_n(0-21,10-2) as sets.)",
  source="cluster_equal over 8080 symmetry orbits (same census)", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 (holdout n = 9..12; " + FRONT + ")",
  novelty="Not found by us", seqs=[("I|0-12,01-2|all", 4)], hyp=NPAIR,
  nd="Sequence not in OEIS (local + web term search); arXiv queries on ascent + inversion sequences with vincular pairs found nothing matching.",
  tags=["S3-X10", "S3-xIA"], notes="Growth about 3.05^n; no recurrence found by recur.cfinite / precursive on 12 terms.",
  jobs=["I 12 0-12 01-2", "A 12 0-21 10-2"], checks=[("eq", "I|0-12,01-2|all", "A|0-21,10-2|all", 0, 0)])

E(tag="X11", status="survivor", kind="equality",
  statement="Three families of words - inversion sequences, ascent sequences and set-partition words - each restricted by a different pair of small vincular patterns, have the same counts.",
  formal=PW + "Claim: |I_n(0-11, 01-2)| = |A_n(0-11, 10-2)| = |R_n(0-21, 00-1)| for all n. All: 1,2,4,9,21,52,136,376,1096,3359,10790,36216 (n=1..12). (A_n(0-11,10-2) = R_n(0-11,10-2) as sets.)",
  source="cluster_equal over 8080 symmetry orbits (same census)", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 (holdout n = 9..12; " + FRONT + ")",
  novelty="Not found by us", seqs=[("I|0-11,01-2|all", 4)], hyp=NPAIR,
  nd="Sequence not in OEIS (local + web term search); no arXiv source found.",
  tags=["S3-X11", "S3-xIA", "S3-xIR"], notes="",
  jobs=["I 12 0-11 01-2", "A 12 0-11 10-2", "R 12 0-21 00-1"], checks=[("eq", "I|0-11,01-2|all", "A|0-11,10-2|all", 0, 0), ("eq", "R|0-21,00-1|all", "A|0-11,10-2|all", 0, 0)])

E(tag="schroder-der", status="survivor", kind="equality",
  statement="Among the permutations avoiding 4321 and 3421 (a family counted by the large Schroeder numbers), those with no fixed point are counted by an old OEIS sequence called 'generalized Fibonacci numbers', defined with no reference to permutations.",
  formal=PP + "Claim: for n >= 2, #{sigma in Av_n(4-3-2-1, 3-4-2-1) : sigma(i) != i for all i} = A006603(n-2), where A006603 = 1,2,7,26,107,468,2141,10124,49101,242934,1221427,... Computed: 0,1,2,7,26,107,468,2141,10124,49101,242934,1221427 for n=1..12.",
  source="OEIS prescreen of 4274 distinct census sequences; filter 'derangements' on pairs of classical length-4 patterns", discovery_range="n = 1..10",
  truth="Tested to N", truth_detail="n <= 12 (holdout n = 11,12; compute frontier: class has 5.3M members at n=12)",
  novelty="Not found by us", seqs=[("P|3-4-2-1,4-3-2-1|der", 4)], hyp=NOEIS,
  nd="OEIS A006603 entry text has no occurrence of 'avoid', 'pattern' or 'derangement' (oeis.mentions). arXiv: derangements + pattern-avoiding + Schroeder / fixed points + 4321: nothing found.",
  tags=["S3-schroder-der"], notes="Equivalent tested form: with S(x) = 1+2x+6x^2+22x^3+.. the large Schroeder g.f., the derangement g.f. is x^2 S/(1 - x^2 S), i.e. a(n) = S(n) + sum_{k<=n-2} a(k) S(n-2-k) (checked on all 11 terms): derangements look like sequences of blocks each counted by x^2*S, which asks for a structural proof. Not symmetric to the other Schroeder pairs: the filter is only invariant under inverse and reverse-complement. provable in principle if the fixed-point statistic is tracked through Kremer's generating tree; not attempted.",
  jobs=["P 11 3-4-2-1 4-3-2-1"], checks=[("ref", "P|3-4-2-1,4-3-2-1|der", "A006603", 1)])

E(tag="A207081", status="survivor", kind="equality",
  statement="Inversion sequences avoiding 011 and the vincular pattern 12-0, and set partitions avoiding 1-00 and 2-01, are both counted by the coefficients of the series sum_n x^n (1+(1+x))(1+(1+x)^2)...(1+(1+x)^n), an OEIS entry with no combinatorial interpretation attached.",
  formal=PW + "Claim: |I_n(0-1-1, 12-0)| = |R_n(1-00, 2-01)| = |R_n(100, 2-01)| = |R_n(110, 2-01)| = A207081(n-1) for n >= 1, where A207081 has g.f. Sum_{k>=0} x^k Prod_{j=1..k} (1 + (1+x)^j) = 1,2,5,14,44,151,560,2221,9353,41575,194148,948716,4834965,...",
  source="OEIS prescreen of 4274 distinct census sequences + cluster_equal", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 for I, n <= 13 for the three RGF classes (holdout n = 9..13; frontier)",
  novelty="Not found by us", seqs=[("R|1-00,2-01|all", 4)], hyp=NOEIS,
  nd="OEIS A207081 entry mentions none of: avoid, ascent/inversion sequence, restricted growth, set partition, vincular (oeis.mentions). arXiv: RGF + vincular + generating function; inversion sequences + 011 + vincular: nothing matching.",
  tags=["S3-A207081", "S3-xIR"], notes="The product form suggests a generating tree with one label (number of blocks k, each new block contributing a factor 1+(1+x)^k); a proof along these lines looks feasible but was not completed. If done it becomes a lemma for the RGF side; the inversion-sequence side would still need the 011 <-> arc-diagram bijection.",
  jobs=["I 11 0-1-1 12-0", "R 13 1-00 2-01", "R 13 100 2-01", "R 13 110 2-01"],
  checks=[("ref", "R|1-00,2-01|all", "A207081", 0), ("eq", "I|0-1-1,12-0|all", "R|1-00,2-01|all", 0, 0), ("eq", "R|100,2-01|all", "R|1-00,2-01|all", 0, 0), ("eq", "R|110,2-01|all", "R|1-00,2-01|all", 0, 0)])

# ------------------------------------------------------------------ weak
E(tag="uddu", status="weak", kind="equality",
  statement="Permutations with no decreasing triple and no three consecutive entries in the order low-high-middle are counted by the Dyck paths that never contain up-down-down-up.",
  formal=PP + "Claim: |Av_n(3-2-1, 132)| (132 consecutive) = A135307(n) = number of Dyck paths of semilength n with no factor UDDU: 1,2,4,9,23,63,178,514,1515,4545,13827,42540,132124,413741 (n=1..14).",
  source="OEIS prescreen of 4274 distinct census sequences", discovery_range="n = 1..10", truth="Tested to N", truth_detail="n <= 14 (holdout n = 11..14)",
  novelty="Not found by us", seqs=[("P|132,3-2-1|all", 4)], hyp=NOEIS,
  nd="A135307 entry does not mention avoid/pattern (oeis.mentions). No arXiv hit for the mixed class.", tags=["S3-uddu"],
  drop="low surprise: 321-avoiders biject with Dyck paths and consecutive patterns usually become path factors; a specialist would expect a short bijection (not written down by us)",
  notes="By reversal the same count holds for Av(1-2-3, consecutive 231).", jobs=["P 13 132 3-2-1"], checks=[("ref", "P|132,3-2-1|all", "A135307", 1)])

E(tag="A0-21", status="weak", kind="equality",
  statement="Ascent sequences avoiding the vincular pattern 0-21 (a letter, later an adjacent descent that stays above it) are counted by the antidiagonal sums of the nexus numbers.",
  formal=PW + "Claim: |A_n(0-21)| equals the n-th term (first term at n=1) of OEIS A047970 (antidiagonal sums of the nexus-number array A047969): 1,2,5,14,43,144,523,2048,8597,38486,182905,919146 (n=1..12). Also = |I_n(0-1-1, 1-0-0)|.",
  source="OEIS prescreen + cluster_equal", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12 (holdout 9..12; frontier)",
  novelty="Not found by us", seqs=[("A|0-21|all", 4)], hyp=NOEIS,
  nd="A047970 entry mentions inversion sequences (Martinez-Savage, Yan-Lin, Lin-Yan vincular) and cyclic-permutation vincular avoidance (Li) but not ascent sequences (oeis.mentions).", tags=["S3-A021v"],
  drop="the inversion-sequence side is in the OEIS entry; only the ascent-sequence class is unlisted, and A047970 already has several avoidance interpretations: little surprise",
  notes="", jobs=["A 12 0-21"], checks=[("ref", "A|0-21|all", "A047970", 0)])

E(tag="A21-0", status="weak", kind="equality",
  statement="Ascent sequences in which no descent is later followed by a letter below its bottom are counted by the Bell numbers, although they are not the set-partition words.",
  formal=PW + "Claim: |A_n(21-0)| = Bell(n) = 1,2,5,15,52,203,877,4140,21147,115975,678570,4213597 (n=1..12). The class is not R_n (e.g. the RGF 0,1,2,1,0 contains 21-0).",
  source="OEIS prescreen", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12 (holdout 9..12; frontier)",
  novelty="Not found by us", seqs=[("A|21-0|all", 4)], hyp=NOEIS,
  nd="A000110 entry text does not contain 'ascent sequence' (oeis.mentions; it does list vincular permutation classes and inversion sequences). arXiv 'ascent sequences' + 'vincular patterns' returned only Lin-Fu 2003.11813.", tags=["S3-A21-0", "S3-xIA"],
  drop="Bell numbers count dozens of vincular classes; under the standard ascent-sequence <-> Fishburn-permutation bijections this is probably Claesson's 1-23 / 1-32 result in disguise: low surprise, no proof written",
  notes="", jobs=["A 12 21-0"], checks=[("ref", "A|21-0|all", "A000110", 1)])

E(tag="A02-1", status="weak", kind="equality",
  statement="Ascent sequences avoiding the vincular pattern 02-1 are as numerous as those avoiding the classical pattern 210 (both counted by set partitions without 3-crossings), although the two sets differ.",
  formal=PW + "Claim: |A_n(02-1)| = |A_n(2-1-0)| = A108304(n) = 1,2,5,15,52,202,859,3930,19095,97566,520257,2877834 (n=1..12). Also = |I_n(01-1, 2-0-1)| for n <= 10.",
  source="cluster_equal + OEIS prescreen", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12 (holdout 9..12; frontier)",
  novelty="Not found by us", seqs=[("A|02-1|all", 4)], hyp=NPAIR,
  nd="A108304 lists 210-avoiding ascent sequences (Duncan-Steingrimsson 1109.3641; see also Lin 1706.07213, Conway et al. 2111.01279) and vincular inversion sequences (Lin-Yan); the vincular ascent class 02-1 is not mentioned.", tags=["S3-A02-1", "S3-xIA"],
  drop="one side is a known theorem; the other is a vincular sibling for which no source was found, but the literature on A108304 is large and not read in full",
  notes="", jobs=["A 12 02-1", "A 12 2-1-0"], checks=[("eq", "A|02-1|all", "A|2-1-0|all", 0, 0), ("ref", "A|02-1|all", "A108304", 1)])

E(tag="A005425", status="weak", kind="equality",
  statement="Ascent sequences avoiding both vincular patterns 12-0 and 21-0, inversion sequences avoiding 0-12 and 0-21, and set partitions avoiding 100 all follow a(n) = 2a(n-1) + (n-1)a(n-2).",
  formal=PW + "Claim: |A_n(12-0, 21-0)| = |I_n(0-12, 0-21)| = |R_n(1-0-0)| = A005425(n) (a(0)=1,a(1)=2,a(n)=2a(n-1)+(n-1)a(n-2)): 1,2,5,14,43,142,499,1850,7193,29186,123109,538078 for n=1..12.",
  source="cluster_equal + OEIS prescreen", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12 (R to 13) (holdout 9..12; frontier)",
  novelty="Not found by us", seqs=[("A|12-0,21-0|all", 4)], hyp=NPAIR,
  nd="A005425 entry mentions only '12-3 and 214-3'-avoiding permutations. RGFs avoiding 100 (= partitions with a classical pattern of Sagan / Jelinek-Mansour type) are very likely in that literature with this recurrence; not located.", tags=["S3-A12-0_21-0"],
  drop="P-recursive of order 2 with an obvious 'insert a singleton or a pair' reading; the RGF side is probably classical (Sagan; Jelinek-Mansour) though we did not find the exact statement",
  notes="", jobs=["A 12 12-0 21-0", "I 12 0-12 0-21", "R 13 1-0-0"], checks=[("ref", "R|1-0-0|all", "A005425", 0), ("eq", "A|12-0,21-0|all", "R|1-0-0|all", 0, 0), ("eq", "I|0-12,0-21|all", "R|1-0-0|all", 0, 0)])

E(tag="der3412", status="weak", kind="equality",
  statement="Derangements avoiding 3412 and 4321 are counted by a three-term linear recurrence a(n) = 3a(n-1) + a(n-2) - a(n-3).",
  formal=PP + "Claim: for n >= 2, #{derangements in Av_n(3-4-1-2, 4-3-2-1)} = A030186(n-2) (a(0)=1,a(1)=2,a(2)=7, a(n)=3a(n-1)+a(n-2)-a(n-3)): 0,1,2,7,22,71,228,733,2356,7573,24342,78243 for n=1..12.",
  source="OEIS prescreen; filter 'derangements' on pairs of classical length-4 patterns", discovery_range="n = 1..10", truth="Tested to N", truth_detail="n <= 12 (holdout 11,12)",
  novelty="Not found by us", seqs=[("P|3-4-1-2,4-3-2-1|der", 4)], hyp=NOEIS,
  nd="A030186 entry (matchings of the 2 x n grid) does not mention avoid/pattern/derangement.", tags=["S3-der3412"],
  drop="C-finite: Av(3412,4321) has a rational generating function (finite transition matrix, Kremer-Shiu 2003), so the fixed-point refinement is expected to be provable by a transfer-matrix computation",
  notes="provable in principle by transfer matrix once a regular encoding tracking fixed points is written.", jobs=["P 12 3-4-1-2 4-3-2-1"], checks=[("ref", "P|3-4-1-2,4-3-2-1|der", "A030186", 1)])

E(tag="sqinvol", status="weak", kind="structure",
  statement="In the involution-counted class Av(23-1, 32-1), a permutation whose square is again in the class seems always to be its own inverse.",
  formal=PP + "Claim: for all n, {sigma in Av_n(23-1,32-1) : sigma^2 in Av_n(23-1,32-1)} = {involutions in Av_n(23-1,32-1)}, of size Fibonacci F(n+1) = 1,2,3,5,8,...; the same count holds for 'all powers in the class'. Same statement tested for 23 further classes containing 2-3-1 or its vincular forms (list in scan_rel.py output, n <= 10).",
  source="scan_rel.py (sq == invol) over 1020 permutation classes", discovery_range="n = 1..10", truth="Tested to N", truth_detail="n <= 16 for Av(23-1,32-1); n <= 10 for the 23 siblings",
  novelty="Not found by us", seqs=[("P|23-1,32-1|sq", 4)], hyp=NREL,
  nd="Bona-Smith (arXiv 1901.00026) and Burcroff-Defant treat squares/powers for classical patterns; no vincular statement found. No dedicated search beyond the cyclic/vincular queries.", tags=["S3-cycinv"],
  drop="little surprise (Fibonacci, involutions of a block-structured class) and only ~40 bits; a direct proof from the block structure should be short",
  notes="", jobs=["P 14 23-1 32-1"], checks=[("eq", "P|23-1,32-1|sq", "P|23-1,32-1|invol", 0, 0), ("eq", "P|23-1,32-1|pow", "P|23-1,32-1|invol", 0, 0)])

E(tag="pow23", status="weak", kind="closed_form",
  statement="Ascent sequences avoiding the vincular pattern 0-21 and the classical pattern 110 number exactly 2^(n-2) + 3^(n-2).",
  formal=PW + "Claim: |A_n(0-21, 1-1-0)| = 2^(n-2) + 3^(n-2) for n >= 2: 2,5,13,35,97,275,793,2315,6817,20195,60073 for n=2..12. Same for A_n(0-21, 10-0).",
  source="OEIS prescreen (A007689) + recur.cfinite", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12 (holdout 9..12)",
  novelty="Not found by us", seqs=[("A|0-21,1-1-0|all", 4)], hyp=NOEIS, fitted=2,
  nd="A007689 (2^n+3^n) not checked for ascent-sequence comments beyond the prescreen; pairs of classical patterns in ascent sequences are tabulated by Baxter-Pudwell, this mixed pair presumably not.", tags=["S3-pow23"],
  drop="C-finite of order 2 with two fitted roots: the class must have a rigid structure; expected to be a short structural lemma, not pursued",
  notes="provable in principle by a finite generating tree if one exists (class is small and regular-looking). The inversion-sequence look-alike I_n(01-1,1-0-2) agrees for n<=8 and then fails (see killed entry).", jobs=["A 12 0-21 1-1-0"], checks=[("pow23", "A|0-21,1-1-0|all")])

E(tag="A121690", status="weak", kind="equality",
  statement="Ascent sequences avoiding 0-00 and 1-01, and inversion sequences avoiding 011 and 0-12, are counted by the series sum_k x^k (1+x)^(k(k+1)/2).",
  formal=PW + "Claim: |A_n(0-00, 1-01)| = |I_n(0-1-1, 0-12)| = A121690(n) (g.f. Sum_k x^k (1+x)^(k(k+1)/2)): 1,2,4,10,27,81,262,910,3363,13150,54135,233671 for n=1..12.",
  source="OEIS prescreen + cluster_equal", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12 (holdout 9..12; frontier)",
  novelty="Not found by us", seqs=[("A|0-00,1-01|all", 4)], hyp=NOEIS,
  nd="A121690 entry lists a bivincular permutation class (Bean-Claesson-Ulfarsson 1512.03226) but no ascent / inversion sequences.", tags=["S3-A121690"],
  drop="binomial-product g.f. has a transparent reading (k = number of maxima, choose which earlier slots repeat); sibling of the known A098569 = A_n(1-01) result; low surprise",
  notes="", jobs=["A 12 0-00 1-01", "I 12 0-1-1 0-12"], checks=[("ref", "A|0-00,1-01|all", "A121690", 1), ("eq", "I|0-1-1,0-12|all", "A|0-00,1-01|all", 0, 0)])

# ------------------------------------------------------------------ lemmas
E(tag="riordan", status="lemma", kind="equality", truth="Proven", proof="riordan",
  statement="In the Motzkin-counted class Av(23-1, 3-2-1) the permutations without fixed points are counted by the Riordan numbers.",
  formal=PP + "Claim: with A(x) = sum |Av_n(23-1, 3-2-1)| x^n (n >= 0), the derangements in the class have g.f. D(x) = A(x)/(1 + x A(x)); since A = Motzkin g.f. (tested n <= 15; Claesson-type result), D = Riordan numbers A005043: 0,1,1,3,6,15,36,91,232,603,... Likewise 'exactly one fixed point' = A187306 and 'total fixed points' = A002026.",
  source="OEIS prescreen on the derangement / one-fixed-point / total-fixed-point filters", discovery_range="n = 1..10",
  truth_detail="proof in areas/patterns/proofs/<id>.md (relative to the Motzkin count of the class, itself tested to n=15)", novelty="Not found by us",
  seqs=[("P|23-1,3-2-1|der", 4)], hyp=NOEIS,
  nd="A005043 lists other 321-avoiding interpretations (Callan) but not this class; the argument is two lines.", tags=["S3-riordan"],
  drop="two-line argument: fixed points of 321-avoiders are size-1 sum components and the class is closed under direct sums and summands")

E(tag="frobschur", status="lemma", kind="equality", truth="Proven", proof="frobschur",
  statement="The number of permutations whose square avoids both 231 and 321 equals a sum of coefficients of power-sum symmetric functions in the Schur basis.",
  formal=PP + "Claim: #{sigma in S_n : sigma^2 in Av_n(2-3-1, 3-2-1)} = A317553(n) = sum over compositions y of n of sum_lambda chi^lambda(y): 1,2,5,14,39,122,387,1328,4675,17414 (n=1..10).",
  source="OEIS prescreen on the 'square avoids S' census (63 pattern sets, all permutations up to n=10)", discovery_range="n = 1..9",
  truth_detail="proof in areas/patterns/proofs/<id>.md; also checked numerically for n <= 10", novelty="Not found by us",
  seqs=[("Q|2-3-1,3-2-1|sq2", 4)], hyp=NOEIS,
  nd="A317553 entry is purely symmetric-function; the link is the Frobenius-Schur count of square roots.", tags=["S3-frobschur"],
  drop="Av(231,321) contains exactly one permutation of each 'composition' cycle shape, and the number of square roots of g in S_n is sum_lambda chi^lambda(g) (Frobenius-Schur): definition restated")

E(tag="totdes", status="lemma", kind="equality", truth="Proven", proof="totdes",
  statement="In the class Av(23-1, 32-1) the total number of descents over all permutations of size n equals the total number of 2-cycles over all involutions of size n.",
  formal=PP + "Claim: sum over sigma in Av_n(23-1,32-1) of des(sigma) = A162970(n) (number of 2-cycles in all involutions of [n]) = 0,1,3,12,40,150,546,2128,...; and |Av_n(23-1,32-1)| = I(n).",
  source="OEIS prescreen on the 'total descents' filter", discovery_range="n = 1..10",
  truth_detail="proof in areas/patterns/proofs/<id>.md; checked n <= 15", novelty="Known",
  seqs=[("P|23-1,32-1|totdes", 4)], hyp=NOEIS,
  nd="The count |Av(23-1,32-1)| = involution numbers is Claesson 2001 (Generalized pattern avoidance, Prop. on two dashed patterns; A000085 comment lists the consecutive analogue); the descent refinement is immediate from his block decomposition.", tags=["S3-totdes"],
  drop="block decomposition [m] / [x,m] gives an explicit bijection with involutions sending descents to 2-cycles")

E(tag="AeqR", status="lemma", kind="structure", truth="Proven", proof="AeqR",
  statement="Whenever ascent sequences and set-partition words avoiding the same patterns have equal counts, the two sets are literally the same set.",
  formal=PW + "Claim: R_n(S) is a subset of A_n(S) for every pattern set S (max <= asc for words starting at 0 with RGF growth), hence |A_n(S)| = |R_n(S)| iff A_n(S) = R_n(S). Observed for 556 of the 1378 pattern sets S (singles and pairs of length-3 vincular patterns) on the computed range.",
  source="cluster_equal: 556 equalities A|S = R|S with identical S", discovery_range="n = 1..8",
  truth_detail="proof in areas/patterns/proofs/<id>.md (the implication); the 556 instances themselves are tested to n=10..11", novelty="Known",
  seqs=[("A|10-2|all", 4)], hyp=NPAIR,
  nd="Standard: Duncan-Steingrimsson (arXiv 1109.3641) note that ascent sequences avoiding 101 or 201-type patterns are RGFs.", tags=[],
  drop="definition restated: 556 census equalities collapse to set identities, logged once as a family")

# ------------------------------------------------------------------ known
E(tag="lyndon", status="known", kind="equality", truth="Proven", proof="lyndon",
  statement="Cyclic permutations avoiding 321 and the vincular pattern 1-32 are counted by binary Lyndon words (irreducible polynomials over GF(2)).",
  formal=PP + "Claim: for n >= 3, #{n-cycles in Av_n(1-32, 3-2-1)} = A001037(n) = (1/n) sum_{d|n} mu(d) 2^(n/d): 2,3,6,9,18,30,56,99,186,335,630,1161,2182,4080 for n=3..16.",
  source="OEIS prescreen on the 'n-cycles' filter", discovery_range="n = 1..10",
  truth_detail="reduction proved in areas/patterns/proofs/<id>.md; the count of one-descent cycles is Gessel-Reutenauer; checked n <= 16", novelty="Known",
  seqs=[("P|1-32,3-2-1|cyc", 4)], hyp=NOEIS,
  nd="Classical parametric family: n-cycles with a prescribed descent set (Gessel-Reutenauer 1993, Thm 6.1; Archer-Elizalde, Cyclic permutations realized by signed shifts, 2014: n-cycles with one descent <-> binary Lyndon words). The class is {identity} + {one-descent permutations whose second run contains 1}, and every one-descent n-cycle has that form.", tags=["S3-lyndon"],
  drop="instance of the Gessel-Reutenauer family after a short reduction")

E(tag="lyndon2", status="known", kind="equality",
  statement="Cyclic permutations avoiding 321 and 2413 are also counted by binary Lyndon words.",
  formal=PP + "Claim: for n >= 3, #{n-cycles in Av_n(3-2-1, 2-4-1-3)} = A001037(n). Tested reduction: every n-cycle in the class also avoids 2143, i.e. its inverse has at most one descent.",
  source="cluster_equal (same sequence as the previous entry) on pairs with a length-4 pattern", discovery_range="n = 1..10",
  truth="Tested to N", truth_detail="n <= 11, including the reduction 'n-cycles of Av(321,2413) = n-cycles of Av(321,2413,2143)'", novelty="Known",
  seqs=[("P|3-2-1,2-4-1-3|cyc", 4)], hyp=NPAIR,
  nd="Same Gessel-Reutenauer family: Av(321,2143,2413) = permutations whose inverse has at most one descent, and inversion preserves cycle type. The reduction (sum-indecomposable members avoid 2143) was only tested, not proved.", tags=["S3-lyndon"],
  drop="instance of the Gessel-Reutenauer / Archer-Elizalde one-descent cycle count")

E(tag="cal-cyc", status="known", kind="equality",
  statement="Calibration: the numbers of cyclic permutations avoiding 123, 132, 231 or 321 come out as the OEIS says.",
  formal=PP + "#{n-cycles in Av_n(p)} for p = 1-2-3, 1-3-2, 2-3-1, 3-2-1 equal A309504, A309505, A309506, A309508 respectively (e.g. 123: 1,1,2,4,10,24,68,188,586,1722,5492).",
  source="generator calibration; OEIS prescreen", discovery_range="n = 1..10", truth="Tested to N", truth_detail="n <= 11", novelty="Known",
  seqs=[("P|1-2-3|cyc", 4)], hyp=1,
  nd="OEIS A309504-A309508 are defined as exactly these counts (Archer-Elizalde; Bona-Cory); no formula is known for them.", tags=[],
  drop="literal OEIS entries; used as calibration of the cycle filter")

E(tag="cal-der", status="known", kind="equality",
  statement="Calibration: 132-avoiding derangements are counted by the Fine numbers, and 123- and 231-avoiding derangements match their OEIS entries.",
  formal=PP + "#{derangements in Av_n(1-3-2)} = Fine(n) A000957 (0,1,2,6,18,57,186,...); Av_n(1-2-3): A318232; Av_n(2-3-1): A258041; separable derangements (Av(2413,3142)): A393394.",
  source="generator calibration; OEIS prescreen", discovery_range="n = 1..10", truth="Tested to N", truth_detail="n <= 11", novelty="Known",
  seqs=[("P|1-3-2|der", 4)], hyp=1,
  nd="Robertson-Saracino-Zeilberger, Refined restricted permutations (2002); OEIS A318232, A258041, A393394 are defined by these classes.", tags=["S3-fine"],
  drop="known theorems / literal OEIS entries; calibration of the fixed-point filters")

E(tag="cal-sq", status="known", kind="equality",
  statement="Calibration: permutations that avoid a length-3 pattern together with their squares (or all their powers) reproduce the published counts.",
  formal=PP + "#{sigma : sigma, sigma^2 in Av_n(1-3-2)} = A322779; same for 3-2-1: A326761; all powers avoid 132: A326762; all powers avoid 321: A326760; sigma, sigma^2 in Av_n(2-3-1): 1,2,4,9,19,41,87,186,396,845 = A122584 (rational g.f.).",
  source="generator calibration; OEIS prescreen", discovery_range="n = 1..10", truth="Tested to N", truth_detail="n <= 11", novelty="Known",
  seqs=[("P|1-3-2|sq", 4)], hyp=1,
  nd="Bona-Smith, Pattern avoidance in permutations and their squares (arXiv 1901.00026; cited in A122584, A034943); Burcroff-Defant for powers; OEIS A322779, A326760-2 literal.", tags=["S3-sq231"],
  drop="known results; calibration of the square / power filters")

E(tag="cal-totfix", status="known", kind="equality", truth="Proven", proof="totfix",
  statement="On average a 321-avoiding permutation has exactly one fixed point (and so does a 132-avoiding one): the total number of fixed points is the Catalan number.",
  formal=PP + "sum over sigma in Av_n(3-2-1) of fix(sigma) = C_n = |Av_n(3-2-1)|; same for Av_n(1-3-2).",
  source="scan_rel.py (totfix == all)", discovery_range="n = 1..10",
  truth_detail="321 case proved in areas/patterns/proofs/<id>.md (x*C^2 = C - 1); 132 case by the Robertson-Saracino-Zeilberger equidistribution; checked n <= 11", novelty="Known",
  seqs=[("P|3-2-1|totfix", 4)], hyp=NREL,
  nd="Robertson-Saracino-Zeilberger 2002; Elizalde, Fixed points and excedances in restricted permutations (2003): fixed points of 321-avoiders correspond to hills of Dyck paths, whose total number is C_n.", tags=[],
  drop="known; kept because the non-sum-closed class in the survivor entry shows the same average without this argument applying")

E(tag="A098569", status="known", kind="equality",
  statement="Ascent sequences avoiding the vincular pattern 1-01 (and, separately, 12-0), set partitions avoiding 1-01, and inversion sequences avoiding 011 and 0-21 are all counted by OEIS A098569.",
  formal=PW + "|A_n(1-01)| = |A_n(12-0)| = |R_n(1-01)| = |I_n(0-1-1, 0-21)| = A098569(n): 1,2,5,14,43,143,510,1936,7775,32869,145665,674338 (n=1..12).",
  source="cluster_equal + OEIS prescreen", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12", novelty="Known",
  seqs=[("A|1-01|all", 4)], hyp=NOEIS,
  nd="A098569 comments describe exactly such ascent sequences (d(k) in [0,d(k-1)] or one more than the current maximum) and cite Lin-Yan 'Vincular patterns in inversion sequences'; Lin-Fu arXiv 2003.11813 treat 12-0 in inversion and ascent sequences.", tags=["S3-A101"],
  drop="in the OEIS entry and the cited papers")

# ------------------------------------------------------------------ killed
def K(tag, statement, formal, a, b, n, va, vb, extra=""):
    E(tag=tag, status="killed", kind="equality", truth="Refuted", statement=statement, formal=PW + PP + formal,
      source="cluster_equal on the discovery range n<=8 of the census (8080 orbits)", discovery_range="n = 1..8",
      truth_detail=f"agree for n <= {n-1}; at n = {n}: {a} = {va}, {b} = {vb}. " + extra,
      novelty="Not found by us", nd="no searches run: refuted first", seqs=[], hyp=NPAIR, tags=[],
      drop=f"counterexample at n = {n}")
K("k1", "Ascent sequences avoiding the vincular patterns 02-1 and 10-2 looked Catalan for eight terms.",
  "Hypothesis: |A_n(02-1, 10-2)| = C_n (Catalan).", "|A_n(02-1,10-2)|", "C_n", 9, 4861, 4862, "Later terms 16780, 58635 vs 16796, 58786.")
K("k2", "Ascent sequences avoiding the classical pattern 110 looked equinumerous with those avoiding the vincular 1-01 (OEIS A098569).",
  "Hypothesis: |A_n(1-1-0)| = |A_n(1-01)| = A098569(n).", "|A_n(1-1-0)|", "|A_n(1-01)|", 9, 7774, 7775)
K("k3", "Ascent sequences avoiding 1-02 and permutations that avoid 3-21 together with their inverse agree for nine sizes, then part.",
  "Hypothesis: |A_n(1-02)| = #{sigma in S_n : sigma and sigma^-1 avoid 3-21}.", "|A_n(1-02)|", "#{sigma, sigma^-1 avoid 3-21}", 10, 31722, 31725,
  "Both are 1,2,5,14,43,143,509,1921,7631 for n=1..9: a nine-term coincidence between unrelated objects, the longest false one in the census.")
K("k4", "Inversion sequences avoiding 011 and 201 (OEIS A279555) looked equinumerous with ascent sequences avoiding 02-1 and 201.",
  "Hypothesis: |I_n(0-1-1, 2-0-1)| = |A_n(02-1, 2-0-1)|.", "|I_n(0-1-1,2-0-1)|", "|A_n(02-1,2-0-1)|", 9, 13311, 13313)
K("k5", "Three classes of words (two of ascent sequences, one of inversion sequences) shared 1,2,4,9,22,58,164,494 and then split three ways.",
  "Hypothesis: |A_n(0-0-0, 1-1-0)| = |A_n(0-12)| = |I_n(01-2, 011)|.", "|A_n(0-0-0,1-1-0)|", "|A_n(0-12)| (and |I_n(01-2,011)| = 1575)", 9, 1576, 1577)
K("k6", "Inversion sequences avoiding 01-1 and 1-0-2 looked like 2^(n-2)+3^(n-2), the true count of a class of ascent sequences.",
  "Hypothesis: |I_n(01-1, 1-0-2)| = |A_n(0-21, 1-1-0)| = 2^(n-2) + 3^(n-2).", "|I_n(01-1,1-0-2)|", "2^7+3^7", 9, 2317, 2315)
K("k7", "Ascent sequences avoiding consecutive 021 and vincular 1-02 followed the recurrence a(n)=2a(n-1)+(n-1)a(n-2) for eight terms.",
  "Hypothesis: |A_n(021, 1-02)| = A005425(n).", "|A_n(021,1-02)|", "A005425(9)", 9, 7189, 7193)
K("k8", "Inversion sequences avoiding 0-11 and 021 and set partitions avoiding 021 (consecutive) and 210 shared eight terms.",
  "Hypothesis: |I_n(0-11, 0-2-1)| = |R_n(021, 2-1-0)|.", "|I_n(0-11,0-2-1)|", "|R_n(021,2-1-0)|", 9, 10071, 10072)

PROOFS = {
"riordan": """# Derangements in Av(23-1, 3-2-1) are Riordan-counted

Let K = Av(23-1, 3-2-1), A(x) = sum_{n>=0} |K_n| x^n.

1. If sigma avoids 321 and sigma(i) = i, then nothing before position i is larger than i (otherwise, by counting, something
   after i is smaller than i and we get a 321). So position i is a sum-component of size 1. Fixed points of a 321-avoider are
   exactly its components of size 1.
2. K is closed under direct sums and under taking sum-components: an occurrence of 23-1 uses an adjacent ascent a<b and a later
   entry below a. All three entries lie in one component (an entry of a later component is larger than everything before it,
   and an adjacent pair straddling two components cannot be followed by anything smaller than its first entry). The same is
   clear for 3-2-1.
3. Hence A = 1/(1 - I) with I the g.f. of indecomposable members (I contains x for the one-point permutation), and the
   derangements have g.f. D = 1/(1 - (I - x)) = 1/(1/A + x) = A/(1 + xA).
4. With A = M (Motzkin; computed for n <= 15, the class is one of Claesson's Motzkin classes) this is R = M/(1 + xM), the
   Riordan numbers (a Motzkin path is a sequence of level steps at height 0 separating Riordan paths: M = R/(1 - xR)).
   In the same way 'exactly one fixed point' has g.f. x D^2 and the total number of fixed points has g.f. x A^2.
""",
"frobschur": """# Squares avoiding 231 and 321, and A317553

Av_n(231, 321) consists of the direct sums c_{k_1} (+) ... (+) c_{k_r}, (k_1,...,k_r) a composition of n, where
c_k = k 1 2 ... (k-1) is a k-cycle (a permutation avoiding 231 and 321 is a direct sum of such blocks: after the first entry k,
the entries 1..k-1 must appear increasingly and before anything larger). So the class has exactly one permutation g_y for each
composition y of n, and g_y has cycle type y.

sigma^2 lies in the class iff sigma is a square root of some g_y. The number of square roots of g in a finite group is
sum_chi nu(chi) chi(g) (Frobenius-Schur), and every irreducible character of S_n has indicator 1. Therefore

  #{sigma : sigma^2 in Av_n(231,321)} = sum_{y composition of n} sum_{lambda} chi^lambda(y),

and sum_lambda chi^lambda(y) is the sum of the coefficients of the power sum p_y in the Schur basis. This is the definition of
A317553. Checked numerically for n <= 10: 1,2,5,14,39,122,387,1328,4675,17414.
""",
"totdes": """# Av(23-1, 32-1): involutions, and descents = 2-cycles

sigma avoids 23-1 and 32-1 iff for every adjacent pair (a,b) all later entries exceed min(a,b).
Read sigma from the left. Let m be the smallest unused value. If the next entry is not m, call it x; the entry after x must be
smaller than everything later, hence it is m (if it were larger than x, then x < m, impossible). So sigma is a concatenation of
blocks [m] or [x, m] with m the current minimum and x any other unused value, and conversely every such word is in the class.
Counting: a(n) = a(n-1) + (n-1) a(n-2), the involution numbers.

Bijection to involutions: block [m] -> fixed point m, block [x,m] -> 2-cycle (m x). Descents of sigma: inside a block [x,m]
there is one descent; between blocks the last entry of a block is a current minimum, followed by a larger entry. So
des(sigma) = number of 2-cycles of the involution, and the totals agree (A162970).
""",
"AeqR": """# R_n(S) is a subset of A_n(S)

Let w be an RGF: w_1 = 0 and w_i <= 1 + max(w_1..w_{i-1}). For each value v >= 1 occurring in w, its first occurrence is at
some position i > 1, and w_{i-1} <= max(w_1..w_{i-1}) = v - 1 < v, so (i-1, i) is an ascent. Different values give different
ascents, hence asc(w_1..w_i) >= max(w_1..w_i) for every i, and w_i <= 1 + max <= 1 + asc: w is an ascent sequence.
Pattern containment does not depend on the ambient family, so R_n(S) is a subset of A_n(S) for every pattern set S, and
|A_n(S)| = |R_n(S)| forces A_n(S) = R_n(S).
""",
"lyndon": """# n-cycles in Av(1-32, 3-2-1) are the n-cycles with one descent

Let sigma avoid 3-2-1 and 1-32, with a descent at i: t = sigma(i) > b = sigma(i+1). Avoiding 1-32 says no earlier entry is
below b, so every descent bottom is a left-to-right minimum. If there were two descents, at i < j, with bottoms b1 = sigma(i+1)
and b2 = sigma(j+1), then b2 < b1 (left-to-right minimum) and sigma(i) > b1, so sigma(i), b1, b2 is a 321. Hence sigma has at
most one descent, and if it has one, its second increasing run starts with the overall minimum 1. Conversely a permutation
with exactly one descent whose second run contains 1 avoids both patterns. So the class is
{identity} + {one-descent permutations with 1 in the second run}, 2^(n-1) permutations.

A one-descent permutation with 1 in its first run has sigma(1) = 1, a fixed point, so it is not an n-cycle (n >= 2). Hence the
n-cycles of the class are exactly the n-cycles with exactly one descent. Their number is the number of binary Lyndon words of
length n for n >= 3 (Gessel-Reutenauer 1993, counting cycles by descent set; Archer-Elizalde 2014 for the one-descent case).
Checked: 2,3,6,9,18,30,56,99,186,335,630,1161,2182,4080 for n = 3..16.
""",
"totfix": """# Total fixed points of 321-avoiders

A fixed point of a 321-avoiding permutation is a sum-component of size 1 (see the Riordan proof, step 1), and Av(321) is closed
under direct sums and components. With C = 1/(1 - I) the Catalan g.f., marking one size-1 component gives the g.f.
C * x * C = x C^2 = C - 1. So the total number of fixed points over Av_n(321) is C_n for n >= 1.
For Av(132) the fixed-point distribution is the same (Robertson-Saracino-Zeilberger 2002).
""",
}
