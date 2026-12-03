# S7-constants: exact patterns in expansions of constants

Strategy `S7-constants`, ledger ids S7-0001 to S7-0043. All commands run from the repo root with `.venv/bin/python`.

(Saved by the coordinator from the hunter's hand-back message; the hunter's own file write was blocked by the harness.)

## Outcome in one paragraph

43 candidates examined, **0 survivors**. Everything that held up is either classical (16 known), a lemma (16), or held
without an exact rule (5 weak). 4 were killed, 2 are duplicates. 9 statements have written proofs (8 lemmas and one known identity).
The most surprising items are explicit expansions that we could not find in the OEIS or on arXiv but which have
few-line proofs, so they are lemmas and not discoveries:

| id | statement | labels | reproduce |
|---|---|---|---|
| S7-0006 | Lueroth expansion of `1-(c-1)(c-sqrt(c^2-1))/2` is `2,2,c_n+1` repeated, `c_{n+1}=2c_n^2-1`; `sqrt(3)` gives 2,3,2,2,8,2,2,98,2,2,18818,... | Proven / Not found by us / lemma | `.venv/bin/python areas/constants/check_S7-0006.py` (standalone, 0.1 s); `.venv/bin/python areas/constants/deep.py 1600000 lueroth_beta` (51-55 digits per c) |
| S7-0008 | Pierce expansion of `1/3-1/8+1/63-1/3968+...` (x -> x^2-1) is 4, 9, 16, 21^2, 496^2, ...; general c: `c+1, c^2, (c+1)(c-1)^2, (x_{n+2}/x_n)^2` | Proven / Not found by us / lemma | `.venv/bin/python areas/constants/check_S7-0008.py`; `.venv/bin/python areas/constants/deep.py 1600000 pierce_sq` |
| S7-0010 | `sum 1/(2^(2^n)+1)` (n>=0) `+ sum 1/(2^(2^n)-1)` (n>=1) `= 1` (found as two continued fractions with equal tails) | Proven / Not found by us / lemma | `.venv/bin/python areas/constants/deep.py 1600000 relations` |
| S7-0013 | `prod_{n>=0} y_n/(y_n+b) = (b-1) sum_m 1/prod_{n<=m}(y_n+b)`, `y_n = b^(2^n)`; Engel digits 4, 6, 18, 258, ... (b=2), 3, 12, 84, 6564, ... (b=3), 3, 5, 5, 630, 390630, ... (b=5); no other base up to 130 | Proven (census of bases: tested to b = 130) / Not found by us / lemma | `.venv/bin/python areas/constants/probe_base_b.py 130`; `.venv/bin/python areas/constants/deep.py 1600000 engel_prod` |
| S7-0015 | Engel expansion of `sum 1/x_n`, `x -> x^2+x-1`: `c, c+1, c(c+1)/2, x_1, x_1, x_2, x_2, ...` | Proven / Not found by us / lemma | `.venv/bin/python areas/constants/deep.py 1600000 engel_dbl` |
| S7-0011 | CF of the sum of reciprocal Fermat numbers has mirror blocks of roughly doubling length, (start,len) = (23,44), (45,86), (90,162), (171,322), (333,650), (659,1218), (1269,2538), (2539,4904) | Tested to 12051 partial quotients / Not found by us / weak (no exact rule) | `.venv/bin/python areas/constants/probe_c.py 40000 'S+[2^+1|2^n]'` |

Proof files: `proofs/S7-0006.md, S7-0008.md, S7-0010.md, S7-0013.md, S7-0015.md, S7-0019.md, S7-0023.md, S7-0031.md, S7-0035.md`.

## Method

Evidence is exact throughout. Every constant is an exact rational bracket `[lo, hi]` (gmpy2 `mpq`), obtained either from
fixed-point partial sums/products with directed rounding and a geometric tail bound, or from python-flint `arb` balls
converted to `mid +- rad` rationals. An expansion term is recorded only if both ends of the bracket give the same term
(`lib.py`: `cf, engel, pierce, sylvester, alt_sylvester, lueroth, cantor_product`). The engine has only `certified_cf`,
so Engel, Pierce, Sylvester, Lueroth and Cantor-product expansions were implemented locally with the same certification rule.

