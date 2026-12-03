# S2-round: "round" enumerations — report

Strategy `S2-round`, ledger ids S2-0001 … S2-0034, folder `areas/round/`.
All integer claims are exact (python-flint `fmpz_mat.det`, `Fraction`). Run everything from the repo root with `.venv/bin/python`.

(Saved by the coordinator from the hunter's hand-back message; the hunter's own file write was blocked by the harness.)

## Headline

One finding survived, with four faces (S2-0004 … S2-0007):

> **Toeplitz ± Hankel determinants of the central Delannoy numbers D(n) = 1, 3, 13, 63, 321, … are explicit products.**
> With n × n matrices indexed 0..n−1:
>
> | id | determinant | value |
> |---|---|---|
> | S2-0004 | U_n = det[D(\|i−j\|) − D(i+j+1)] | (−1)^n 2^(2n−1) ∏_{k=1}^{n−1} C(4k,2k)/C(2k,k) |
> | S2-0005 | V_n = det[D(\|i−j\|) + D(i+j)] | (−1)^⌊n/2⌋ · 2 · ∏_{m=1}^{n−1} 4(4m−3)!!/((2m−3)!!(2m−1)!!) |
> | S2-0006 | W_n = det[D(\|i−j\|) + D(i+j+1)] | 0 for even n; (−1)^m S_m² for n = 2m+1, S = 2, 40, 13728, …, S_{m+2}S_m/S_{m+1}² = (8m+7)(8m+9)(8m+11)(8m+13)/((4m+3)(4m+5)²(4m+7)) |
> | S2-0007 | X_n = det[D(\|i−j\|) − D(i+j+2)] | −12, 240, −24640, 8456448, …; X(n+2)X(n)/X(n+1)² = (4n+e)(4n+e+4)/((2n+1)(2n+3)), e = 3 (n odd), 1 (n even) |
>
> Consequence (S2-0008, by the general symmetric-Toeplitz splitting T_{2n} = U_n W_n, T_{2n+1} = V_{n+1} X_n / 2): the Toeplitz determinant det[D(|i−j|)]_N = 1, −8, 48, 0, −19200, 1792000, … vanishes exactly when 4 | N.

Labels: **Tested to N = 130** (every n from 1 to 130; discovery range n ≤ 16 for the roundness, n ≤ 44 for the fitted ratio formulas) · **Not found by us**.

What is and is not known about it, as far as we could find:

- The *numbers* are known for two of the four. |U_n|/2^n = 1, 6, 140, 12936, … is OEIS A059488 and |V_n|/2^(2n−1) = 1, 1, 5, 105, 9009, … is OEIS A059490: Kuperberg's 2-enumerations A_UU^(2)(4n;2,1,1) and A_QT^(1)(4n;2) of symmetry classes of alternating-sign matrices ("Symmetry classes of alternating-sign matrices under one roof"). S_m/2^(2m+1) = 1, 5, 429, … and |X_n|/4^n = 3, 15, 385, 33033, … are not in the OEIS.
- The *statement* that a Toeplitz ± Hankel determinant of Delannoy numbers gives these numbers was not found: OEIS (local snapshot + web, terms and keywords), 12 arXiv queries, 2 web searches, Granville's 1989 paper read (it treats Hankel determinants only). All query ids are in the `searches` field.
- It is very likely explainable by an expert: 2-enumeration of ASMs is the free-fermion point (domino tilings of Aztec diamonds), Delannoy numbers count the Schröder-type paths there, and Toeplitz ± Hankel determinants are the natural "reflected" path determinants. We did not find a short proof. Provable in principle by the holonomic ansatz for determinants.
- It is isolated: among 441 Legendre-type sequences [z^n](1+bz+dz²)^n, 42 zoo sequences with derived forms and rescalings, and the ν-transforms, only the Delannoy numbers work (S2-0011). For symbolic x, det[P_|i−j|(x) − P_{i+j+1}(x)] is not a product; x = ±3 is special. P_n(5) looks round up to n = 4 and dies at n = 5 (S2-0012).
- Simplest equivalent object (S2-0009): the Hankel determinants of ν = 1, 4, 8, 40, 96, 504, 1280, 6864, … (ν(2k) = 4^k C(2k,k), ν(2k+1) = 2 C(4k+2,2k+1)); V_n = 2^(2−n) det[ν(i+j)], U_n = (−1/2)^n det[ν(i+j+1)]. The T±H ↔ Hankel equivalence itself is the standard Basor–Ehrhardt identity (arXiv math/0008075).

