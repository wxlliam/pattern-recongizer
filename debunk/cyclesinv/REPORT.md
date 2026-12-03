# Debunk report: S3-0001 (claim tag `cyclesinv`)

(Saved by the coordinator from the agent's hand-back message; the agent's own file write was blocked by the harness.)

Verdict: **PROVED-NONTRIVIAL**. The claim is true for all n >= 2. A complete elementary proof of about one page is in `proof.md`. No counterexample and no prior statement were found.

## Restatement

Permutations sigma of [n] are in one-line notation. Av_n = Av_n(23-1, 32-1) is the set of sigma with no positions i, i+1, k (i+1 < k) such that sigma(k) < min(sigma(i), sigma(i+1)). I(m) is the number of involutions of [m] (A000085: 1, 1, 2, 4, 10, 26, 76, 232, ... for m = 0, 1, 2, ...). |Av_n| = I(n).

Claim: for every n >= 3, the number of sigma in Av_n that are n-cycles (as maps i -> sigma(i)) is I(n-2).

Two equivalent descriptions I used, both checked by brute force:

* Av_n is the set of words built from blocks `[m]` or `[x, m]`, where m is the smallest unused value and x is any other unused value. Checked as sets against a pattern filter over all n! permutations, n <= 8.
* Av_n is the set of permutations avoiding the consecutive patterns 231 and 321 (checked n <= 9). Its reverse is the class "avoid consecutive 123 and 132" in D. Callan's comment in A000085, i.e. the words obtained from involutions by erasing parentheses.

So the claim reads: write an involution with each 2-cycle as (larger, smaller) and the cycles in increasing order of their smallest element, then erase the parentheses. The result is an n-cycle for exactly I(n-2) of the I(n) involutions.

## Attack 1: counterexample

I wrote my own code from the formal statement before reading anything under `areas/`.

| Method | File | Range | Result |
|---|---|---|---|
| Filter over all n! permutations by the pattern definition | `brute.py` | n <= 10 | n-cycles 1, 1, 1, 2, 4, 10, 26, 76, 232, 764 = I(n-2) for n >= 2 |
| Enumeration of block-built words in C, pruning when a cycle closes early | `cyc.c` (`cyc cyc n`) | n <= 21 | equals I(n-2) for every 2 <= n <= 21; n = 21 gives 4809701440 = I(19) |
| Exact rational transfer DP on (p, a), a = number of unused values <= p | `dp_all.py` | n <= 60 | equals I(n-2) for 3 <= n <= 60 |
| Per block structure, all structures | `explore2.py` | n <= 11 | n-cycles = W(S)/(n-1) for every structure S starting with a 2-block, 0 otherwise |

The n = 22 enumeration (about 5.4e10 search nodes) did not complete, as noted above. The DP is a different computation from the enumeration, but it relies on the exchangeability lemma of the proof, so it is not a proof-free check beyond n = 21.

Edges: n = 1 gives 1 (I(-1) is undefined; the claim starts at n = 3). n = 2 gives 1 = I(0).

Siblings (`cyc all n`, n <= 16; logs `run_all_3_14.log`, `run_all_15_16.log`):

