# S6-automata: cellular automata, rings, sandpiles

Ledger ids S6-0001..S6-0035. Run commands from the repo root. C helpers build with `gcc -O2 -o areas/automata/<name> areas/automata/<name>.c`.

(Saved by the coordinator from the hunter's hand-back message; the hunter's own file write was blocked by the harness.)

## What was searched

- **Elementary CA from one cell:** 80 rules, 5 statistics (population, running total, cells ever live, centre column, width), 400 steps (400 sequences).
- **3-colour totalistic CA from one cell:** 729 codes, 2 statistics, 200 steps, kill stage to 4096 / 20000 (1458 sequences).
- **Radius-2 totalistic CA:** 32 codes.
- **Additive rules mod 3, 4, 5, 6:** 723 sequences.
- **Elementary CA on rings:** 88 inequivalent rules, 9 functional-graph statistics (Gardens of Eden, cyclic states, number of cycles, distinct cycle lengths, longest cycle, longest transient, single-cell transient and period, fixed points), n = 3..26 (792 sequences). Garden-of-Eden counts are exact for any n via `goe_tm.py`.
- **3-colour totalistic CA on rings:** 2187 codes, 7 statistics, n = 3..11.
- **2D outer-totalistic rules from one cell:** von Neumann (15 birth sets), Moore (255), hexagonal (63), triangular cells (7), three survival conventions, 130 steps, kill 400 (1689 sequences).
- **Sandpiles and rotor-router:** Z, Z^2, triangular lattice, honeycomb, ladder, comb, half-comb, 3-regular tree; up to 400 chips, Z^2 to 1500 (54 sequences).
- **Toggle maps on rings** ("flip cell i iff word B is written at i+1..i+r", found while explaining rule 154): all 1022 binary words of length 2..10 starting with 1, n up to 26, plus 3- and 4-letter alphabets and shifted versions (10936 + 1163 + 1181 functional graphs).

Detectors: OEIS local lookup (plus affine variants, `variant_lookup.py`), polynomial / C-finite / P-recursive fits, a local 2-regularity rank test (`detect.py`), equality and cross-matching between inequivalent rules and between families (`crossfam.py`), roundness.

Calibrations pass: rule 90 = A001316, rule 30 = A070952 on 400 terms, Ulam-Warburton A147562, hexagonal A151723, ring periods A334496-A334515, rule 90/150 cycle lengths A085587/A085588, sandpile on Z, Z^2 support A349990.

Raw hypotheses screened: about 2.2 x 10^5.

## Counts by status (35)

- survivor 2: 0016, 0030
- weak 8: 0006, 0009, 0010, 0014, 0017, 0018, 0023, 0031
- lemma 11: 0003, 0004, 0008, 0011, 0012, 0015, 0019, 0020, 0028, 0029, 0032
- known 8: 0001, 0002, 0007, 0013, 0021, 0027, 0033, 0034
- killed 6: 0005, 0022, 0024, 0025, 0026, 0035

Truth: 14 Proven, 15 Tested to N, 6 Refuted. Novelty: 15 Known, 20 Not found by us.

## Top survivors

**S6-0030** (Tested to N; Not found by us).
On a ring of n cells holding 0/1, flip every cell that sees the binary word B in the r cells immediately to its right. The number of unreachable states, the number of states on cycles, the multiset of cycle lengths, the longest transient and the fixed-point count depend only on the length of B and its autocorrelation set (the shifts at which B overlaps itself).

- Evidence: 84 length/autocorrelation classes (56 with more than one word), 10936 functional graphs, 0 differences. N = 26 for r <= 5, 23 for r = 6, 21 for r = 9, 19 for r = 7, 8, 10. Discovery used r <= 5, n <= 14; everything else is holdout.
- Also holds for the 3- and 4-letter analogue x_i -> x_i + [window = B] mod q (1163 graphs) and for the map composed with a shift in either direction (r <= 7, n <= 17).
- Classes with different autocorrelation always gave different statistics.
- Not explained by symmetry: 1000 and 1100, 1001 and 1011, 100001 / 100101 / 100111 are not related by reversal or complement. Not a conjugacy either: see the S6-0035 kill below. In-degree histograms differ only at widths that are multiples of a period of the word.
- Prior art: the maps are Coven's block maps (Coven 1980; Blanchard-Maass 1996, aperiodic words only, entropy and equicontinuity results); the fixed-point case is the classical Guibas-Odlyzko count of ring words avoiding B. OEIS, arXiv and web searches (logged) found nothing on ring cycle statistics.
- Reproduce (pure Python, about a minute): `.venv/bin/python areas/automata/check_S6-0030.py 5 13`
- Full range (C): `areas/automata/run_coven_all.sh 2 6 7 23 > out.txt; .venv/bin/python areas/automata/coven_autocorr.py out.txt`
- Variants: `.venv/bin/python areas/automata/coven3.py 3 4 10` and `.venv/bin/python areas/automata/coven_shift.py 7 17`
- Companion (S6-0031, weak): for an unbordered word, the map is a bijection unless r divides n, and for n = rm exactly 2^n - r(2^m - 2^(m-q)) states are on cycles, q = largest power of 2 dividing m (546 cases, 0 failures). For B = 10 this is rule 154 and is proved (S6-0004).