Reproduce (prints the terms, checks all four formulas and the Toeplitz factorisation):

    .venv/bin/python areas/round/check_S2-0004.py 60     # same for check_S2-0005.py, -0006.py, -0007.py; 130 takes ~5 min

## What was searched

Raw hypotheses screened: **about 48,500** (each = one determinant sequence or one region family, tested for roundness).

| scan | script | size | range | outcome |
|---|---|---|---|---|
| Prong B: 42 sequences × 16 derived × 21 matrix types (Hankel shifts 0–3, a(2i+j), symmetric Toeplitz, H±I, H±T, H+J, one perturbed entry, max, binomial-weighted, …) | `detscan.py` | 14,112 | n ≤ 16 | 626 hits in 324 distinct sequences; all looked up in the local OEIS snapshot |
| Toeplitz ± Hankel on a Legendre-type grid | `toeplitz_hankel.py` | 1,800 | n ≤ 12 | only Delannoy |
| Toeplitz ± Hankel on the zoo with rescalings | `th_zoo.py` | 5,292 | n ≤ 12 | only Delannoy |
| ν-transform Hankel determinants | `nu_scan.py` | 252 | n ≤ 12 | only C(2n,n) and 4^n/(n+1) |
| interleaved products a(n) = b(⌊(n+s)/2⌋)c(⌊(n+t)/2⌋), det[a(2i+j+r)] | `interleave_scan.py` | 2,160 | n ≤ 12 | 96 distinct round instances → one lemma |
| identity + two-index array | `iplus_scan.py` | 810 | n ≤ 12 | only Andrews' binomial case |
| Prong A: domino tilings of polygon regions from a boundary-word grammar (≤ 4 blocks) | `domino_scan.py` | 19,862 regions, 14,548 tileable | n = 2..6 | 91 hits = Aztec diamond + forced dominoes (75), Aztec rectangle with one defect (16) |
| Aztec diamond / square minus 2 or 4 cells at landmark positions | `holes_scan.py`, `aztec_holes.py` | 3,446 | n = 3..7 (..16) | tip removals trivial; centre removals → known placement probabilities, one Kuo identity |
| lozenge tilings of hexagons minus one up and one down unit triangle near the centre | `lozenge_scan.py`, `lozenge_kill.py` | 761 | n = 2..6 (..10) | 37 distinct round families, all bowties (Eisenkölbl) |

Calibration (S2-0001..0003): Aztec diamond 2^(n(n+1)/2), MacMahon's box formula, Catalan Hankel determinants = 1, plus 600 random holey regions against brute force (`tilings.py`). Kasteleyn signing for regions with holes: horizontal edges +1, vertical edge at (x,y) gets (−1)^(number of region cells to the left of x in row y).

Not done: other lattices (square-octagon, 3-4-6-4, 4-6-12), spanning trees, triangular holes of side ≥ 2, dents on the boundary.

## Counts by status (34 candidates)

| status | count | ids |
|---|---|---|
| survivor | 4 | S2-0004, 0005, 0006, 0007 (one phenomenon) |
| lemma | 7 | 0016, 0017, 0020, 0022, 0024, 0025, 0031 |
| known | 12 | 0001, 0002, 0003, 0018, 0019, 0023, 0026, 0027, 0029, 0030, 0032, 0034 |
| duplicate | 4 | 0008, 0009, 0028, 0033 |
| weak | 3 | 0010, 0011, 0021 |
| killed | 4 | 0012, 0013, 0014, 0015 |

