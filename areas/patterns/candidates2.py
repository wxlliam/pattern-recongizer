"""Second batch: Cayley permutations (appended after the first 40 entries)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.prior_art import oeis
from candidates import NOEIS
PC = ("A Cayley permutation of length n is a word w_1..w_n over {0,1,2,..} whose set of letters is exactly {0,..,m-1} for some m "
      "(equivalently an ordered set partition / ballot of [n]). A vincular pattern p_1p_2p_3 (a dash between two letters means they "
      "need not be adjacent; no dash means adjacent positions) occurs in w if there are i<j<k, respecting the adjacencies, with "
      "w_i,w_j,w_k in the same relative order (including equalities) as p_1,p_2,p_3. Patterns are written with letters 0,1,2: "
      "02-1 is the pattern usually written 13-2. Cay_n(S) = Cayley permutations of length n avoiding every pattern of S. ")
C = []
def E(**k): C.append(k)
def nm(a): return oeis.name(a)
E(tag="C2", status="survivor", kind="equality",
  statement="Ordered set partitions written as words (Cayley permutations) that avoid the two vincular patterns 13-2 and 2-13 are counted by the multi-directed animals on the triangular lattice, a family from statistical physics whose generating function is known not to satisfy any linear differential equation.",
  formal=PC + "Claim: |Cay_n(02-1, 1-02)| = A059715(n) for all n >= 1 (A059715: " + nm("A059715") + "): 1,3,11,44,184,790,3450,15242,67895,304267,1369761,6188002,28031111 for n=1..13.",
  source="OEIS prescreen of 4274 distinct census sequences; Cayley permutations, singles and pairs of length-3 vincular patterns (1378 sets, 714 orbits under reverse/complement)",
  discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 13 (holdout n = 9..13; compute frontier: 28 million objects at n=13); n <= 7 re-counted by an independent brute force in the check script",
  novelty="Not found by us", seqs=[("C|02-1,1-02|all", 4)], hyp=NOEIS,
  nd="OEIS A059715 entry contains none of: avoid, pattern, Cayley, ordered set partition, ballot (oeis.mentions); it cites Bousquet-Melou-Rechnitzer (animals / heaps of dimers) and Bultel-Giraudo 2014 (a Hopf algebra with this Hilbert series). arXiv: 'Cayley permutations' + vincular / heaps / pattern avoidance (Cerbai; Claesson-Cerbai-Ernst-Golab 2407.19583 treat classical patterns) and 'multi-directed animals' + pattern: nothing matching. Papers seen through abstracts only.",
  tags=["S3-C2", "S3-C"],
  notes="The pattern pair is closed under reverse-complement. For ordinary permutations the same pair gives 2^(n-1). A bijection with (connected) heaps of dimers is the natural thing to look for; if Bultel-Giraudo's basis is indexed by packed words this may be implicit there (not checked).",
  jobs=["C 11 02-1 1-02"], checks=[("ref", "C|02-1,1-02|all", "A059715", 0), ("brute", "C|02-1,1-02|all", ["02-1", "1-02"], 7)])
E(tag="C1", status="survivor", kind="equality",
  statement="Cayley permutations avoiding the single vincular pattern 13-2 are counted by walks in the quarter plane with a fixed set of steps that end on the vertical axis.",
  formal=PC + "Claim: |Cay_n(02-1)| = A151498(n) for n >= 1, with A151498(0)=1 (A151498: " + nm("A151498") + "): 1,3,12,57,301,1707,10191,63244,404503,2650293,17709684,120288313 for n=1..12.",
  source="OEIS prescreen of 4274 distinct census sequences; Cayley permutations with vincular patterns", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 12 (holdout n = 9..12; frontier: 120 million objects at n=12); n <= 7 re-counted by independent brute force",
  novelty="Not found by us", seqs=[("C|02-1|all", 4)], hyp=NOEIS,
  nd="OEIS A151498 entry contains none of: avoid, pattern, Cayley, ordered set partition (oeis.mentions). arXiv: 'Cayley permutations' + quadrant walks; pattern-avoiding words + quarter-plane walks: nothing.",
  tags=["S3-C1", "S3-C"],
  notes="For ordinary permutations 13-2 and 1-3-2 give the same (Catalan) class; for Cayley permutations they differ (0121 avoids 02-1 but contains 0-2-1) and the classical class is A226316.",
  jobs=["C 10 02-1"], checks=[("ref", "C|02-1|all", "A151498", 0), ("brute", "C|02-1|all", ["02-1"], 7)])
E(tag="C3", status="survivor", kind="equality",
  statement="Cayley permutations avoiding the vincular patterns 13-2 and 31-2 are counted by walks in the three-dimensional octant with a fixed set of steps.",
  formal=PC + "Claim: |Cay_n(02-1, 20-1)| = A151128(n) for n >= 1 (A151128: " + nm("A151128") + "): 1,3,11,45,195,875,4019,18769,88737,423485,2035845,9844041,47823225 for n=1..13.",
  source="OEIS prescreen of 4274 distinct census sequences; Cayley permutations with vincular patterns", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 13 (holdout n = 9..13; frontier); n <= 7 re-counted by independent brute force",
  novelty="Not found by us", seqs=[("C|02-1,20-1|all", 4)], hyp=NOEIS,
  nd="OEIS A151128 entry contains none of: avoid, pattern, Cayley (oeis.mentions). Same arXiv searches as for the other Cayley entries.",
  tags=["S3-C3", "S3-C"], notes="The pair is closed under complement.",
  jobs=["C 11 02-1 20-1"], checks=[("ref", "C|02-1,20-1|all", "A151128", 0), ("brute", "C|02-1,20-1|all", ["02-1", "20-1"], 7)])
E(tag="C4", status="survivor", kind="equality",
  statement="Cayley permutations avoiding 112 and the vincular pattern 2-31 have generating function 1/(sqrt(1-4x) - x), the same as certain lattice paths allowed diagonal steps only on the diagonal.",
  formal=PC + "Claim: |Cay_n(0-0-1, 1-20)| = A026671(n) for n >= 1 (g.f. of A026671: 1/(sqrt(1-4x) - x)): 1,3,11,43,173,707,2917,12111,50503,211263,885831,3720995,15652239 for n=1..13.",
  source="OEIS prescreen of 4274 distinct census sequences; Cayley permutations, one classical + one vincular pattern", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 13 (holdout n = 9..13; frontier); n <= 7 re-counted by independent brute force",
  novelty="Not found by us", seqs=[("C|0-0-1,1-20|all", 4)], hyp=NOEIS,
  nd="OEIS A026671 entry mentions patterns only in an unrelated sense; no Cayley / ordered-partition interpretation (oeis.mentions).",
  tags=["S3-C4", "S3-C"], notes="Algebraic g.f.: provable in principle by a generating tree / combinatorial exploration with tilings for Cayley permutations; expected to be much easier than the two-dimensional-walk and animal entries.",
  jobs=["C 11 0-0-1 1-20"], checks=[("ref", "C|0-0-1,1-20|all", "A026671", 0), ("brute", "C|0-0-1,1-20|all", ["0-0-1", "1-20"], 7)])
E(tag="C7", status="survivor", kind="equality",
  statement="Three classes of Cayley permutations defined by vincular patterns with repeated letters match three OEIS entries defined only by q-series-like generating functions (products of (1+x)^k - 1 and relatives).",
  formal=PC + "Claims for n >= 1: (a) |Cay_n(0-01)| = A158691(n) (g.f. Sum_k Prod_{j=1..k} (1/(1-x)^j - 1); row-Fishburn matrices): 1,3,12,61,380,2815,24213,237348,2612681,31915787; (b) |Cay_n(0-00, 0-01)| = A207556(n) (g.f. Sum_k (1+x)^k Prod_{j=1..k} ((1+x)^j - 1)): 1,3,11,55,339,2499,21433,209717,2305719,28141925; (c) |Cay_n(0-10, 000)| = A207433(n) (g.f. Sum_k Prod_{j=1..k} (q^j - 1), q = 1+x+x^2): 1,3,11,56,350,2609,22582,222625,2462969,30219676 (n = 1..10).",
  source="OEIS prescreen of 4274 distinct census sequences; Cayley permutations with vincular patterns", discovery_range="n = 1..8",
  truth="Tested to N", truth_detail="n <= 10 for all three (holdout n = 9, 10 only; frontier: 30 million objects at n=10)",
  novelty="Not found by us", seqs=[("C|0-00,0-01|all", 4), ("C|0-10,000|all", 4), ("C|0-01|all", 4)], hyp=NOEIS,
  nd="OEIS A158691, A207556, A207433 contain none of: avoid, pattern, Cayley (oeis.mentions). Fishburn-type structures and Cayley permutations are linked in Cerbai-Claesson (Burge transpose, modified ascent sequences, arXiv 2005.07950), where (a) may be implicit; not found stated.",
  tags=["S3-C7", "S3-C9", "S3-C"], notes="Only two holdout terms: the weakest of the Cayley entries. (a) is the least surprising (Fishburn matrices <-> ascent-type words).",
  jobs=["C 9 0-01", "C 9 0-00 0-01", "C 9 0-10 000"], checks=[("ref", "C|0-01|all", "A158691", 0), ("ref", "C|0-00,0-01|all", "A207556", 0), ("ref", "C|0-10,000|all", "A207433", 0)])
E(tag="C5", status="weak", kind="closed_form",
  statement="Two Cayley-permutation classes with simple closed forms: one is a Stirling transform of the powers of two, the other is n*3^(n-1) + (3^n+1)/2.",
  formal=PC + "Claims for n >= 1: |Cay_n(0-0-1, 01-2)| = Sum_k S(n,k) 2^(k-1) (A035009): 1,3,11,47,227,1215,7107,44959,305091,2206399,16913987; |Cay_n(0-12, 2-10)| = n*3^(n-1) + (3^n+1)/2 with n replaced by n-1 (A086972(n-1)): 1,3,11,41,149,527,1823,6197,20777,68891,226355 (n=1..11).",
  source="OEIS prescreen; Cayley permutations with vincular patterns", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 11 (holdout 9..11)",
  novelty="Not found by us", seqs=[("C|0-0-1,01-2|all", 4), ("C|0-12,2-10|all", 4)], hyp=NOEIS, fitted=2,
  nd="A035009 and A086972 entries do not mention Cayley permutations or pattern avoidance.", tags=["S3-C5", "S3-C6", "S3-C"],
  drop="closed forms of the kind produced by a rigid block structure (S(n,k)*2^(k-1): choose the blocks, then a composition-like choice; rational g.f. for the second): expected short structural lemmas, low surprise",
  notes="provable in principle: the second has a rational g.f. (finite automaton / transfer matrix once the structure is described).",
  jobs=["C 11 0-0-1 01-2", "C 11 0-12 2-10"], checks=[("ref", "C|0-0-1,01-2|all", "A035009", 0), ("ref", "C|0-12,2-10|all", "A086972", 0)])
E(tag="Ccal", status="known", kind="equality",
  statement="Calibration: Cayley permutations avoiding a classical pattern of length 3, or a pair of them, reproduce the published counts.",
  formal=PC + "|Cay_n(0-1-2)| = |Cay_n(0-2-1)| = A226316(n) = 1,3,12,56,284,1516,8384,47600,275808; pairs: (0-1-2,1-2-0) = A393344, (0-1-2,2-1-0) = A393341, (0-2-1,1-0-2) = A393343.",
  source="generator calibration; OEIS prescreen", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 9", novelty="Known",
  seqs=[("C|0-1-2|all", 4)], hyp=1,
  nd="Chen-Dai-Zhou, Ordered partitions avoiding a permutation of length 3 (arXiv 1304.3187); Claesson-Cerbai-Ernst-Golab, Pattern-avoiding Cayley permutations via combinatorial species (arXiv 2407.19583); OEIS A226316, A393341-A393344.",
  tags=["S3-Ccal"], drop="literal OEIS entries; calibration of the Cayley generator")