**S6-0016** (Tested to N = 20000; Not found by us).
3-colour totalistic code 1749 (new cell = f(left+centre+right), f(0..6) = 0,1,2,1,0,1,2) from one cell of value 1: the sum of all cell values at step n is 2*A006068(n) + 1 (inverse Gray code): 1,3,7,5,15,13,9,11,31,29,25,27,17,19,23,21.

- Found on 200 steps. The OEIS term search returns only A309790, a signed relative with no automaton; A006068 does not mention cellular automata; arXiv and web searches empty.
- Provable in principle by induction on the nested pattern. Partial argument: the rule commutes with v -> 2-v, row 2^k is 1 2...2 1 2...2 1, and for m < 2^(k-1) the three seeds do not interact, which gives T(2^k + m) = 2^(k+2) - T(m) on that half; the other half needs the collision analysis.
- Reproduce: `.venv/bin/python areas/automata/check_S6-0016.py 20000`

## Proved lemmas (`proofs/`)

- **0003/0004:** rule 154 (not additive) has a closed form for its 2^k-th iterate: F^(2^k)(x)_i = x_{i+2^k} XOR (x_{i-2^k} AND all odd-offset cells between are 0). It is a bijection on odd rings, cycle lengths divide n*2^floor(log2 n), and on width 2m exactly 4^m - 2^(m+1) + 2^(m+1-q) states recur (q = largest power of 2 dividing m). `checks_154.py`.
- **0008:** rules 18 and 126 have the same cycle structure on every ring (126 = E o D, 18 = D o E).
- **0011/0012:** Garden-of-Eden coincidences between symmetry-unrelated rules (6 groups) are proved by a transfer monoid plus the C-finite order bound; recurrences are certified for 56 of 88 rule classes.
- **0019:** Moore totalistic rules {1}, {1,2,4}, {1,3,9} have populations equal to squares of the rule 22 / 126 / 150 populations.
- **0020:** odd-count rules: "die always" and "survive on odd" coincide from one cell.
- **0028:** the sandpile on the 3-regular tree spells floor(n/3) in base 2 with digits 1, 2 (Known family, Inagaki-Khovanova-Luo; A376116).

## Instructive kills

- **0005:** rule 154 longest cycle = n*2^floor(log2 odd(n)) holds for n = 3..37 (enumeration to 33) and fails at n = 38, where a "sparse" state running rule 90 on 19 cells has period 1022 > 608. The counterexample came from the proof of 0004, not from enumeration (2^38 states).
- **0022:** Moore B168/S- and B168/S168 have equal populations for steps 0..49 and differ at step 50; siblings fail at 13, 20, 36.
- **0024:** Z^2 sandpile origin topplings equal A054893 (sum floor(n/4^j)) for n <= 27 and fail at 28.
- **0025:** the triangular-lattice analogue fails at n = 36 (total) and 54 (origin).
- **0026:** honeycomb and 3-regular-tree sandpiles agree up to 32 chips and differ at 33 (girth 6).
- **0035:** "same autocorrelation implies isomorphic state diagrams" fails at n = 6. For B = 100 and 110 the in-degree histograms are {0:6, 1:52, 2:6} and {0:6, 1:54, 2:3, 4:1}.

## Leads not chased

- A proof of S6-0030 (or a counterexample at larger r, n); a space-time Guibas-Odlyzko / cluster count of points of each period looks like the natural route. The in-degree data say the argument cannot be a conjugacy.
- The second half of the S6-0016 induction.
- Attainment of the cycle length n*2^floor(log2 n) for rule 154 on odd rings (0006).
- A law for the rule 18/126 cyclic-state counts (1,5,11,7,1,29,73,81,89,...).
- Short proofs for 0009, 0010, 0013, which are tested to n = 26 only.
- Rule 22 single-cell periods, rule 74 / 25 longest cycles: irregular, no OEIS match for some statistics.
- Not done: parallel chip-firing and rotor-router on rings, odd elementary rules (non-blank background), 4-colour rules, block CA.

## Files

- `sequences.jsonl`: 1944 distinct non-boring sequences (name, exact definition, offset, <= 60 terms).
- Generators `gen1d.py`, `gen2d.py`, `gen_pile.py`, `ring.c`, `ring3.c`, `coven.c`, `goe_tm.py`; scans `scan1d.py`, `scan_ring.py`, `scan2d.py`, `variant_lookup.py`, `crossfam.py`; raw outputs in `data/`.
- `record.py` wrote the ledger shard (run once); `update_0030.py` recorded the kill-stage extension and S6-0035.
- Checks: `check_S6-0016.py`, `check_S6-0030.py`, `checks_154.py`, `checks_misc.py`, `kill_r2.py`, `kill2d_surv.py`, `coven3.py`, `coven_shift.py`.

## Engine issues

- `budget()` does not count background shell jobs, so the logged CPU (0.13 s) is far too low (real use about 30 CPU-minutes, estimated).
- `oeis.lookup_local` takes seconds per call under load; a batch mode would help.
- `hunter/detect` has no k-regular detector; a local one is in `detect.py` (needs >= 192 terms).
- `recur.cfinite` guesses need an order bound to become proofs; `goe_tm.py` shows the pattern.
