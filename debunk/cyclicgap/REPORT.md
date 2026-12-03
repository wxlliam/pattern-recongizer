# Debunk report: cyclicgap (ledger S1-0001)

(Saved by the coordinator from the debunker's hand-back message; the debunker's own file write was blocked by the harness.)

**Verdict: TRIVIAL.** The identity is true and the hunter's proof is correct, but it is a routine corollary of the Xiong-Keith theorem (2019) by the method Russell published in 2023, and its best-known instances (including the headline example) are already in print. The hunter's claim that only m = 2 cases were in the literature is wrong.

## Restatement

Fix m >= 2, M = mK, r_0 = 0, and r_1..r_{m-1} with 1 <= r_j <= M-1 and r_j = j (mod m). Put D(a, b) = (r_a - r_b) mod M in [0, M-1].

- **A(n):** partitions pi_1 >= ... >= pi_l > 0 of n such that, with pi_{l+1} = 0, pi_j - pi_{j+1} >= D(pi_j mod m, pi_{j+1} mod m) for every j <= l. For equal classes D = 0.
- **B(n):** partitions of n into parts that are multiples of m or congruent to some r_j mod M.
- **Claim:** A(n) = B(n), i.e. sum A(n) q^n = 1/((q^m;q^m)_inf prod_j (q^{r_j};q^M)_inf).

## Attack 1 (counterexample): failed

Own code, written from the statement before reading any hunter code.

- **Literal enumeration:** all partitions, n <= 26, 213 parameter sets (m = 2..5, K = 1..4; all r, or 40 random r per (m, M)). A = B, and both agree with an independent DP.
- **DP over (sum, largest part), exact integers:** 196 parameter sets to n = 400, A = B everywhere. These cover m = 2..7, K in {1,2,3,5,8}, with all-minimal, all-maximal, decreasing and random r, plus (2,200,(199)), (2,200,(1)), (3,300,(298,2)), (3,600,(1,599)). The stated evidence was 65 instances to n = 300.
- **Edges:** M = m makes the conditions vacuous, so A = p(n) = B trivially.
- **Siblings:** every hypothesis is needed, so the statement is sharp.

| Violated hypothesis | Example (m, M, r) | First failure |
|---|---|---|
| r_j = j mod m | (3, 6, (2,1)) | n = 1 |
| r_j = j mod m | (3, 6, (1,3)) | n = 5 |
| m divides M | (3, 7, (1,2)) | n = 8 |
| m divides M | (2, 5, (1)) | n = 7 |
| r_j < M | (2, 4, (5)) | n = 5 |
| r_0 = 0 | (2, 4, r_0 = 2, r_1 = 1) | n = 3 |

- **Refinement found on the way:** for each j, the number of parts = j (mod m) on the A side is jointly equidistributed with the number of parts = r_j (mod M) on the B side (six parameter sets, n <= 24).

## Attack 2 (proof audit): correct, complete up to one-liners, short

Each step of `areas/partitions/proofs/S1-0001.md` was checked numerically with `audit_proof.py`:

1. **Gap decomposition m_j = g_j + m t_j:** correct, because g_j = m_j mod m when r_c = c mod m and m | M. Checked on every admissible partition of n <= 24 for 81 parameter sets, including injectivity and the factorisation sum A q^n = W/(q^m;q^m)_inf, with W computed by direct enumeration.
2. **Abel summation** sum j g_j = sum R_j + M sum_{ascents} j: correct on the same data.
3. **MacMahon step** (ascent-position sum over rearrangements is the Q-multinomial): correct for alphabets of size 3, 4, 5 and lengths up to 8, 6, 5.
4. **Limit and Euler product:** W = prod 1/(q^{r_i};q^M)_inf checked to n = 60 for 81 parameter sets.

Gaps, none substantive: the converse direction needs "the constructed pi_j is = R_j = rho_j (mod m)" by telescoping (not written); which index is the last part is not written; MacMahon's theorem is for descents and the passage to ascents is only hinted; "appending a 0 creates no ascent" is only hinted; the stabilisation bound sits in a parenthesis; disjointness of the B-side classes is not stated.

The proof is about 15 lines, using conjugation, telescoping, MacMahon's maj theorem and Euler's expansion. A full write-up with the gaps closed is in `proof.md`.

**Shorter, more transparent form** (`proof.md`, Steps 1-3a): an admissible partition is, uniquely, a "minimal" partition plus a partition into multiples of m inserted into the gaps; the minimal partitions are exactly the M-flat partitions (all gaps and the smallest part < M) whose parts lie in the classes {0, r_1..r_{m-1}} mod M; and "M-flat with u_i parts = i mod M <-> partitions with u_i parts = i mod M and none = 0 mod M" is the Xiong-Keith theorem. With that theorem as a black box the proof is 8 lines. The restricted Xiong-Keith statement was verified numerically (ten (M, S) pairs, n <= 26, refined by residue counts).

## Attack 3 (prior art): corollary of published theorems; main instances published

All four papers below were read from the PDFs.

