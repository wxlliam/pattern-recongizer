"""Fourth batch: parking functions (small census added late: 1378 pattern sets, n <= 8, hits extended to n = 9, 10)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from hunter.prior_art import oeis
import candidates3
HERE = Path(__file__).resolve().parent
NK = 488 * 390000
C = list(candidates3.C)
def E(**k): C.append(k)
PK = ("A parking function of length n is a word w_1..w_n over {0,..,n-1} whose nondecreasing rearrangement s satisfies s_i <= i-1 "
      "(the usual definition with letters shifted down by one). A vincular pattern p_1p_2p_3 (dash = the two letters need not be adjacent; "
      "no dash = adjacent positions) occurs in w if there are positions i<j<k, respecting the adjacencies, with w_i,w_j,w_k in the same "
      "relative order (including equalities) as p_1,p_2,p_3. PF_n(S) = parking functions of length n avoiding every pattern of S, as words. ")
SRC = "parking-function census (words; singles and pairs of length-3 vincular patterns, 1378 sets, 711 classes up to reversal, 488 distinct sequences), OEIS prescreen on n <= 8"
k2 = (HERE / "data" / "ext_K2.txt").read_text().strip() if (HERE / "data" / "ext_K2.txt").exists() else ""
t10 = k2.endswith(",1111111111")
import candidates
candidates.PROOFS["Kpow"] = """# Parking functions avoiding {00-1, 11-0} number (n^n - 1)/(n - 1)

Conventions: a parking function of length n is a word over Z_{n+1} = {0,..,n} that does not use the letter n and whose
nondecreasing rearrangement s has s_i <= i-1.

