# S1-partitions: partition identities of sum-side = product-side type

Strategy `S1-partitions`, ledger ids S1-0001..S1-0033. Commands run from the repo root.

(Saved by the coordinator from the hunter's hand-back message; the hunter's own file write was blocked by the harness.)

## Summary

- Ledger: 33 candidates: known 13, lemma 10, weak 4, duplicate 3, killed 3, **survivor 0**. Truth: Proven 25, Tested to N 5, Refuted 3. Novelty: Known 21, Not found by us 12.
- CPU: 678 s logged by `budget` for the grid runs (includes re-runs), plus roughly 300 s of unlogged analysis and holdout scripts; about 16 CPU-minutes, one core. Wall time about 54 of 80 minutes.
- Both candidate survivors were proved during write-up, so by protocol step 4 they are `lemma` / `Proven`. They are still the main results: three proved parametric families whose statements were not found in OEIS or arXiv.

## What was searched

Exact counter for partitions under sliding-window multiplicity rules depending on i mod m (`core.py`), plus a gap-matrix counter with an independent second implementation (`gapdp.py`). 1,781,442 rule sets were screened: counts to n = 30, `periodic_product`, then recomputation to n = 100.

- G1: distinct parts, forbidden differences by residue, m ≤ 5.
- G2/G2b: multiplicity ≤ 2, window 3, m ≤ 3. G3: multiplicity ≤ 3, m ≤ 3. G4: two-coloured, m ≤ 2.
- Complete censuses of all allowed-window sets: K=1 w=2 m=2..6; K=1 w=3 m ≤ 2; K=1 w=4; K=2 w=2 m ≤ 2; K=3 w=2.
- G6: gap depends on position mod p and residue mod m. G7: complete census of gap matrices D[x mod m][y mod m], m ≤ 4 (255,918 matrices).
- About 950k distinct sequences; several hundred distinct Euler products.

## Calibration

All three required theorems were rediscovered (Rogers-Ramanujan, Schur 1926, Göllnitz-Gordon), plus Gordon k=3,4, Bressoud mod 6/10, Capparelli, little Göllnitz, Kanade-Russell mod 9 I1, Hirschhorn mod 16, Rogers mod 20, MacMahon/Andrews 1967 and two Lebesgue dilations. Kanade-Russell mod 12 and Nandi are outside the grids.

## Top results (all Proven, novelty "Not found by us", status lemma)

- **S1-0001, cyclic gap family.** Take m ≥ 2, m | M, and r_j ≡ j (mod m) with 1 ≤ r_j ≤ M−1, r_0 = 0. Partitions whose consecutive parts x ≤ y in different classes mod m satisfy y−x ≥ (r_{y mod m} − r_{x mod m}) mod M (smallest non-multiple of m at least its r) are equinumerous with partitions into parts ≡ 0 (mod m) or ≡ r_j (mod M).
  - Example: m=3, M=6 gives parts ≡ 0,1,2,3 (mod 6).
  - Proof (`proofs/S1-0001.md`): conjugation, Abel summation, MacMahon's major-index theorem, Euler.
  - Reproduce: `.venv/bin/python areas/partitions/check_S1-0001.py 300 40` (65 instances to n=300, 0 failures) and `.venv/bin/python areas/partitions/an_proof.py`.
  - m=2 is S1-0003; its symmetric members are Andrews 1967.
- **S1-0002, linear gap family.** Partitions with y−x ≥ (mK−1)(x mod m) + (y mod m) are equinumerous with partitions into multiples of m plus parts ≡ 1 (mod mK) used at most m−1 times.
  - Example: m=3, K=1 gives parts ≡ 0,1,4,6,7 (mod 9); m=2, K=2 is S1-0004, (−q;q^4)/(q^2;q^2).
  - Proof is ten lines (`proofs/S1-0002.md`): after conjugation the residues are independent.
  - Reproduce: `.venv/bin/python areas/partitions/check_S1-0002.py 300` (30 instances to n=300).
- **S1-0033, typed cyclic family.** As S1-0001, but "strict" classes (consecutive parts of that class differ by ≥ M) contribute (−q^{r};q^M) instead of 1/(q^{r};q^M). Proof via the shuffle theorem for the major index (`proofs/S1-0033.md`).
  - Reproduce: `.venv/bin/python areas/partitions/an_typed.py 200 60`.
- Prior art: OEIS local and web give 0 hits for 7 family sequences; about 14 arXiv queries found only m=2 results (MacMahon, Andrews, arXiv:2307.16753, arXiv:2602.15232). Unread closest titles: arXiv:2201.03015, arXiv:2508.11766. Russell's thesis was not checked in full. The S1-0002 and S1-0033 searches are thin.

## Instructive kills

- S1-0008: a window-3 census rule matched a mod-14 product for 30 terms and fails at n=38 (28 vs 29).
- S1-0009 / S1-0010: gaps depending on position mod 5 mimic the two Rogers-Ramanujan products until n=34 (190 vs 189) and n=40 (238 vs 237). 30 terms is not enough for these grids.

## Lemma classes that explain almost everything else

Order-1 ideals, residue/colour decoupling, binary-digit decoupling of multiplicities, rescaling, merging forced pairs, part-count-preserving twists (`proofs/lemmas.md`). All 1,900 cross-rule equinumerous clusters in G1 stay equal when refined by number of parts, so there are no `bijection_hint` candidates.

## Leads not chased

- S1-0032: about 24 mixed m=3 gap matrices and 37 m=4 hits hold to n=300 / n=100 but were not classified. Example: [[0,4,2],[2,0,4],[4,2,6]], smallest part ≥ 2, gives parts ≡ 0,2,3,6,8,9,10 (mod 12). All are provable in principle through the transfer sum in lemma 5; some are probably S1-0033 with other boundary conditions.
- One unidentified G1 hit: D=[{2},{},{13}] gives parts ≡ 1,3,7,9,10 (mod 12).
- 115 census hits for K=1, w=2, m=6 and 40 hits in g3_m3 were not inspected.
- S1-0006 (chain-sum form) is still labelled Tested.
- S1-0028 (two-colour rule = Göllnitz-Gordon × little Göllnitz) has no written proof.

## Engine issues

- `oeis.lookup_local` only matches contiguous runs.
- `arxiv.search` returns off-topic results for long queries, and PDFs cannot be parsed by the fetch tool.
- `periodic_product` needs about 3 periods, so moduli ≥ 12 need n ≈ 100.
- There is no built-in order-1 / decoupling detector.
- `budget` double-counts re-runs in `raw_hypotheses` (2.57M logged vs 1.78M distinct).

## Files (all under `areas/partitions/`)

- Proofs: `proofs/S1-0001.md`, `proofs/S1-0002.md`, `proofs/S1-0033.md`, `proofs/lemmas.md`
- Evidence scripts: `check_S1-0001.py`, `check_S1-0002.py`, `an_proof.py`, `an_typed.py`, `gapdp.py` (CLI reproduce command for the gap-matrix entries), `kill_g7.py`, `calibrate.py`
- Ledger writers: `record.py`, `record2.py`
- Cross-area sequences: `sequences.jsonl` (2,032 sequences), built by `build_sequences.py`
- Grids: `grid.py`, `census.py`, `g6.py`, `g7.py`; results in `out/*.json`
