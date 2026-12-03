# Debunk report: fixedpoint (ledger S3-0002)

(Saved by the coordinator from the debunker's hand-back message; the debunker's own file write was blocked by the harness.)

## Restatement

Permutations sigma of [n] in one-line notation. C_n is the set of sigma with
(a) no i < j < k such that sigma(i) > sigma(j) > sigma(k) (classical 321), and
(b) no i such that sigma(i) < sigma(i+2) < sigma(i+1) (consecutive 132).

Claim: for every n >= 1, the sum over sigma in C_n of #{i : sigma(i) = i} equals |C_n|. That is, a uniformly random member of C_n has exactly one fixed point on average. Both sides are said to be 1, 2, 4, 9, 23, 63, 178, 514, 1515, 4545, 13827, 42540, 132124, 413741 for n = 1..14.

## Attack 1: counterexample

None found; the claim is true (see Attack 2). All computed with the debunker's own code, written before looking at the hunter's check.

- **`brute.py`** (all n! permutations, patterns tested naively), n <= 9: count = fixed points = 1, 2, 4, 9, 23, 63, 178, 514, 1515.
- **`brute2.py`** (definition-level DFS, prunes on the prefix only), n <= 14: count and fixed points both equal the 14 stated values. `brute2.log` also has the fixed points by position.
- **`dp.py`**, a different method. The standard Dyck-word encoding of 321-avoiders (record -> U^k D, non-record -> D) turns fixed points into hills and a consecutive 132 into a factor DDU^kDD or (hill)U^kDD. A 5-state letter-by-letter automaton carries (number of words, total hills) in exact integers. It agrees with brute force for n <= 14 and gives count = fixed points for every n from 1 to 3000 (`dp_3000.log`; c_3000 has 1621 digits).
- **`algebra.py`**: the series from the cubic equation of the proof agrees with the DP (count and hill total) for all n <= 1000.
- The hunter's check (`areas/patterns/check_S3-0002.py`), run afterwards, passes and prints the same numbers to n = 13.

Edges and siblings:

- **By position.** #{sigma in C_n : sigma(k) = k} = c_(k-1) * b_(n-k), where b_m is the number of members of C_m not starting with a descent (1, 1, 1, 2, 6, 17, 46, 128, 372, ... = A102403). Checked against brute force for n <= 14. The vector is not symmetric and is not c_(k-1) c_(n-k).
- **Av(321) alone and Av(132) alone.** Total fixed points = Catalan(n) (known; reproduced for n <= 11).
- **Av(321) + one consecutive pattern of length 3** (n <= 11, `siblings.log`). Equality holds for 132 and for 213 (its reverse-complement, the same statement mirrored). It fails at n = 3 for 123 (count 4, fixed 2) and for 231 and 312 (count 4, fixed 5; the counts there are Motzkin numbers).
- **Av(321) + one consecutive pattern of length 4 or 5** (n <= 11 and 12; `siblings.log`, `siblings5.log`). Equality holds only for 1342, 3124, 13452 and 41235. Every other pattern fails by n = 7.
- **Family.** So the claim is the k = 3 member of "Av(321) + consecutive 1 3 4 ... k 2". A DP for general k (`dp_family.py`, validated against the brute-force counts) gives equality for k = 3..9 and all n <= 400. Not proved for k >= 4.
- **Av(132) (classical) + one consecutive pattern of length 3 or 4.** Equality always fails by n = 5. So the statement is not true "for everything".

## Attack 2: proof

Proved. Full proof in `proof.md`: about one page after the standard encoding, using only the Dyck-word encoding, factorisation into primes and generating functions. No computer algebra is needed. Outline:

1. **Encoding.** For sigma avoiding 321, a non-record is always the smallest unused value. Write U^k D for a record that raises the running maximum by k, and D for a non-record. Then sigma(i) = i iff block i is a hill UD on the axis. Also, sigma(i) sigma(i+1) sigma(i+2) is a consecutive 132 iff the three positions have types (non-record or fixed point, record, non-record). Sum components correspond to prime factors.
2. **Reduction.** Let C, F, A, B be the generating functions of the class, of the fixed-point totals, of the sum-indecomposable members, and of the members not starting with a descent.
   - A fixed point splits sigma as alpha + 1 + beta with alpha in C and beta in B, so F = x C B.
   - The first component is arbitrary and the rest must not start with a descent, so C = 1 + A B.
   - Hence F = C - 1 is equivalent to A = x C: the number of indecomposable members of C_n is |C_(n-1)|.
3. **Indecomposables.** An indecomposable member is U P D, and it is in the class iff P is "weakly good and does not end with (non-hill prime)(hill)". Split indecomposables into the hill (x), those starting with a descent (s) and the rest (t). Peeling the first prime of P gives
   - s = x^2 + s (x + t)
   - t = x (s + t) + t (x + t)

   With B = 1/(1 - x - t) these read s = x^2 B and t = x (s + t) B, so A = x + s + t = x (1 + A B) = x C.

Every lemma is machine-checked on all Dyck words of semilength <= 11 (`verify_lemmas.py`, `verify_lemmas.log`), and the final identity by sympy (`algebra.py`).

By-products: C = 1/(1 - x B) = B + x^2 B^2. B satisfies the cubic listed in OEIS A102403 and C the cubic listed in A135307, so the proof also reproves |C_n| = A135307(n).

