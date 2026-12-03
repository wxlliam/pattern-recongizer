# Debunk report: S6-0030 (`autocorr`) — verdict SURVIVES (reduced form)

(Saved by the coordinator from the agent's hand-back message; the agent's own file write was blocked by the harness.)

The harness refused the write of `REPORT.md`, so the full report is this message. Written to `/home/user/pattern-recongizer/debunk/autocorr/`: `verdict.json`, `proof.md`, the code (`sim.c`, `sim2.c`, `occhash.c`, `iso.py`, `occseq.py`, `compare*.py`, `cmpocc.py`, `prior.py`) and raw outputs. Clock: 05:07 to 05:43 UTC.

## Restatement
B = b_1..b_r binary, ring Z_n with n > r. G_B(x)_i = x_i XOR [x_{i+1..i+r} = B]. AC(B) = {k in 0..r-1 : b_{k+1..r} = b_{1..r-k}}. Claim: if |B| = |B'| and AC(B) = AC(B'), then for every n > r the functional graphs of G_B and G_B' on {0,1}^n have the same number of states without preimage, the same number of cyclic states, the same multiset of cycle lengths and the same maximal transient. The graphs need not be isomorphic.

Correction to the brief: complementing B is a conjugacy, but reversing B is not. The mirror image of G_B flips the cell to the right of each occurrence of rev(B). So reversal-related pairs do test the claim; 100 and 110 are reverse-complements and are not isomorphic at n = 6.

## Attack 1: counterexample — none found
I wrote my own code from the statement before reading the hunter's: a C simulator, a second C program for finer statistics, a third for occurrence histories, and an independent pure-Python map with canonical forms of functional graphs.

Range for the claim's four statistics, with no disagreement in any class (r, n, AC):

| Word length r | Ring sizes n | Words |
|---|---|---|
| 2..8 | r+1..16 | all 2^r |
| 2..6 | 17..22 | all 2^r |
| 7, 8 | 17..20 | all 2^r |
| 9, 10 | r+1..19 | all 2^r |
| 11 | 12..16, 18, 19 | all 2^r |
| 12 | 13..16, 18 | all 2^r |
| 13, 14 | r+1..17 | all 2^r |
| 3, 4, 5 | 23..26 | all starting with 1 |
| 4, 5 | 27 | all starting with 1 |
| 4 | 28 | 1000 vs 1100, and 1001 vs 1011 |

- **Beyond the stated range:** r = 13, 14 exceeds the stated r <= 10; n = 27, 28 exceeds the stated n <= 26. Not run: r = 11 at n = 17, r = 12 at n = 17 and 19.
- **Edge n = r+1:** included and holds. The hunter's check script starts at n = r+2 and skips it.
- **Stated example:** verified. For 100 and 110 at n = 6 the in-degree histograms are {0:6, 1:52, 2:6} and {0:6, 1:54, 2:3, 4:1}; both have 6 leaves, 55 cyclic states, cycles 1:19 and 2:18, transient 2.
- **Cross-checks:** my numbers match the hunter's `check_S6-0030.py 5 13` output; fixed points of B = 11 are the Lucas numbers.

Where the invariance stops:
- **Still invariant** (r <= 9, n <= 14 or 15): the number of states at each height, the joint law of (cycle length of the basin, height), the sizes of all iterated images |G^t(X)|, and the joint law of (height, longest preimage chain).
- **Still invariant, and much stronger:** statement (H) — the multiset over x of the whole position-exact occurrence history (O(x), O(Gx), O(G^2 x), ...) depends only on AC(B). Checked with a 64-bit hash over 4n+1 steps for r <= 8 at n <= 15; r = 9, 10 at n <= 14; r = 11 at n = 12..14; r = 3 at n <= 18; r = 4 at n <= 17. No class differs.
- **Not invariant:** the in-degree histogram (differs in 52 of 455 classes for r <= 8, n <= 16) and the isomorphism type.
- **Isomorphism mostly holds:** the graphs are isomorphic for most n. In my runs (r <= 5, n <= 14) they differed only at these n, each of which is a sum of elements of P = (AC \ {0}) ∪ {r}:
  - r = 3: n = 6, 9, 12
  - r = 4, AC {0}: n = 8, 12
  - r = 4, AC {0,3}: n = 6, 8, 9, 12
  - r = 5, AC {0}: n = 10
  - r = 5, AC {0,4}: n = 8, 12
- **What the difference looks like:** in the n = 6 example, the three rotations of 110110 fall on the single fixed point 111111, while the three rotations of 100100 fall on three different fixed points.
- **New empirical law:** G_B is a permutation of {0,1}^n iff n is not a sum of elements of P. It held on 43176 (word, n) pairs with r <= 12, no exception.