## Lemmas worth reading (found by the scan, then explained)

- **S2-0016** det[E(2i+j)] = ∏ k!(2k)!/2^k for the zigzag numbers, although det[E(i+j)] vanishes infinitely often. Proof in `proofs/zigzag21.md` via the Cauchy identity for orthogonal characters. The symplectic analogue explains the Fubini case (S2-0017, tested to 28, proof not checked line by line). `check_zigzag21.py`.
- **S2-0020** det[a(2i+j)] for a = A005817 and A005566: products with factors 3m+1, 3m+2. The interleave scan showed 96 siblings; reduction to Krattenthaler's Lemma 3 checked exactly (`proofs/interleaved.md`, `check_interleave_lemma.py`, `check_a21.py`).
- **S2-0022** det[I(2i+j)] = ∏ 2^k k! for involution numbers: the staircase is a 2-core (`proofs/short_lemmas.md`).
- **S2-0031** M(AD)·M(AD minus central 2×2) = 2·M(AD minus central domino)²: Kuo condensation + quarter-turn symmetry.

## Instructive kills

- S2-0012: P_n(5) version of the Delannoy determinant: round for n ≤ 4, prime 1279 at n = 5.
- S2-0013: Toeplitz determinant of D(n)+1: round for n ≤ 12 (the scan's whole range), prime 1699 at n = 13.
- S2-0014: "central domino probability is exactly 1/4 from n = 6 on": true at 6, 7, false at 8 (55/256); the real pattern is S2-0030.
- S2-0015: det[P_|i−j|(x)] splits into rational linear factors: n ≤ 4 yes, n = 5 has (x²+3)(3x²−7).

## Leads not chased

1. A proof or source for the Delannoy identities: Kuperberg's determinant/Pfaffian formulas at the 2-enumeration point; nonintersecting Schröder paths with a reflecting wall; the J-fraction of ν.
2. Why W_n = 0 for even n: null vectors computed ([4, −1], [−56, −56, 40, −5], [116, 116, 68, −124, 36, −3]), no pattern seen.
3. S2-0010: det[D(|i−j|)+D(i+j+1)+2] stays round; no closed form fitted.
4. S2-0021: interleaved products with C(3k,k), C(4k,2k) stay round; needs a multi-factor version of the lemma.
5. Matching the 37 lozenge families to Eisenkölbl's parametrisation one by one; the exact Cohn–Elkies–Propp formula for S2-0030 was not looked up.
6. Other lattices and spanning trees were not touched.

## Engine notes

- `oeis.lookup_local` takes about 0.5 s per call and misses fast-growing sequences whose OEIS line holds fewer terms than the needle.
- `hunter.budget` only times work inside the process that opens it; the eight records in `ledger/budget/S2-round.jsonl` (about 1,240 CPU-seconds) were written from run logs and are marked as such.
- `recur.hypergeometric` does not fit parity-split rational ratio-of-ratios; `fit_th.py` (local) does.
- `fit_th.py` runs its demo at import time (harmless).

## Files

`zoo.py` · `detscan.py`, `lookup_hits.py`, `explore1.py` · `toeplitz_hankel.py`, `th_zoo.py`, `nu_scan.py`, `fit_th.py`, `fit_th2.py`, `legendre_symbolic.py` · `interleave_scan.py`, `fit_a21.py` · `tilings.py`, `domino_scan.py`, `domino_reduce.py`, `holes_scan.py`, `aztec_holes.py`, `lozenge_scan.py`, `lozenge_kill.py` · `iplus_scan.py` · checks: `check_S2-0004.py` … `check_S2-0007.py` (wrappers of `check_delannoy.py`), `check_zigzag21.py`, `check_a21.py`, `check_interleave_lemma.py`, `misc_checks.py` · `proofs/` · `record.py` (ledger) · `gen_sequences.py` → `sequences.jsonl` (510 sequences) · `out/` (scan outputs).