* **Refinement by block structure: holds, and is proved.** For every sequence S of block sizes whose first block has size 2, exactly W(S)/(n-1) of the W(S) members are n-cycles. Consequence: the n-cycles with k two-blocks number C(n-2, 2k-2)(2k-3)!!, the involutions of [n-2] with k-1 two-cycles. This matches the data for n <= 21.
* **Cycle length of 1: holds in the data, not proved by me.** The number of sigma in Av_n with 1 in a cycle of length l is I(n-1) for l = 1 and I(n-2) for every l = 2..n (totals n <= 16; per block structure n <= 11). The claim is the case l = n.
* **Reversed class Av_n(1-23, 1-32) (Claesson's class, same size I(n)): fails.** Its n-cycle counts for n = 3..16 are 2, 3, 6, 14, 32, 92, 282, 872, 2832, 10090, 36692, 139368, 558212, 2284888. These are not involution numbers and are not in the OEIS snapshot.
* **Symmetric images.** The complement class Av(12-3, 21-3) has the same cycle types as the reverse. The reverse-complement class Av(3-12, 3-21) and the inverse class have the same cycle types as Av_n, by conjugation and inversion. So among the four symmetric images of Claesson's class the statement holds for two and fails for two; it is not a property of "classes of size I(n)".
* **Other cycle statistics of Av_n: no formula found, none in the OEIS snapshot.**
  - exactly two cycles: 1, 2, 4, 9, 24, 67, 206, 660, 2258, ...
  - derangements (n >= 3): 1, 3, 7, 21, 63, 211, 725, 2665, ...
  - triangle by number of cycles, rows: 1; 1,1; 1,2,1; 2,4,3,1; 4,9,8,4,1; 10,24,23,13,5,1.
  - The row polynomials are divisible by (t+1) in the rows I factored (2 <= n <= 7). Involutions inside Av_n are Fibonacci, trivially.

Result: no counterexample. The statement is specific to this class and its conjugates.

## Attack 2: proof

Succeeded. The full proof is in `proof.md`. Outline:

1. **Lemma 1 (standard).** Av_n is the set of block-built words. A first block `[1]` forces the fixed point 1. The members with first block `[x, 1]` number (n-1) I(n-2).
2. **Set-up.** Fix the sequence S of block sizes (first block of size 2) and read sigma left to right. After the first p positions (p a block boundary), draw the edges i -> sigma(i), i <= p. If no cycle has closed, every unused value v starts a path ending at some f(v) in {p+1..n}.
3. **Lemma 2 (the one idea).** Permuting the values larger than p maps prefixes to prefixes with the same block minima and relabels the graph. Hence, over all cycle-free prefixes, f(m) is equidistributed on {p+1..n}, where m is the smallest unused value.
4. **Lemma 3.** A 1-block therefore keeps a fraction (r-1)/r of the cycle-free prefixes, and a 2-block keeps (r-2)/r of the (prefix, x) pairs, with r = n-p. These are exactly the fractions for a uniformly random permutation.
5. **Telescoping.** The cycle-free prefixes at p are a fraction (n-p)/(n-1) of all prefixes, and at the last block exactly W(S)/(n-1) words close into a single n-cycle. Summing over S gives (n-1) I(n-2)/(n-1) = I(n-2).

Length and level: about one page after the set-up, counting only (a group action with a transitive orbit, a three-case count, a telescoping product). Each lemma was also verified exhaustively for n <= 11 over all block structures and boundaries (`explore2.py`).

What I did not prove: the uniform law of the length of the cycle through 1. `proof.md` gives a sketch (compare one block step with the same step for a uniform random matching of strand ends to strand starts). The distributional statement behind the sketch was checked exhaustively for up to 6 strands (`explore5.py`), but the case analysis is not written out.

On the hunter's note (read after my numbers were in): the hunter observed that for a fixed tail the number of cyclic choices of sigma(1) is not constant, and stopped there. That is correct (the tail 213 has none, 312 has two). The count becomes exact after averaging over all tails with the same block structure, which is what Lemma 2 does.

## Attack 3: prior art

Not found. I logged 61 queries, all in `ledger/queries.jsonl` with ids in `verdict.json`.

* **OEIS local snapshot (13 lookups).** The n-cycle counts match A000085 with a shift, as expected. There is no hit for the triangle by number of cycles, the two-cycle and three-cycle columns, the derangement and one-fixed-point counts, or the n-cycle, derangement and two-cycle counts of the reversed class.
* **OEIS entry A000085**, read for "cyclic", "vincular", "Claesson", "23-1". It contains Callan's comment (involutions <-> permutations avoiding consecutive 123 and 132 by erasing parentheses) and nothing about n-cycles in that class.
* **OEIS web keyword searches (5).** `"cyclic permutations" avoiding consecutive`, `involutions "cyclic permutations" avoiding`, `"n-cycles" avoiding vincular`, `seq:1,1,2,4,10,26,76 "cyclic permutations"`: nothing relevant. The query `"cyclic permutations" 23-1` returned a non-JSON reply, so it gave no result.
* **arXiv (32 queries).** Among them: `"cyclic permutations" AND vincular`, `"cyclic permutations avoiding"`, `"cyclic permutations" AND "consecutive patterns"`, `"fundamental bijection" AND "cyclic permutations"`, `"cycle type" AND vincular`, `"generalized pattern avoidance" AND involutions`, `"arrow patterns" AND permutations`, `"cyclic permutations" AND "descent set"`, `"standard cycle form" AND involutions AND "erase the parentheses"`. The nearest papers, none of which states the claim:
  - R. Li, Vincular pattern avoidance on cyclic permutations (2107.12353): "cyclic" there means circular arrangements, not n-cycles.
  - R. Laudone, Characterizing avoidance in cycles via vincular patterns (2505.05651): 321-avoiding n-cycles.
  - K. Archer, R. Laudone, Arrow pattern avoidance in permutations (2603.04218): full text extracted and searched; it never mentions involutions.
  - R. Zhou, X. Yu, Arrow-Wilf equivalences ... (2609.29392): full text extracted and searched; it has Bell, Bessel, Catalan and derangement numbers only.
  - Archer, Laudone, Pattern avoidance and the fundamental bijection (2407.06338): abstract only.
  - Bona, Cory (1805.05196); Archer, Borsh, Bridges (2312.05145, 2408.15000); Archer, Lauderdale (1803.08959); Elizalde (0906.2795); Elizalde, Troyka (1710.05103); Gessel, Zhuang (2001.00654); Parviainen (math/0607793); Can, Cherniavsky (1308.0936): classical patterns, descent classes or other questions.
* **Web search (7 queries)**: the claim in words, the consecutive-pattern form, the erase-parentheses form. No source.

Limits of this search: I read two papers in full text and the rest by abstract. Claesson's 2001 paper and Claesson–Mansour were not fetched; I rely on the standard description of their content (enumeration of the classes, no cycle-type results).

## Verdict

**PROVED-NONTRIVIAL.**

* Proved: `proof.md` is complete for the claim (all n >= 2) and for the block-structure refinement.
* Why not TRIVIAL, although the proof is about a page:
  - it is not an instance of any generic reason in `docs/TRAPS.md` section 4;
  - the class is not closed under conjugation, and the same statement is false for the reversed class of the same size;
  - the hunter's natural approach fails for a real reason;
  - the proof needs one specific idea: the values above the current position are exchangeable, so the path of the smallest unused value ends at a uniform position.
* After the proof, the statement is the analogue of "a uniform random permutation is an n-cycle with probability 1/n", with n-1 in place of n.

## How it could still be wrong

* **An error in the proof.** The points to re-read are Lemma 2(a) (the relabelled prefix has the same block minima; this uses that every block minimum of a length-p prefix is <= p) and the three-case count in Lemma 3. Both were checked exhaustively for n <= 11, and the final count by plain enumeration to n = 21.
* **A misreading of the pattern definition.** I used 23-1 as sigma(k) < sigma(i) < sigma(i+1) and 32-1 as sigma(k) < sigma(i+1) < sigma(i), with k > i+1, as in the task. The filter in `brute.py` uses only this definition and gives |Av_n| = I(n) for n <= 10.
* **Prior art my searches missed.** The result is easy enough to sit as a remark or an exercise in a paper on cycle types of pattern classes. The label must stay "Not found by us".
* **The cycle-length-of-1 refinement** is tested (n <= 16), not proved. It should not be quoted as a theorem.

## Files

All in `/home/user/pattern-recongizer/debunk/cyclesinv/`:

* `proof.md`
* `verdict.json`
* `brute.py`
* `explore1.py`
* `explore2.py`
* `explore3.py`
* `explore4.py`
* `explore5.py`
* `dp_explore.py`
* `dp_all.py`
* `check_consecutive.py`
* `cyc.c`
* `run_cyc_20_22.log`
* `run_all_3_14.log`
* `run_all_15_16.log`