## Attack 2: proof — partial (`proof.md`)
- **Survival lemma, any B (proved):** an occurrence survives a step iff no occurrence starts in the next r positions.
- **Creation lemma, any B (proved):** a new occurrence appears at t iff exactly one occurrence starts in [t+1, t+r], at t+k with k a period of B, and x reads b_1..b_{k-1} ¬b_k on t..t+k-1. The proof is a short parity argument on rotations of the period block. Machine check: 0 violations of either lemma.
- **Reduction, any B (proved):** cycle membership, cycle length and height of x are functions of its occurrence history. So (H) implies the claim except for the count of states without preimage.
- **Unbordered B, AC = {0} (proved in full, about 1.5 pages, elementary):** the state space splits into three parts.
  - Fixed points, counted by Guibas–Odlyzko.
  - A set on which G is a bijection built from independent binary counters (chains ..B~ B~ B, where B~ is B with its last bit flipped). The number of states with each chain shape is a(g) − a(g−r) per gap, where a counts B-avoiding words.
  - Only when n = Mr: r(2^M − 1) wrapped states on which G acts as δ → δ + σδ on Z_2^M.
- **Consequences for unbordered B:** all statistics depend only on (r, n); G_B is a permutation iff r ∤ n; the number of states without preimage is r·2^(n/r − 1) when r | n. The leaf formula and the permutation criterion matched all 12176 unbordered (word, n) pairs with r <= 12; the leaf count is also right at r = 4, n = 28 (256).
- **Bordered B (not proved):** chains then have steps in P, can branch, and an element can be an occurrence without its successor being one. I expect the same method to work in a few pages but did not do it.

## Attack 3: prior art — none for the statement; the family is classical
- **arXiv** (logged qids c47baaef422f, c249c445dd6a, cd03bbb70209, 904a93e5153b, 9858f6ac5250, 62f7cc0ad634, a978fd6ac34a, 862f63b24e31, 2fdcdfcc59cb, 50fb7ea58536, 4cf208a3c9b6, 74dccfd7b3be): phrasings covered Coven aperiodic CA, "Coven cellular automata", block maps and entropy, autocorrelation with periodic points, odometers, Guibas–Odlyzko with CA, toggle and cycle lengths, correlation polynomial, almost equicontinuous. The only hits were Coven–Pivato–Yassawi, "Prevalence of odometers in cellular automata" (math/0511030), and Coven–Yassawi, "Embedding odometers in cellular automata" (0908.0477). Both concern left-permutive CA and odometer orbit closures; neither mentions autocorrelation classes or ring statistics.
- **Web** (logged via `log_external`: 33261ee945c5, 559c8eef0514, 02f7c60bbf4e, b6beaeddffe2, 805c4d5d6570, 4cf0c4a849aa, d342c167dbde, c734097ebef9, 8e9668630809): found Coven 1980 (entropy log 2, aperiodic B) and Blanchard–Maass 1996 (equicontinuity points, aperiodic B). Nothing on bordered B or "same autocorrelation".
- **Unread candidate:** Coven–Hedlund, "Periods of some nonlinear shift registers", JCTA 27 (1979) 186–197, studies exactly these block maps as shift-register feedback functions. ScienceDirect and AMS returned 403, so I could not read it. It is the most likely home of the unbordered case.
- **OEIS local snapshot:** leaves, cyclic-state and cycle-count sequences for B = 10, 11, 100, 101, 111, 1000, 1001 gave no hits; fixed-point counts for 100 and 1000 also gave none (all qids are in `verdict.json`). Only the Lucas numbers matched, for fixed points of 11.

## Verdict
SURVIVES, in reduced form. The unbordered half (AC = {0}) is now a lemma with a short proof and is probably in or near Coven–Hedlund 1979. What survives is the statement for bordered words, best restated as (H). The hunter's remark that "the argument cannot be a conjugacy" should be softened: the graphs are isomorphic except when the ring closes up a chain of copies of B.

Effort: attack 1 thorough (two independent implementations, beyond the stated range in both r and n, finer statistics located); attack 2 real but incomplete (two general lemmas, a full proof for AC = {0}, bordered case open); attack 3 moderate (12 arXiv queries, 9 web lookups, 24 OEIS lookups, key 1979 paper unread).

## How it could still be wrong
- A counterexample for bordered B beyond r <= 14 or n <= 28 is possible but unlikely: (H) is position-exact and held everywhere, and the permutation criterion fits 43176 cases.
- More likely, the bordered case has a proof of the same kind that I did not finish, which would make the verdict PROVED or TRIVIAL.
- Coven–Hedlund 1979 or Blanchard–Maass 1996 may contain enough to make the claim a corollary; neither was read in full.
- The (H) check uses a finite horizon of 4n steps and a 64-bit hash. The n >= 23 runs cover only r <= 5.
