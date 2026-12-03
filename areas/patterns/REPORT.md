# S3-patterns: pattern-avoidance census

Strategy `S3-patterns`, ledger ids S3-0001..S3-0057. Commands run from the repo root.

(Saved by the coordinator from the hunter's hand-back message; the hunter's own file write was blocked by the harness.)

## What was searched

A compiled generator (`census.c`) counts pattern-avoiding objects of six kinds, with vincular patterns (dash = letters need not be adjacent).

| Object type | Pattern sets | Discovery range | Kill stage |
|---|---|---|---|
| Permutations, 12 filters (all, n-cycles, derangements, involutions, one fixed point, two cycles, σ and σ² avoid, σ and σ⁻¹ avoid, all powers avoid, total fixed points / cycles / descents) | 300 singles and pairs of length-3 vincular patterns, 24 classical length-4 singles, 144 length-3 + length-4 pairs, 276 length-4 pairs | n ≤ 10 | n ≤ 11, candidates to n ≤ 16 |
| Permutations whose square or cube avoids | 63 sets | n ≤ 9 | n ≤ 10 |
| Inversion sequences, ascent sequences, restricted growth functions | 1378 sets each (singles and pairs from 52 length-3 vincular word patterns) | n ≤ 9–10 | n ≤ 10–13, candidates to n ≤ 16 |
| Cayley permutations | 1378 sets | n ≤ 8 | hits to n ≤ 10–13 |
| Parking functions as words (added late) | 1378 sets | n ≤ 8 | hits to n ≤ 10 |

- **Main census:** 14,818 classes, 8,669 symmetry orbits (0 orbit mismatches), 8,080 non-boring, 4,274 distinct sequences.
- **Parking functions:** 711 orbits under reversal, 488 distinct sequences.
- **Calibration:** Av(123) and Av(132) give Catalan, Av(1342) gives A022558, 132-avoiding involutions give central binomials, plus eight word and parking checks. All reproduced.
- **Independent check:** a pure-Python brute force sharing no code with the generator re-counted 21 survivor classes to n ≤ 8 with 0 mismatches. Cayley survivors are re-counted to n ≤ 7 inside their own check scripts.

**Raw hypotheses screened.** About 36,900: 4,274 OEIS comparisons, 844 equality clusters, roughly 30,600 within-class filter relations, and 1,199 for parking functions. Of the 844 clusters that agreed on n ≤ 8, 69 split on extension. 120 OEIS matches with non-avoidance names were verified and are listed in `data/unrelated_leads.txt`.

## Counts by status (57)

Survivor 22, weak 12, known 9, killed 9, lemma 5.

| Truth / Novelty | Count |
|---|---|
| Tested to N / Not found by us | 34 |
| Refuted / Not found by us | 9 |
| Tested to N / Known | 7 |
| Proven / Known | 5 |
| Proven / Not found by us | 2 |

## Top survivors

All are Tested to N / Not found by us. Reproduce each with `.venv/bin/python areas/patterns/check_<id>.py`.

| Id | Statement | Tested to | Surplus bits |
|---|---|---|---|
| S3-0051 | Ascent sequences avoiding consecutive 012 and vincular 02-1 = A049401, standard Young tableaux with at most 5 rows | n ≤ 16 | 142 |
| S3-0049 | Ascent sequences avoiding (0-21, 2-1-0) = A254314; inversion sequences avoiding (02-1, 1-0-2) = A254316. Both OEIS entries are defined only by Hankel transform = Somos-4 | n ≤ 15 and n ≤ 13 | 138 |
| S3-0048 | Inversion sequences avoiding (02-1, 1-0-1) = Baxter numbers A001181; a different set from the Martinez–Savage / Kim–Lin Baxter class | n ≤ 13 | 118 |
| S3-0041 | Cayley permutations avoiding (13-2, 2-13) = A059715, multi-directed animals on the triangular lattice | n ≤ 13 | 120 |
| S3-0043 | Cayley permutations avoiding (02-1, 20-1) = A151128(n−1), octant walks | n ≤ 13 | 123 |
| S3-0042 | Cayley permutations avoiding 13-2 = A151498, quadrant walks | n ≤ 12 | 114 |
| S3-0044 | Cayley permutations avoiding (0-0-1, 1-20) = A026671(n−1) | n ≤ 13 | 116 |
| S3-0001 | The number of n-cycles in Av_n(23-1, 32-1) equals the number of involutions of [n−2]; a tested "unique prepend" proof idea is false | n ≤ 16 | 119 |
| S3-0050 | Inversion sequences avoiding (0-21, 10-0) = A121988, multiplihedron vertices, g.f. x·c(x)·c(x·c(x)) | n ≤ 13 | 107 |
| S3-0052 | Inversion sequences avoiding (0-11, 0-12) = A127782(n+1), where A(x) = 1 + x·A(x+x²) | n ≤ 13 | 94 |
| S3-0002 | In Av(3-2-1, consecutive 132), total fixed points = class size | n ≤ 14 | 103 |
| S3-0011 | Derangements in Av(4321, 3421) = A006603 | n ≤ 12 | 71 |