1. (Pollak's circle argument.) Z_{n+1} acts on words of length n over Z_{n+1} by adding a constant to every letter.
   Every orbit has n+1 elements and contains exactly one parking function (park n cars on a circle of n+1 spots; exactly
   one spot stays empty; the word is a parking function iff the empty spot is n).
2. A word avoids 00-1 and 11-0 iff whenever w_i = w_{i+1}, all later letters equal w_i; that is, w = v a^j where j >= 1 is
   the length of the maximal constant suffix and the prefix v a (length n-j+1) has no two adjacent equal letters. This
   condition only involves equalities between letters, so it is invariant under adding a constant.
3. Over the alphabet Z_{n+1} the number of such words with suffix length exactly j is (n+1) * n^(n-j) (first letter free,
   each of the next n-j letters differs from its predecessor, the rest is forced). By 1 and 2 exactly a fraction 1/(n+1) of
   them are parking functions: n^(n-j).
4. Sum over j = 1..n: n^(n-1) + ... + n + 1 = (n^n - 1)/(n - 1).

The same argument gives |PF_n(S)| = (number of words of length n over an (n+1)-letter alphabet avoiding S)/(n+1) for every
set S of patterns that only involve equalities of letters (for example parking functions with no two adjacent equal letters
number n^(n-1)). Checked by the census for n <= 9 (and n = 10 if data/ext_K2.txt is present).
"""
E(tag="Kpow", status="lemma", kind="closed_form",
  statement="Parking functions in which a repeated adjacent letter is never followed later by a different letter number 1 + n + n^2 + ... + n^(n-1); more generally any pattern condition that only involves equality of letters cuts the count of all words over n+1 letters by exactly the factor n+1.",
  formal=PK + "Claim: |PF_n(00-1, 11-0)| = (n^n - 1)/(n - 1) for n >= 2 (A023037): 1,3,13,85,781,9331,137257,2396745,48427561" + (",1111111111 for n=1..10" if t10 else " for n=1..9") + ". Refinement: exactly n^(n-j) of them have a maximal constant suffix of length j.",
  source=SRC, discovery_range="n = 1..8", truth="Proven",
  truth_detail="two-line argument (Pollak's circle argument; the condition is invariant under shifting letters mod n+1), written in areas/patterns/proofs/<id>.md; census agrees for " + ("n <= 10" if t10 else "n <= 9"),
  novelty="Known", seqs=[("K|00-1,11-0|all", 3)], hyp=NK, fitted=0,
  nd="Instance of the classical cycle-lemma family (Pollak; Konheim-Weiss): any translation-invariant set of words over Z_{n+1} contains parking functions in proportion 1/(n+1). This exact instance was not found printed (OEIS A023037 has no parking-function comment; arXiv 'parking functions' + vincular: nothing), but it is a corollary of a textbook argument.",
  tags=["S3-K"], drop="two-line proof from the circle argument: a lemma, not a discovery", proof="Kpow",
  notes="Found as an OEIS match first, proof found afterwards. The 93 further coincidences inside the parking-function census were not examined; those among equality-only patterns are explained by this lemma.",
  jobs=["K 9 00-1 11-0"], checks=[("ref", "K|00-1,11-0|all", "A023037", 0)])
E(tag="Kpairs", status="weak", kind="equality",
  statement="Three families of parking functions avoiding 112 together with a second pattern match OEIS entries about polyominoes, sets of lists and sylvester classes.",
  formal=PK + "Claims for n >= 1: |PF_n(0-0-1, 1-1-0)| = A007808(n) (directed column-convex polyominoes of height n; e.g.f. (e^x - 2x)/(1-x)^2): 1,3,13,69,431,3103,25341,231689,2345851,26065011; |PF_n(0-0-1, 01-1)| = |PF_n(0-0-1, 10-1)| = A000262(n) (sets of lists): 1,3,13,73,501,4051,37633,394353,4596553,58941091; |PF_n(0-0-1, 0-1-2)| = |PF_n(0-0-1, 1-0-2)| = A243688(n) (sylvester classes of parking functions; intervals of the ascent lattice of Dyck paths): 1,3,13,69,417,2759,19517,145353,1127649,9043787 (n = 1..10).",
  source=SRC, discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 10 (two holdout terms)",
  novelty="Not found by us", seqs=[("K|0-0-1,1-1-0|all", 3), ("K|0-0-1,01-1|all", 3), ("K|0-0-1,0-1-2|all", 3)], hyp=NK,
  nd="A007808 does not mention parking functions or avoidance; A000262 and A243688 do not list these classes. But pattern avoidance in parking functions is an active topic (Yan 2404.07958; 'Enumerating pattern avoiding parking functions' 2605.24092; 2610.02489), read by title only, and pairs of classical patterns may well be tabulated there.",
  tags=["S3-K"], drop="two holdout terms, and the neighbouring literature was not read: likely known or easy (avoiding 0-0-1 forces all repeated letters to sit after everything larger, which makes these classes near-permutation objects)",
  notes="provable in principle: A007808 and A000262 have simple exponential generating functions, so a direct structural count should exist.",
  jobs=["K 9 0-0-1 1-1-0", "K 9 0-0-1 01-1", "K 9 0-0-1 0-1-2"],
  checks=[("ref", "K|0-0-1,1-1-0|all", "A007808", 0), ("ref", "K|0-0-1,01-1|all", "A000262", 0), ("ref", "K|0-0-1,0-1-2|all", "A243688", 0)])
E(tag="Kcal", status="known", kind="equality",
  statement="Calibration of the parking-function generator, and one rediscovery: parking functions avoiding 112 (or 121) as words.",
  formal=PK + "|PF_n| = (n+1)^(n-1); |PF_n(0-0)| = n!; |PF_n(01)| = Catalan(n); |PF_n(0-0-1)| = |PF_n(0-1-0)| = A132624(n) = 1,3,14,87,669,6098,64050,759817,10028799,145575337.",
  source="generator calibration; OEIS prescreen", discovery_range="n = 1..8", truth="Tested to N", truth_detail="n <= 10 (n <= 9 for the calibration identities)",
  novelty="Known", seqs=[("K|0-0-1|all", 3)], hyp=1,
  nd="Classical: Konheim-Weiss count; nonincreasing parking functions are Catalan. A132624 cites Jun Yan, Results on pattern avoidance in parking functions (arXiv 2404.07958, pp. 11, 31, 34) and Novelli-Thibon 1403.5962.",
  tags=["S3-K"], drop="literal OEIS entry with the parking-function reference; calibration")