Calibration (`calibrate.py`, all pass at 3000 bits): CF of e (562 partial quotients), CF of tanh(1) (209), Engel of e
(399 digits), Shallit's folded CF of `sum 2^(-2^n)` (1024 partial quotients, first 99 equal to A007400, fold found by the mirror
detector), Millin's series `sum 1/F(2^n) = (7-sqrt5)/2` (2000 partial quotients). These are S7-0001..0005.

Detectors (`lib.detect_all`): quasi-polynomial on residue classes, C-finite and hypergeometric (`hunter.detect.recur`),
seven nonlinear polynomial recurrence shapes (exact rational fit with spare equations), mirror blocks with a free core of
up to 5 terms (needed for folded CFs), perfect-power digits, the same on the subsequence of large terms.

## What was searched

1. **Zoo, prong 1** (`zoo.py`, `run_zoo.py`): 1437 constants x 7 expansions.
   - `S+-[u|f]`, `P+-[u|f]`: sums `sum +-1/u(f(n))` and products `prod (1 +- 1/u(f(n)))` for 17 integer sequences u
     (Fibonacci, Lucas, Pell, Pell-Lucas, Lucas sequences of x^2-3x+1, x^2-4x+1, x^2-3x-1, Jacobsthal, 2^k, 3^k, 2^k+-1, 3^k+-1)
     and 13 index functions f (2^n, 3^n, 2^n+-1, 3*2^n, F(n), L(n), n!, n^2, T(n), n, 2n, 2n+1).
   - `QS+-/QP+-[x0,a,b]`: sums and products over orbits of `x -> x^2+ax+b`, x0 = 2..5, a in -2..2, b in -2..2.
   - about 300 classical values through arb: exp, tan, tanh, sin, cos, sinh, cosh at 1/k and 2/k, Bessel I/J values and
     ratios, 0F1 and 1F1 values, Moebius transforms of e, pi, log, zeta(3), Catalan, gamma, roots.
   - discovery at 2000 bits (`data/zoo_2000.jsonl`), holdout at 6000 bits (`data/zoo_6000.jsonl`), deep holdout of each
     pattern at up to 1,600,000 bits (`deep.py`, `data/deep_1600000.json`: all predictions hold; digit counts double or better).
2. **Cross-matching, prong 3** (`cross.py`, `tails.py`, `cross2.py`): 8093 distinct term sequences; equality clusters
   (105 mixing different expansions or constants), `match.cross_match` with shifts/differences/partial sums (1075 hits),
   tail-equivalence classes (57 CF, 28 Engel, 35 Pierce), digits of one expansion among convergent numerators or
   denominators of another (0 contiguous hits, 80 subsequence hits). Every one of the 8093 sequences went through
   `oeis.lookup_local` (352 with hits, `data/oeis_hits.json`).
3. **Polynomial continued fractions, prong 2** (`pcf.py`): all 1008 PCFs with `a(n) = a1 n + a0` (a1 0..3, a0 1..4) and
   `b(n) = b2 n^2 + b1 n + b0` (each 0..3, b != 0); PSLQ on `[1, x, K, xK]` for 37 constants K and on `[1, x, x^2]`.
   204 did not converge to 70 digits in 6000 steps, 105 were identified (34 algebraic, 71 transcendental), 699 stayed
   unidentified. All 105 were then verified to at least 205 digits with exact convergent brackets against arb balls (`pcf.py verify`).
4. **Quadratic irrationals** (`census_quad.py`, `probe_b*.py`, `oppenheim.py`): Pierce, Engel and Lueroth expansions of
   sqrt(d) for all non-square d <= 1000 (Lueroth to 1500), 1185 numbers `(a+b sqrt d)/q`, and 8 other Oppenheim multiplier rules on 307 numbers.

Raw hypotheses screened (failed-on-sight included): about 1.2 x 10^5 detector tests (1437 x 7 x 12), 3.3 x 10^7 sequence
pairs, 37,296 PSLQ tests, about 2,650 Lueroth scans, 29,472 Oppenheim tests, 3,876 census tests; logged as 32,938,280.

