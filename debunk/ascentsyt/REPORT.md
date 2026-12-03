# Debunk report: S3-0051 (claim tag `ascentsyt`)

(Saved by the coordinator from the debunker's hand-back message; the debunker's own file write was blocked by the harness.)

## Restatement

A word `w_1 ... w_n` of non-negative integers is an ascent sequence if `w_1 = 0` and `w_i <= 1 + asc(w_1 ... w_{i-1})` for `i >= 2`. Let `a(n)` be the number of ascent sequences of length `n` such that

* there is no `i` with `w_i < w_{i+1} < w_{i+2}` (consecutive pattern 012), and
* there are no `i` and `k >= i+2` with `w_i < w_k < w_{i+1}` (vincular pattern 02-1: a later letter strictly between the bottom and the top of an earlier ascent).

Claim: for every `n >= 1`, `a(n)` equals the number of standard Young tableaux with `n` cells and at most 5 rows (A049401: 1, 2, 4, 10, 26, 75, 225, 715, 2347, 7990, ...). Stated evidence: n <= 16.

## Attack 1: counterexample

No counterexample. The claim holds for every n I reached, and by Attack 2 for all n. All code was written from the statement before I read the hunter's check.

| Method | Range | Result |
|---|---|---|
| `brute.c` mode 0: enumerate every ascent sequence, test each finished word naively | n <= 14 | equals A049401 |
| `brute.c` mode 1: depth-first search with prefix pruning, naive pattern test | n <= 18 | equals A049401 (a(17) = 77233517, a(18) = 304423574) |
| `attack1.py`: exact DP over (allowed values below the last letter, allowed values above it, was the last step an ascent), O(n^2) states | n <= 1000 | equals the OEIS b-file of A049401 and the Gouyou-Beauchamps formula for all 1 <= n <= 1000 |

A049401 was computed independently of OEIS data three ways, and all agree with each other and with `a(n)`:

* adding one cell at a time to shapes with at most 5 rows, n <= 150;
* the hook length formula summed over partitions with at most 5 parts, n <= 45;
* the formula `sum_k C(n,2k)(C_k C_{k+2} - C_{k+1}^2)`, n <= 1000.

The DP agrees with the brute force on the whole overlap (n <= 18), so the state reduction is not what produces the agreement.

Edges and siblings (`siblings.log`, `runs_blocks.py`, `sets.py`):

* **02-1 alone:** 1, 2, 5, 15, 52, 202, 859, ... equals A108304 (set partitions with no 3-crossing) for n <= 300, checked against the Bousquet-Mélou–Xin recurrence. The sibling statement in your notes holds.
* **0123 (consecutive) with 02-1:** 1, 2, 5, 14, 46, 165, 634, 2597, 11143, 49745, ... is not in the OEIS snapshot. It matches "3-noncrossing set partitions with all blocks of size <= 3" up to n = 8 and fails at n = 9: 11143 against 11144 (3-noncrossing) and 11157 (3-nonnesting). So the claim is not one case of a general "increasing runs of length <= r match blocks of size <= r" rule.
* **Symmetric variants:** 012 with each of 1-02, 20-1, 1-20, 12-0, 0-12, 10-2, 21-0, 01-2, 2-01, 2-10, and with classical 021: none gives A049401. Only 02-1 does.
* **Not the known 210 result:** the 02-1-avoiders are a different set from the classical 210-avoiders from n = 5, and with 012 added the counts differ (26 against 27 at n = 5).
* **Refinement:** the number of such sequences with exactly `k` ascents is `C(n,2k)(C_k C_{k+2} - C_{k+1}^2)`; checked for n <= 40 and proved in Attack 2.

## Attack 2: short proof

Found. The full proof is in `proof.md`, about one page and elementary. Every step is machine-checked on small cases in `verify_proof.py`.

1. **Cores.** Since no two ascents are consecutive, a sequence with `k` ascents has `2k` distinct letters that are ascent bottoms and tops. This subword (the core) is itself an avoiding sequence of the form `b_1 < c_1 >= b_2 < c_2 >= ... < c_k`.
2. **Fibres.** Each core is the core of exactly `C(n,2k)` avoiding sequences of length `n`. The remaining letters form weakly decreasing runs through the values still allowed. The fibre's generating function is `q^(2k)/(1-q)^E`, and bookkeeping of the allowed values gives `E = 2k+1` whatever the core is.
3. **Counting cores.** After each ascent, record `x` = allowed values below its bottom and `z` = `x` plus allowed values above its top. Cores become exactly the sequences with `(x_1,z_1) = (0,1)`, `0 <= x' <= x+1`, `x' < z' <= z+1`. These are pairs of Dyck paths of semilength `k`, one weakly below the other, counted by `C_k C_{k+2} - C_{k+1}^2` (Lindström–Gessel–Viennot; A005700).
4. **Tableaux.** So `a(n) = sum_k C(n,2k)(C_k C_{k+2} - C_{k+1}^2)`, which is Gouyou-Beauchamps' formula for tableaux with at most 5 rows (European J. Combin. 10 (1989) 69–82; Stanley EC2, Exercise 7.16(b); quoted in Mishna, arXiv:1805.08130, and in the A049401 entry).