What the proof does not give is a closed-form bijection. The natural map U P D -> P is not a bijection onto C_(n-1); its image is a different set of the same size. For example UD.UUDD = 132 is in the image but not in the class, and UUDD.UD = 213 is in the class but not in the image. The equality of sizes comes out of the two decompositions in step 3.

## Attack 3: prior art

Not found for the fixed-point identity. The count half is known.

- **OEIS local snapshot** (`prior_oeis.py`): c_n -> A135307 (Dyck paths with no UDDU), the only hit. b_n -> A102403 (Dyck paths with no ascent of length 2), the only hit. By-position triangle, the weakly-good class, sibling fixed-point sequences: no hit or unrelated hits (Motzkin A001006 for the 231/312 sibling counts; A002026 for their fixed-point totals). Name searches: UDDU; 321.*consecutive; consecutive.*321; fixed points.*321; 321-avoiding.*fixed; avoid.*321.*132; 1-32|13-2.
- **A135307 and A102403 read in full** (`prior_oeis2.out`). Neither mentions fixed points, hills, 321-avoiding permutations or consecutive patterns. They cross-reference each other (Adamson's production matrix) and both link Egge and Rubin, arXiv:1508.05310 (threads of snow leopard permutations), which is about other objects.
- **OEIS web keyword searches** (7, `prior_oeis3.out`): nothing relevant.
- **arXiv API, 19 phrasings** (`prior_arxiv.out`, and the last five in `ledger/queries.jsonl`). Relevant hits: Elizalde, math/0212221 (fixed points and excedances, classical patterns only); Hoffman, Rizzolo, Slivken, arXiv:1607.08742 (fixed points of 321-avoiders); Barnabei, Bonetti, Silimbani, arXiv:0904.0079, and Barnabei et al., arXiv:1902.02213 (consecutive patterns in 312-avoiding and in vincular classes; no fixed points).
- **Web search, 8 queries** (logged with `log_external`), plus a read of arXiv:1809.01384 through ar5iv. These additionally surfaced Elizalde, math/0311211 (multiple classical patterns with respect to fixed points and excedances), and Pan, Qiu, Remmel, arXiv:1809.01384.
  - Pan, Qiu and Remmel, "Counting consecutive pattern matches in S_n(132) and S_n(123)", Theorem 2: setting x = 0 and y = 1 in the generating function for consecutive 231-matches over S_n(123) gives coefficients "{1,1,2,4,9,23,63,178,514,...} which is entry A135307 in the OEIS". That quotation is as relayed by the fetch tool's summary; the raw page text was not seen.
  - Reversing permutations turns S_n(123) with no consecutive 231 into S_n(321) with no consecutive 132, so |C_n| = A135307(n) is in the literature.
  - The first 100000 characters of the ar5iv text, which is all that was read (the last quarter was not), do not mention fixed points; reversal does not preserve them.
- **Classical family check.** "Total fixed points = class size" is classical for Av(321) and Av(132) (Elizalde; sum_k C_(k-1) C_(n-k) = C_n). The present claim is that identity with a twisted second factor (c_(k-1) b_(n-k)), not a specialisation of it.

All 52 query ids are in `verdict.json`.

## Verdict

TRIVIAL.

The claim is true for all n and has a short elementary proof (`proof.md`), so it becomes a lemma: "in Av(321, consecutive 132) the sum-indecomposable members of size n are equinumerous with the class at size n - 1; hence the fixed-point total equals the class size, and the fixed points at position k number c_(k-1) b_(n-k)". The count half was already known (Pan, Qiu, Remmel). The fixed-point half was not found in print.

How hard: Attack 1 to n = 3000 by an exact DP that does not use the proof's decomposition (it does share the encoding), plus two brute-force programs to n = 14. Attack 2 succeeded. Attack 3: 52 logged queries.

Judgment call on the label: the proof is about a page and uses only first-return decompositions, which is why TRIVIAL was chosen over PROVED-NONTRIVIAL. It is not a one-line symmetry: the obvious bijection fails and the proof needs six small lemmas. If TRIVIAL is reserved for immediate consequences of a named theorem, the right label is PROVED-NONTRIVIAL with the same proof.

The natural statement is the family: consecutive pattern 1 3 4 ... k 2 for every k >= 3 (tested k <= 9, n <= 400, not proved for k >= 4), with Av(321) itself as the limit k -> infinity. In block types an occurrence is a window (non-record or fixed point, k-2 records, non-record), so the same argument should adapt with more cases.

## How it could still be wrong

- **An error in the proof.** Every lemma and intermediate identity is checked by exhaustive enumeration for n <= 11, and the claim itself by an independent exact DP to n = 3000. That is evidence, not proof; the written proof has not been read by a second person.
- **Shared encoding.** The DP and the proof share the Dyck-word encoding. The encoding is checked against the raw definition (all permutations for n <= 8, all Dyck words for n <= 11), and the two brute-force programs do not use it.
- **Missed prior art.** It may exist in the unread last quarter of arXiv:1809.01384, in Elizalde's thesis (searched by keyword, not read in full), or in papers on statistics over classes defined by a classical plus a vincular pattern. That would change the label to KNOWN, not the truth of the claim.
- **The family statement for k >= 4 is numerical only.**