## Counts by status (43 candidates)

| status | count | ids |
|---|---|---|
| survivor | 0 | |
| lemma | 16 | 0006, 0008, 0010, 0013, 0015, 0018-0022, 0025, 0026, 0031, 0035, 0036, 0042 |
| known | 16 | 0001-0005, 0014, 0023, 0024, 0027, 0028, 0030, 0032-0034, 0040, 0041 |
| weak | 5 | 0007, 0011, 0016, 0017, 0029 |
| killed | 4 | 0009, 0037, 0038, 0039 |
| duplicate | 2 | 0012, 0043 |

Truth labels: Proven 9, Tested to N 25, Numerical 5 (205 digits), Refuted 4. Novelty: Known 24, Not found by us 19 (4 of them refuted before any search).

## Other things that held (all explained)

- S7-0007: among non-square d <= 1500 exactly 28 have a sparse Lueroth expansion of sqrt(d) (3, 5, 8, 12, 24, 32, 42, 80, 96, 105, ...), all through the family of S7-0006.
- S7-0018/0019: Engel expansion of `sum 1/(L(2^n)-1)` is 2, 3, 8, 16, then `(x/2, 2x)`; and `sum 1/(L(2^n)-1) = 3 sum 1/(L(2^n)+1) - 1/2` (proved).
- S7-0020/0022: Engel of `prod (1-1/(2^n+1))` is `5, (2^k-(-1)^k)(2^(k+2)+(-1)^k)` (170 digits); Pierce of `prod (1+3^-(2n+1))` is 2, 4, 8, 10, 26, 28, ... (271 digits). q-series class.
- S7-0021: Pierce of `sum 1/F(3^n)` is 1, 2, 16, then `L-1, (L+1)^2` over `L = L(2*3^n)`.
- S7-0025/0026 (prong 3): Engel digits of e^(1/k) equal the CF of I_1(2/k)/I_0(2/k) (k, 2k, 3k, ...); CF of tanh(1/2) equals Engel digits of 1F1(1;1/2;1/4). Two classical facts each.
- S7-0027: 15 products over Lucas-type sequences are quadratic irrationals, e.g. `prod_{n>=2}(1+1/F(2n)) = prod_{n>=2}(1+1/F(2^n-1)) = golden ratio` (`data/quadratic_products.json`).
- PCF (S7-0030..0036): all 105 identified fractions fall into Euler/Kummer (e, e^2, e^3, sqrt e), Gauss 0F1 (Bessel ratios, tanh), Gauss 2F1 (pi, log, atan), Laplace (erfc), or two elementary lemmas with proofs (`b(n) = k a(n-1) a(n)`; `b(n) = a(n)+1`).

## Instructive kills

- **S7-0009**: "all Pierce digits are squares for every start c" (from c = 3). False at c = 4 (third digit 45). The right statement (S7-0008) has squares throughout only when c+1 is a square.
- **S7-0039**: Pierce pattern `1, c+1, c+2, (x, x+2), ...` for `x -> x^2+x-1` holds for c = 2 only; c = 3 fails at the first digit. The Engel version (S7-0015) is the one that generalises.
- **S7-0038**: "large partial quotients of 2e/3 satisfy a(n+1) = a(n-1) + 18" held on 441 partial quotients and fails at index 510 of the 6000-bit data: slower Hurwitz progressions cross the detector's size threshold later. A detector artefact; `kill_check.py`.
- **S7-0037**: mirror blocks covering 40% of the CF for five sums over n! and quadratic orbits did not grow with more partial quotients (14 of 136, 46 of 275).
- The standalone check script for S7-0008 caught an index slip in the first write-up of the formula; the ledger entry was corrected.
- Detector artefact, not a kill: the "large terms are perfect powers" flag disappears at 6000 bits for `QS-[2,1,0]` only because the certified prefix then ends differently; the pattern is the Davison-Shallit theorem (S7-0014).

## Prior art checked