- **Xiong-Keith**, Ramanujan J. 49 (2019) 555-565, arXiv:1608.03635, Theorem 2: "the number of partitions of n with the alternating sum type (Σ1, ..., Σm−1) is equal to the number of partitions of n with Σ1 parts congruent to 1 modulo m, ..., Σm−1 parts congruent m − 1 modulo m" (left side: parts repeated at most m−1 times).
  - Conjugate form, as quoted by Konan (arXiv:2002.00300, Theorem 1.2): "the number of m-flat partitions of n with u_i parts congruent to i mod m is equal to the number of m-regular partitions of n into u_i parts congruent to i mod m."
  - Taking modulus M and u supported on {r_1..r_{m-1}} gives exactly the word identity W of the hunter's proof. Konan's Theorem 2.8 is the coloured generalisation.
- **Dousse-Konan**, arXiv:1911.13189, Proposition 3.6: a bijection between grounded partitions with differences >= an energy and (flat partition) x (ordinary partition). This is step 1 of the hunter's proof, stated for crystal energies, but the argument is general.
- **Russell**, "A refinement of and a companion to MacMahon's partition identity", Electron. J. Combin. 32(1) (2025), arXiv:2307.16753 (a title the hunter listed but did not read). It uses exactly this method (Xiong-Keith, then re-inserting the parts divisible by m by conjugation):
  - Theorem 1/7 (MacMahon 1916): no consecutive parts and no 1s <-> parts = 0,2,3,4 mod 6. This is the instance (m, M, r) = (3, 6, (4, 2)); verified to n = 30, OEIS A007690.
  - Theorem 3/9: parts = 0,1,3,5 mod 6. This is the instance (3, 6, (1, 5)); verified to n = 30, OEIS A096981.
  - Theorem 8: a 3-colour identity with generating function 1/((q;q)(Aq;q^2)(Cq;q^2)). The headline example (3, 6, (1, 2)) is its dilation k_a -> 3k-2, k_b -> 3k, k_c -> 3k-1, verified to n = 30. By the same reasoning its dilations give the other (3, 6, r) instances; (4,5) was worked by hand only.
  - Theorem 10 (Andrews 1967, refined): parts even or = 2r+1 mod 4r+2. This is the instance (2r+1, 4r+2, r_j = the even residue = j mod 2r+1), an infinite subfamily with m >= 3; verified for r = 2 to n = 30.
- **Uncu**, arXiv:2602.15232, Theorems 4.1 and 5.1: weighted-words proofs of the same 3-colour identities, modulus 6 only (skimmed).

Not containing the family, from abstracts only: Fu-Sellers (EJC 2014), Nyirenda-Mugwangwavari arXiv:2201.03015, Chen-He-Huang arXiv:2508.11766, Kanade-Nandi-Russell arXiv:1902.00790, and the "parts separated by parity" literature.

**The hunter's novelty statement was wrong in two ways.** MacMahon and Andrews 1967 are not only m = 2 cases: MacMahon is (3,6,(4,2)) and Andrews is (2r+1, 4r+2, ·). And the m = 3, M = 6 case, including the headline example, is covered by Russell's Theorem 8.

**Not found:** the general (m, M, r) statement written out verbatim.

**Not checked against the texts:** Andrews's 1967-69 Schur-type papers, The Theory of Partitions ch. 7-8, MacMahon vol. 2 itself, Alladi-Gordon, Bressoud, Pak's survey, Stockhofe's thesis.

**OEIS:** local snapshot, 14 instance sequences, 40 terms each, with shifts. Hits only for known instances: (3,6,(4,2)) and (2,6,(3)) -> A007690; (3,6,(1,5)) -> A096981; (5,10,(6,2,8,4)) -> A147783. No hit for (3,6,(1,2)), (3,6,(4,5)), (2,4,(1)), (2,4,(3)), (2,6,(1)), (3,9,·), (4,8,·), (3,12,(1,2)). Two OEIS web searches returned empty results; that is not a confirmed absence.

**Queries:** 36 arXiv queries, 5 OEIS name searches, 4 web searches and 4 paper reads; all 64 are logged with candidate S1-0001, and `verdict.json` lists 63 of the ids (the last web search, 60eb404d28c8, is logged but missing from the file).

## Verdict: TRIVIAL

- **Why trivial:** the general family follows from Xiong-Keith by the same two moves Russell used: restrict the residue support, then insert the multiples of m into the gaps. A working partition theorist who knows those papers would call it a routine exercise. Without them it is a 15-line argument from MacMahon's maj theorem.
- **Why not KNOWN:** only because the general parametric statement was not found verbatim.
- **What it is worth:** at most a remark of the form "Russell's method gives, for all m | M and r_j = j mod m, ...", citing Xiong-Keith, Konan and Russell.

## How it could still be wrong

- TRIVIAL rather than KNOWN rests on a negative search. A paper stating the full family may exist, for example among works citing Russell or Konan, or in Keith's thesis.
- Someone who counts "corollary of a 2019 theorem via a 2023 technique, general statement not in print" as publishable would label it PROVED-NONTRIVIAL. The debunker judged the proof too short and the method too exactly Russell's for that.
- Xiong-Keith was used in Konan's flat-partition restatement. The equivalence is one line of conjugation, the restricted statement was verified numerically, and `proof.md` Step 3(b) proves it independently.
- Numerics are exact integers: two independent methods to n = 26, one (DP) to n = 400.