Machine checks of the proof:

* for n <= 12, every core has exactly `C(n,2k)` preimages, checked core by core by brute force from the definition;
* for k <= 6, cores map bijectively onto the `(x,z)` sequences, and the number of nested Dyck pairs equals the determinant;
* the `(x,z)` rule gives `C_k C_{k+2} - C_{k+1}^2` for k <= 60.

The proof rests on one external theorem, Gouyou-Beauchamps' formula for `y_5(n)`. I did not reprove it; I checked it against a direct tableau count for n <= 150.

`proof.md` also sketches (not needed for the theorem, and not written out as a proof) why 02-1 alone gives A108304: the same state gives the generating tree of 3-nonnesting set partitions under insertion of the largest element.

## Attack 3: prior art

Not found. The nearest work is Lin and Yan, "Vincular patterns in inversion sequences", Appl. Math. Comput. 364 (2020) 124672. It enumerates inversion and ascent sequences avoiding one vincular pattern of length 3, and is cited in the A108304 entry. I could not read its full text (paywall, no arXiv version). Its abstract and the citing papers I read mention no pair of patterns and no tableaux, so I cannot say whether it contains the single-pattern statement "02-1 alone gives A108304".

Queries (53 logged under S3-0051 in `ledger/queries.jsonl`; ids in `verdict.json`):

* **OEIS snapshot lookups:**
  * the claim's sequence: A049401, defined by tableaux; the entry does not mention ascent sequences, vincular or consecutive patterns;
  * 02-1 alone: A108304; the entry cites Duncan–Steingrímsson, Mansour–Shattuck, Conway et al. and Lin–Yan;
  * the 0123 and 01234 siblings, 012 alone, 012 with 20-1, 012 with 12-0: no hits;
  * the core counts: A005700, no mention of ascent sequences.
  * A049401 and A108304 were read in full. For A005700 I ran a keyword check on the fetched entry and did not read it in full.
* **OEIS web searches:** `"ascent sequences" tableaux`; `"ascent sequences" avoiding vincular`; `ascent sequences avoiding 012 consecutive`; `"ascent sequence" "Young tableaux"`; name search `ascent sequences?.*(avoid|contain)` (10 entries, none relevant).
* **arXiv (24 queries):**
  * "ascent sequences" combined with each of: vincular; "Young tableaux"; "consecutive patterns"; "consecutive pattern"; "3-noncrossing"; "3-nonnesting"; "pairs of patterns"; involutions avoiding; "bounded height"; matchings pattern; "Dyck paths" "non-crossing"; "noncrossing Dyck paths"; "generalized patterns"; "dashed patterns"; pattern tableaux; "3-noncrossing" matchings; avoiding "set partitions"; "up-down"; "A049401"; "Gouyou-Beauchamps";
  * "pattern-avoiding ascent sequences";
  * authors Zhicong Lin and Sherry Yan;
  * title "Vincular patterns in inversion sequences".
* **Web:** six searches (Lin–Yan; ascent sequences with tableaux, bounded height, double ascents, 3-noncrossing; the Gouyou-Beauchamps formula). Pages read:
  * Lin–Fu arXiv:2003.11813;
  * Auli–Elizalde arXiv:2003.11533;
  * Yan–Lin arXiv:1912.03674;
  * Baxter–Pudwell arXiv:1406.4100 (classical patterns only, 16 pairs, no A049401);
  * Chen–Lin arXiv:2112.04115;
  * the Semantic Scholar record of Lin–Yan.
* The OEIS b-file of A049401 was downloaded for the n <= 1000 comparison.

I could not identify a classical parametric family the claim belongs to. The natural family (run length <= r against block size <= r) is false for r = 3.

## Verdict

`TRIVIAL`, in the protocol's sense: the claim is true and has a short elementary proof (one page, written out in `proof.md`). It becomes a proved proposition, a corollary of Gouyou-Beauchamps' formula, with the refinement `#(length n, k ascents) = C(n,2k)(C_k C_{k+2} - C_{k+1}^2)`.

It is not trivial in the sense of a generic reason: the proof needs a specific encoding, the statement was not found in the literature, and its nearest sibling is false.

Effort: Attack 1 exhaustive to n = 18 and exact to n = 1000. Attack 2 complete. Attack 3 about 50 logged queries, with one relevant paper unread.

## How it could still be wrong

* **An error in the proof.** Each step is machine-checked on small cases (n <= 12, k <= 6, and k <= 60 for the counting rule), and the conclusion is checked to n = 1000. An error would have to be in the write-up, not the statement.
* **The external theorem.** `y_5(n) = sum_k C(n,2k)(C_k C_{k+2} - C_{k+1}^2)` is quoted from Gouyou-Beauchamps and Stanley. I confirmed it only numerically, by direct tableau count for n <= 150.
* **Prior art missed.** Lin–Yan (2020) was not readable. A paper on pairs of generalised patterns in ascent sequences could exist under terminology I did not search.