OEIS local snapshot for all 8093 sequences plus targeted lookups (`data/oeis_key_lookups.json`); OEIS name searches for
Lueroth, Pierce expansion, Engel expansion, Cahen, Fermat; arXiv searches (`data/prior_art.jsonl`, `data/prior_art_2.log`):
Engel series (Hone 1508.07438, Hone-Varona 1810.10127 and 2005.14590, Sondow 2009.14644), Pierce expansions, Luroth series,
Luroth + quadratic / algebraic, Cahen, polynomial continued fractions, folding lemma, Fermat numbers + continued fraction
(Bugeaud-Han-Wen-Yao 1503.02797). No OEIS entry has "Lueroth" in its name. Known families named in the ledger: Euler, Lambert,
Hurwitz, Lehmer, Shallit, Davison-Shallit, van der Poorten, Paradis-Viader-Bibiloni, Gauss, Kummer, Laplace, Oppenheim, Galambos.

## Leads not chased

1. An exact rule for the half-mirror structure in the CF of `sum 1/(2^(2^n)+1)` (S7-0011) and of `sum 1/F(3^n)` (S7-0029). The
   folding lemma with a rational fold explains it qualitatively; block lengths 44, 86, 162, 322, 650, 1218, 2538, 4904 fit no simple recurrence we tried.
2. Which d make the Pierce expansion of sqrt(d) sparse (363 of 969 up to 1000; S7-0016) and the Engel expansion of ceil(sqrt d) - sqrt(d) sparse (318; S7-0017). Not a function of the CF period length. The sets are in `sequences.jsonl` (`S7:census:*`).
3. The 699 unidentified PCFs of the grid (larger constant basis, degree-2 denominators), and the 204 slowly converging ones.
4. A written proof of S7-0018, S7-0020, S7-0021, S7-0022 (all look routine).
5. Why only b = 2, 3, 5 give explicit Engel digits in S7-0013 (a divisibility argument rules out b = 4 and 7; the general case is open, tested to b = 130).
6. Lueroth expansions of cubic irrationals and of the zoo sums were scanned only through the generic detectors; nothing flagged beyond S7-0006.

## Files

`lib.py` (expansions, brackets, detectors), `zoo.py`, `run_zoo.py`, `calibrate.py`, `cross.py`, `tails.py`, `cross2.py`, `pcf.py`,
`deep.py` (kill stage), `census_quad.py`, `probe_*.py`, `oppenheim.py`, `kill_check.py`, `prior_art.py`, `record.py` (ledger entries),
`fixups.py` (later corrections), `check_S7-0006.py`, `check_S7-0008.py` (standalone), `proofs/`, `data/`, `sequences.jsonl`
(635 sequences for the cross-area pass; the unpruned 8093 are in `data/sequences_all.jsonl`).

## Compute

About one hour of CPU in total (estimate from the job logs): zoo 2000 + 6000 bits 7 min, PCF grid and verification 4 min,
deep holdout 3 min, probes and censuses 5 min, and about 40 min for the 8093 local OEIS lookups. The budget log
(`ledger/budget/S7-constants.jsonl`) holds only the final recording step, because the jobs were run as separate scripts
outside the `budget` block. The OEIS lookup job ran in the background next to the other jobs, so two cores were in use for part of the time.

## Engine notes

- `hunter.constants` certifies continued fractions only; Engel, Pierce, Sylvester, Lueroth, Cantor-product expansions had to be written locally.
- `oeis.lookup_local` takes about 0.3 s per sequence, so looking up thousands of sequences takes most of an hour.
- Short doubly exponential sequences (5 to 8 terms) carry thousands of bits but fall below the `min_terms` of `match.cluster_equal`; they were matched with a local tail-hash instead.
- The palindrome notion needed for folded CFs (mirror with a perturbed core) is not in `hunter.detect`.
- Python's 4300-digit limit on int-to-string conversion breaks naive printing of large expansion digits; use `bit_length()`.
- `budget` times only the enclosing process; a way to attach the CPU time of earlier script runs would make the yield table honest for script-based hunts.