The remaining survivors:
- **S3-0003 to S3-0010** are cross-type equalities absent from OEIS, tested to n ≤ 12. Example, S3-0008: inversion sequences avoiding (0-2-1, 10-2) are equinumerous with Av(1342, 2341, 1423, 4123).
- **S3-0012** matches A207081 across one inversion-sequence class and three restricted-growth-function classes.
- **S3-0045** gives three Cayley classes matching q-series entries, with only two holdout terms.

## Instructive kills

- **S3-0054:** the natural explanation of S3-0051 is "no long rise run ↔ bounded blocks in set partitions without a 3-crossing". It holds for block size 2 to n = 16, but for block sizes 3 and 4 it agrees for n ≤ 8 and fails at n = 9 by exactly 1 (11143 vs 11144, and 16758 vs 16757).
- **S3-0035:** ascent sequences avoiding 1-02 and permutations where σ and σ⁻¹ both avoid 3-21 agree for nine terms, then give 31722 vs 31725.
- **S3-0033:** ascent sequences avoiding (02-1, 10-2) match Catalan for eight terms, then give 4861 vs 4862.
- The other kills in S3-0033 to S3-0040 are similar 8-term coincidences refuted at n = 9 or 10.

## Lemmas (Proven; proofs in `proofs/`)

- **S3-0025:** restricted growth functions sit inside ascent sequences, which explains 556 same-pattern-set equalities.
- **S3-0022:** fixed points of 321-avoiders give Riordan-number derangements.
- **S3-0023:** squares avoiding {231, 321}, by a Frobenius–Schur square-root count.
- **S3-0024:** total descents in Av(23-1, 32-1).
- **S3-0055:** parking functions avoiding (00-1, 11-0) number (n^n−1)/(n−1), by Pollak's circle argument. Any equality-only pattern set cuts the word count by the factor n+1; for example, parking functions with no adjacent equal letters number n^(n−1).

## Leads not chased

- About 100 further verified OEIS matches in `data/unrelated_leads.txt`.
- 93 multi-member coincidences inside the parking-function census.
- 13 cross-type groups were only partly recorded.
- Mesh and bivincular patterns, Cayley and parking patterns of length 4, and refinements by statistics were not searched.
- No proofs or bijections were attempted for the survivors. Several have algebraic generating functions and are flagged "provable in principle" by generating tree or kernel method in their notes.
- All literature was read at abstract or title level only. The 2024–2026 parking-function papers (2404.07958, 2605.24092, 2610.02489) may contain S3-0056.

## Compute

About 40 CPU-minutes on one core (estimated), in about 58 minutes of wall time. The budget shard captures only the recording runs (about 15 s) and logged raw_hypotheses = 35,718 six times because the recorder ran in batches; the true total is about 36,900.

## Engine issues

- `oeis.lookup_local` is too slow for thousands of sequences; the hunter prescreened `cache/oeis/stripped.gz` in one pass and used the logged lookup only for ledger candidates.
- `budget()` cannot account for compiled runs made before recording.
- The validator rejects the substring "new" anywhere in novelty_detail (it tripped on "a new maximum").
- The `kind` field has no value for a parametric family.

## Files (all under `areas/patterns/`)

`census.c`, `checklib.py`, `record.py`, `candidates.py` … `candidates4.py`, `verify_independent.py`, `probe_cross.py`, `analyze.py`, `analyze_K.py`, `write_sequences.py`, `sequences.jsonl` (4,848 sequences), `check_S3-0001.py` … `check_S3-0056.py` (35 files), `proofs/` (7 proofs), `data/unrelated_leads.txt`, `data/analysis_K.txt`.
