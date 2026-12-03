"""Third batch: inversion / ascent sequence classes matching OEIS entries defined by unrelated objects."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.prior_art import oeis
from candidates import NOEIS, PW
import candidates2
C = list(candidates2.C)
def E(**k): C.append(k)
def nm(a): return oeis.name(a)
SRC = "OEIS prescreen of 4274 distinct census sequences (7-term windows against the OEIS snapshot), then term-by-term verification; words avoiding singles and pairs of length-3 vincular patterns (1378 sets per word type)"
LIT = (" Nearby literature seen through abstracts only: Auli-Elizalde (arXiv 2003.11533, 1906.07365: single vincular / consecutive patterns in inversion sequences), "
       "Yan-Lin (1912.03674: pairs of classical patterns), Lin-Fu (2003.11813), Martinez-Savage (1609.08106: triples of relations); none found to treat this mixed vincular pair.")
E(tag="baxter", status="survivor", kind="equality",
  statement="Inversion sequences avoiding the vincular pattern 13-2 and the classical pattern 2-1-2 are counted by the Baxter numbers.",
  formal=PW + "Claim: |I_n(02-1, 1-0-1)| = A001181(n) (Baxter numbers, sum_k C(n+1,k-1)C(n+1,k)C(n+1,k+1)/(C(n+1,1)C(n+1,2))) for all n >= 1: 1,2,6,22,92,422,2074,10754,58202,326240,1882960,11140560,67329992 for n=1..13.",
  source=SRC, discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 13 (holdout n = 9..13; 67 million objects at n=13)",
  novelty="Not found by us", seqs=[("I|02-1,1-0-1|all", 4)], hyp=NOEIS,
  nd="OEIS A001181 does mention inversion sequences, but for a different class: Martinez-Savage Section 2.25 / Kim-Lin (arXiv 1706.07208), no i<j<k with e_i >= e_j >= e_k and e_i > e_k (classical patterns 210, 110, 100). The class here is defined by one vincular and one classical pattern and is not that set (e.g. 0,1,1,0 avoids 02-1 and 1-0-1 but contains 110). arXiv searches 'inversion sequences' + 'Baxter numbers' (+ vincular): only 1706.07208 and 1906.07365." + LIT,
  tags=["S3-baxter"],
  notes="Baxter numbers are D-finite, not algebraic; a proof would probably go through a two-label generating tree isomorphic to the Baxter tree (labels (h,k) -> (1,k+1),..,(h,k+1),(h+1,1),..,(h+1,k)). Not attempted. A second, independent inversion-sequence model for Baxter numbers.",
  jobs=["I 11 02-1 1-0-1"], checks=[("ref", "I|02-1,1-0-1|all", "A001181", 0)])
E(tag="somos", status="survivor", kind="equality",
  statement="Two classes of words avoiding a vincular and a classical pattern (ascent sequences avoiding 1-32 and 3-2-1; inversion sequences avoiding 13-2 and 2-1-3) are counted by two sister OEIS sequences that are defined only through their Hankel determinants being the Somos-4 sequence.",
  formal=PW + "Claims for n >= 1: (a) |A_n(0-21, 2-1-0)| = A254314(n) (" + nm("A254314") + "; g.f. (3-6x+x^2-sqrt((1-4x+x^2)^2-4x^3))/(2(1-2x))): 1,2,5,14,43,143,507,1887,7279,28828,116455,477709,1983779,8321474,35203777 (n=1..15). (b) |I_n(02-1, 1-0-2)| = A254316(n) (" + nm("A254316") + "): 1,2,6,21,78,299,1172,4677,18947,77746,322545,1350906,5704822 (n=1..13).",
  source=SRC, discovery_range="n = 1..8", truth="Tested to N", truth_detail="(a) n <= 15 (holdout 9..15); (b) n <= 13 (holdout 9..13)",
  novelty="Not found by us", seqs=[("A|0-21,2-1-0|all", 4), ("I|02-1,1-0-2|all", 4)], hyp=NOEIS,
  nd="OEIS A254314 and A254316 contain none of: avoid, pattern, inversion sequence, ascent sequence, vincular (oeis.mentions); the entries are purely about Hankel transforms / Somos-4 (A006720). arXiv: 'ascent sequences' + Hankel + Somos: nothing; 'ascent sequences' + vincular: only Lin-Fu 2003.11813." + LIT,
  tags=["S3-somos"],
  notes="Both g.f.s are algebraic of degree 2, so each claim is provable in principle by a finite-label generating tree / kernel method once a succession rule is found (not attempted). The surprise is that the two members of one Hankel/Somos family show up as two different word types with related pattern pairs.",
  jobs=["A 12 0-21 2-1-0", "I 11 02-1 1-0-2"], checks=[("ref", "A|0-21,2-1-0|all", "A254314", 0), ("ref", "I|02-1,1-0-2|all", "A254316", 0)])
E(tag="multi", status="survivor", kind="equality",
  statement="Inversion sequences avoiding the vincular patterns 1-32 and 21-1 are counted by the vertices of the multiplihedra (painted binary trees), with generating function x c(x) c(x c(x)) for c the Catalan series.",
  formal=PW + "Claim: |I_n(0-21, 10-0)| = A121988(n) (" + nm("A121988") + "; g.f. x*c(x)*c(x*c(x)), c(x) = (1-sqrt(1-4x))/(2x)) for all n >= 1: 1,2,6,21,80,322,1348,5814,25674,115566,528528,2449746,11485068 for n=1..13.",
  source=SRC, discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 13 (holdout n = 9..13)",
  novelty="Not found by us", seqs=[("I|0-21,10-0|all", 4)], hyp=NOEIS,
  nd="OEIS A121988 and A129442 contain none of: avoid, pattern, inversion sequence, vincular (oeis.mentions). arXiv 'inversion sequences' + multiplihedron: nothing." + LIT,
  tags=["S3-multi"],
  notes="Algebraic g.f. of degree 4 (a Catalan series composed with itself): provable in principle by a generating tree / kernel method; the composition c(x c(x)) suggests a two-level decomposition (Catalan structure whose atoms carry a Catalan structure), which is what painted trees are.",
  jobs=["I 11 0-21 10-0"], checks=[("ref", "I|0-21,10-0|all", "A121988", 0)])
E(tag="syt5", status="survivor", kind="equality",
  statement="Ascent sequences avoiding three consecutive increasing entries and the vincular pattern 13-2 are counted by standard Young tableaux with at most five rows.",
  formal=PW + "Claim: |A_n(012, 02-1)| = A049401(n) (" + nm("A049401") + "; equivalently involutions of [n] with no decreasing subsequence of length 6) for all n >= 1: 1,2,4,10,26,75,225,715,2347,7990,27908,99991,365587,1362310,5159208,19831101 for n=1..16.",
  source=SRC, discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 16 (holdout n = 9..16; the two sequences first differ from the involution numbers at n=6, where 75 < 76)",
  novelty="Not found by us", seqs=[("A|012,02-1|all", 4)], hyp=NOEIS,
  nd="OEIS A049401 contains none of: avoid, pattern, ascent sequence, vincular (oeis.mentions). arXiv 'ascent sequences' + 'Young tableaux' + pattern, 'ascent sequences' + 'consecutive patterns': nothing." + LIT,
  tags=["S3-syt5"],
  notes="A049401 is D-finite, not algebraic (Gouyou-Beauchamps closed form for height <= 5). Why 'height <= 5' should come out of a length-3 pattern pair is unexplained: the bound on consecutive rises (no 012) caps how fast the ascent count grows, but the number 5 is not visible in the definition. Not checked whether other tableau heights appear for other pattern pairs.",
  jobs=["A 13 012 02-1"], checks=[("ref", "A|012,02-1|all", "A049401", 0)])
E(tag="A127782", status="survivor", kind="equality",
  statement="Inversion sequences avoiding the vincular patterns 1-22 and 1-23 have a generating function satisfying the functional equation A(x) = 1 + x A(x + x^2).",
  formal=PW + "Claim: |I_n(0-11, 0-12)| = A127782(n+1) for all n >= 1, where A127782 is defined by its g.f. A(x) = 1 + x*A(x+x^2): 1,2,4,11,33,114,438,1845,8458,41823,221539,1250269,7481758 for n=1..13.",
  source=SRC, discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 13 (holdout n = 9..13)",
  novelty="Not found by us", seqs=[("I|0-11,0-12|all", 4)], hyp=NOEIS,
  nd="OEIS A127782 contains none of: avoid, pattern, inversion sequence, vincular (oeis.mentions)." + LIT,
  tags=["S3-A127782"],
  notes="Avoiding 0-11 and 0-12 says: once a letter is larger than some earlier letter, the next letter must be strictly smaller. The substitution x -> x + x^2 then looks like 'each letter is followed by an optional forced drop', so a direct decomposition proof looks feasible (not done): likely a lemma once written.",
  jobs=["I 11 0-11 0-12"], checks=[("ref", "I|0-11,0-12|all", "A127782", 0)])
E(tag="fam4", status="weak", kind="equality",
  statement="Four further word classes with vincular patterns match OEIS entries whose definitions are close relatives (ascent sequences without flat steps, descent sequences, a known inversion-sequence family, pattern-avoiding matchings).",
  formal=PW + "Claims (n >= 1, shifts as stated): |A_n(0-12, 0-21)| = A084261(n) (a binomial transform of the factorials, offset 0): 1,2,4,9,21,52,134,361,1009,2926,8768,27121,86373); |I_n(0-11, 10-1)| = A138265(n+1) (primitive Fishburn matrices; ascent sequences without flat steps): 1,2,5,16,61,271,1372,7795,49093,339386,2554596,20794982; |I_n(00-0, 01-1)| = A225588(n) (descent sequences): 1,2,4,9,23,67,222,832,3501,16412,85062,484013; |I_n(0-00, 0-1-1)| = A229046(n) (offset 0): 1,2,4,10,28,88,304,1144,4648,20248,94024,463144.",
  source=SRC, discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 12 or 13 (holdout from n = 9)",
  novelty="Not found by us", seqs=[("A|0-12,0-21|all", 4), ("I|0-11,10-1|all", 4), ("I|00-0,01-1|all", 4), ("I|0-00,0-1-1|all", 4)], hyp=NOEIS,
  nd="The exact statements were not found, but each OEIS entry already lives next door: A084261 cites pattern avoidance in matchings (Fang-Hamaker-Troyka), A138265 is ascent sequences without flat steps, A225588 is descent sequences, A229046 cites Martinez-Savage and Cao-Jin-Lin for an inversion-sequence class defined by a triple of relations (possibly the same set as ours; not checked).",
  tags=["S3-A084261", "S3-A138265", "S3-A225588", "S3-A229046"],
  drop="low surprise: the matched objects are themselves pattern-restricted words of the same kind, so these are most likely restatements or short bijections",
  notes="Kept as one entry so the matches are on record for the cross-area pass.",
  jobs=["A 11 0-12 0-21", "I 10 0-11 10-1", "I 10 00-0 01-1", "I 10 0-00 0-1-1"],
  checks=[("ref", "A|0-12,0-21|all", "A084261", 0), ("ref", "I|0-11,10-1|all", "A138265", 0), ("ref", "I|00-0,01-1|all", "A225588", 0), ("ref", "I|0-00,0-1-1|all", "A229046", 0)])
E(tag="k9", status="killed", kind="equality", truth="Refuted",
  statement="The match between ascent sequences avoiding 012 and 13-2 and tableaux of height at most five looked like the first case of a family (bounded rise runs correspond to bounded block sizes in set partitions without 3-crossings); the next two cases agree for eight sizes and then fail by one.",
  formal=PW + "Background (holds as far as tested): |A_n(02-1)| = #{set partitions of [n] with no 3-crossing} (A108304, n <= 12) and |A_n(012, 02-1)| = #{partial matchings of [n] with no 3-crossing} = A049401(n) (n <= 16). Hypothesis: for k = 3, 4, |A_n(01..k, 02-1)| (no k+1 consecutive strictly increasing letters, no 02-1) = #{set partitions of [n] with no 3-crossing and all blocks of size <= k}. A 3-crossing is three arcs (consecutive elements of a block) a1<b1<c1<a2<b2<c2.",
  source="follow-up probe on survivor syt5 (probe_cross.py, brute force over all set partitions of [n], n <= 10)", discovery_range="n = 1..8",
  truth_detail="k = 3: agree for n <= 8; at n = 9: ascent sequences 11143, partitions 11144 (n = 10: 49745 vs 49755). k = 4: agree for n <= 8; at n = 9: 16758 vs 16757 (n = 10: 81956 vs 81942). The 3-nonnesting variants fail earlier (k = 3 at n = 8: 2597 vs 2598). Reproduce: .venv/bin/python areas/patterns/probe_cross.py 10 and  printf 'A 10 0123 02-1\\nA 10 01234 02-1\\n' | areas/patterns/census",
  novelty="Not found by us", nd="no searches run: refuted first", seqs=[], hyp=4, tags=[],
  drop="counterexample at n = 9 for both k = 3 and k = 4",
  notes="Instructive: the k = 2 case survives to n = 16 while its obvious generalisation dies at n = 9 with a difference of exactly 1, in opposite directions for k = 3 and k = 4. So the tableau match is not explained by 'rise runs = blocks'.")
