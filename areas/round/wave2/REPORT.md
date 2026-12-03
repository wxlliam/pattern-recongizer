# S2-round, wave 2: report

(Saved by the coordinator from the agent's hand-back message; the agent's own file write was blocked by the harness.)

Strategy `S2-round`, ledger ids S2-0035 to S2-0064 (30 candidates), folder `/home/user/pattern-recongizer/areas/round/wave2/`. All determinants are exact (python-flint fmpz/fmpq). Run everything from the repo root with `.venv/bin/python`. Nothing outside `wave2/` and my ledger shard was written; git was not run. `REPORT.md` was not written (as instructed); this message is the report.

## Headline

The Delannoy identities of wave 1 are a point on a larger map. Nothing here is proved, and I did not work on the Delannoy statement itself.

Notation: TH(a; a0; ±, c)_n = det[a(|i−j|) ± a(i+j+c)] for 0 ≤ i,j < n, with a(0) replaced by a0 wherever index 0 occurs.

1. **The Delannoy determinants are built from central-binomial ones.** With cb(k) = C(2k,k)/4^k, the eight determinants TH(cb; a0 ∈ {1,3}; (+,0), (+,1), (−,1), (−,2)) are round products with primes up to 8n (S2-0035). Every Delannoy determinant (diagonal 1 or 3) and every large-Schröder determinant (diagonal 0) equals ± a power of 2 times a product of two of these of sizes ⌈n/2⌉ and ⌊n/2⌋, or one determinant of the pure Fisher–Hartwig symbol sqrt((1+z)/(1−z)) (S2-0037).
2. **Wave 1's two unidentified products now have closed forms** (S2-0037):
   - S_m = 2^(2m+1)·s_m, with s_m = ∏_{k<m} (8k+5)!!/((4k+1)!!(4k+3)!!) = 1, 5, 429, 600457, … = 2^(m(2m+1))·TH(cb;1;−,2)_m.
   - |X_n| = 4^n·s_⌊n/2⌋·J_⌈n/2⌉, with J_m = 3·∏_{k<m−1} (8k+11)!!/((8k+9)(4k+5)!!(4k+3)!!) = 3, 77, 29887, …
   - Neither was found in the OEIS or among Kuperberg's Table 4 values at x = 2. I could not match them to quartered Aztec diamonds or Aztec triangles (see "Not done").
3. **Two trinomial-coefficient determinants outside the Toeplitz ± Hankel world** survive: one with a full product formula in a free parameter x (S2-0038) that reproduces the same Kuperberg numbers at x = 0 and 1, and one that is round to n = 40 with no formula (S2-0050).
4. **Where roundness does not extend.** It was not found for Legendre P_k(x) on a grid of 86 values of x except x ∈ {0, 3} (and the degenerate 1), for Gegenbauer exponents ≠ 1/2, Jacobi (a,b) ≠ (0,0), Narayana/Schröder weights ≠ 2, q = −1 analogues, or off-diagonal Delannoy numbers.

## What was searched

About 496,000 distinct raw hypotheses (one determinant sequence or one region/graph family each). The budget log shows about 970,000 because scans A, B and C were rerun with a wider prime bound.

| scan | script | raw | outcome |
|---|---|---|---|
| A: symmetric T±H over 466 sequences × 8 diagonal variants × 8 types | `scanA.py` | 29,824 | 70 distinct round sequences at bound 4n+12, 90 at 8n+12 |
| B: non-symmetric Toeplitz symbols, and Toeplitz from one sequence ± Hankel from another (58-sequence pool) | `scanB.py 1`, `scanB.py 2` | 415,872 | about 380 round sequences, all trivial or copies of the cluster (S2-0063) |
| C: (x, a0) grid for Legendre P_k(x) and Schröder-type sequences | `scanC.py` | 28,728 | hits only at x ∈ {0, 1, 3} (S2-0044) |
| D: trinomial entries [z^p](1+bz+dz²)^m with index-tied power and position | `scanD.py` | 20,736 | 254 distinct round-to-12 sequences; 2 survivors, 2 lemmas, 5 kills |
| Tilings: 255 Aztec staircase-cut pieces, 66 fortress (square-octagon) regions | `tilings2.py` | 321 | calibration plus one weak family |
| Spanning trees: 31 graph families, matrix-tree theorem | `trees.py` | 31 | integral-spectrum families and one lemma; otherwise negative |
| Follow-ups: holdouts, shifts, one-sided symbols | `kills.py`, `trinom.py`, `more.py`, `gtable.py`, `gsym.py` | about 450 | |

The pool for scan A covered Gegenbauer and Jacobi at several x, Legendre-type [z^k](1+bz+dz²)^k, Narayana and Schröder polynomials, q = −1 Delannoy analogues, and one-sided symbols (1+az)^r(1−bz)^(−s).

Prior art is logged under tags S2-w2-cluster, -atoms, -del3, -schr, -onesided, -trinomial, -gdet, -misc, -mrr (query ids in `out/prior*.json` and in each record's `searches`). It covers local OEIS, OEIS web by terms and keywords, at least three arXiv phrasings per survivor, and Kuperberg math/0008184 read as a PDF (Theorems 4–5, Table 4).

## Counts by status (30 candidates)

| status | count | ids |
|---|---|---|
| survivor | 5 | S2-0035, 0036, 0037, 0038, 0050 |
| lemma | 4 | 0041, 0043, 0054, 0059 |
| known | 6 | 0040, 0046, 0047, 0056, 0058, 0064 |
| duplicate | 3 | 0039, 0042, 0062 |
| weak | 9 | 0044, 0045, 0048, 0052, 0055, 0057, 0060, 0061, 0063 |
| killed | 3 | 0049, 0051, 0053 |

## Survivors

All are labelled Tested to N and Not found by us. None has a proof.

**S2-0035: central-binomial atoms.** Tested to N = 60 (4220 digits at n = 60).
For v_n = TH(cb; a0; ε, c)_n, the ratio q(n) = v(n+2)v(n)/v(n+1)² equals (8n+p1)(8n+p2)(8n+p3)(8n+p4) / (16(4n+u−2)(4n+u)²(4n+u+2)), with:

| a0 | (ε, c) | p1..p4 | u |
|---|---|---|---|
| 1 | (+,0) | −3, 1, 3, 7 | 1 |
| 1 | (+,1) | 1, 5, 7, 11 | 3 |
| 1 | (−,1) | 3, 5, 7, 9 | 3 |
| 1 | (−,2) | 7, 9, 11, 13 | 5 |
| 3 | (+,0) | 1, 5, 7, 11 | 3 |
| 3 | (+,1) | 5, 9, 11, 15 | 5 |
| 3 | (−,1) | 7, 9, 11, 13 | 5 |
| 3 | (−,2) | 11, 13, 15, 17 | 7 |

The shape looks like Jacobi recurrence coefficients at a non-integer index shift ("associated Jacobi"); that is my reading, not a derivation. Reproduce: `.venv/bin/python areas/round/wave2/check_S2-0035.py 60`

**S2-0036: Delannoy with diagonal 3, Schröder with diagonal 0.** Tested to N = 60.
- TH(D;3;+,1)_n = 6, 140, 12936, 4756752, … agrees with OEIS A059488 (shifted by one) on its terms; ratio q(n) = (4n+5)(4n+7)/(2n+3)².
- TH(D;3;+,0): q(n) = (4n+1)(4n+5)/((2n+1)(2n+3)) for n even, (4n+3)(4n+7)/((2n+1)(2n+3)) for n odd.
- The other types and the Schröder set have their ratio formulas and zero patterns in `check_cluster.py`.
- Reproduce: `.venv/bin/python areas/round/wave2/check_S2-0036.py 60`

**S2-0037: the identities and closed forms of the headline.** Tested to N = 60.
- 16 identities of the form |TH(D or R or P_k(0))_n| = 2^e(n) × (atom)_⌈n/2⌉ × (atom)_⌊n/2⌋ or 2^e(n) × TH(FH;2;…)_n, with e(n) having constant second differences.
- For Legendre P_k(0) the splitting is proved (parity-block lemma S2-0041, e = 0). For Delannoy and Schröder it is only observed; the hidden parity splitting of the Delannoy matrix was not found.
- Reproduce: `.venv/bin/python areas/round/wave2/check_S2-0037.py 60` (10.9 s; run at 60 in this session, all checks passed).

**S2-0038: a trinomial determinant with a free parameter.**
- Let t(m,p) = [z^p](1+2z+2z²)^m. Then G_n(x) = det[t(x+i+j, 2i)] over 0 ≤ i,j < n equals ∏_{m=1}^{n−1} 2^m·∏_{k=m}^{2m−1}(2x+2k+1)/(2m−1)!!.
- G_n(0) = 2^(n(n−1)/2)·∏_{k<n} C(4k,2k)/C(2k,k) = 1, 6, 280, 103488, …, which is wave 1's |U_n| up to a power of 2.
- G_n(1) = 2^(n(n−1)/2)·A059490(n).
- So one polynomial family interpolates the two Kuperberg 2-enumeration sequences behind wave 1's U and V. A direct link to the Toeplitz ± Hankel determinants is not known to me.
- Evidence: for each n ≤ 12 the identity is verified as a polynomial identity in x (n(n−1)+1 integer points against the degree bound); tested to N = 40 for x ∈ {0, 1, 2, 3, 7, 20}.
- Among 18 trinomials tried, only b² = 2d works for this index pattern.
- Caveat: this is very plausibly a disguised instance of a known binomial determinant evaluation. Krattenthaler's "Advanced determinant calculus" was not checked line by line.
- Reproduce: `.venv/bin/python areas/round/wave2/check_S2-0038.py 12 40`

**S2-0050: a trinomial cousin of the Mills–Robbins–Rumsey determinant; roundness only.**
- M_n = det[t(i+j, 2i−j)] over 0 ≤ i,j < n = 1, 4, 96, 14080, 12673024, 70108839936, 2385570126888960, … (odd parts 1, 1, 3, 55, 1547, 66861, 35547765).
- Claim: every prime factor of M_n is below 6n. Tested to N = 40 (608 digits; largest prime / n ≤ 5.67; discovery range n ≤ 12, holdout 13–40).
- No closed form was fitted: the ratio-of-ratios is not rational of degree ≤ 6, nor on residue classes mod 2 or 3.
- The sibling det[t(i+j, 3i)]_n equals 2^(n(n−1)/2)·M_n for all n ≤ 24 (observed), so it is the same sequence.
- Not in the OEIS (terms and odd parts); ratios against the ASM and plane-partition sequences A005130, A005156, A005158, A005161, A051255, A059475 are not simple.
- The binomial original det[C(i+j, 2i−j)] is classical; a weighted version containing this one may exist in that literature, which I did not read.
- Reproduce: `.venv/bin/python areas/round/wave2/check_S2-0050.py 40`

## A correction made during the hunt

S2-0050 was first recorded as killed. My own screen used the bound 4n+12, and the prime 71 at n = 14 exceeds it. Looking at prime growth showed the family is 6n-smooth to n = 40, so the record was changed to survivor through `led.update` (`fix50.py`); its truth_detail says so. S2-0051 is a real kill, but its cited counterexample was also too weak (89 at n = 14). It now cites n = 16 (2^136·17·271) and n = 18 (prime 457). The count is 5 real kills among the 254 scan-D sequences, not 7.

## Lemmas (proofs in `/home/user/pattern-recongizer/areas/round/wave2/proofs/lemmas.md`)

- **S2-0041 parity-block lemma:** if a(odd) = 0, a T±H determinant with even shift splits into two half-size determinants on the even-indexed terms.
- **S2-0043 sign lemma:** a(k) → (−1)^k a(k) swaps T+H and T−H for odd shifts and changes nothing for even shifts.
- **S2-0054:** two triangular cases explain most round trinomial determinants in scan D.
- **S2-0059:** spanning trees of the n×n grid number n·(square) for n odd and 2n·(square) for n even; for the torus, a square or twice a square. Proof by eigenvalue pairing.

## Instructive kills

- **S2-0049:** one-sided determinants with m extra factors (1+z) stay round for m = 1, 2 (S2-0048, weak) and fail at m = 3 (−173/16 at n = 2).
- **S2-0051:** [z^(i+j+3)](1+z+2z²)^(i+2) looks round to n = 13 because the small matrices are sparse, then shows 271 at n = 16.
- **S2-0053:** the shift-by-two variant of S2-0038 with larger exponent offsets fails at n = 4 (589095936 has the factor 149).

## Other records worth a glance

- **S2-0040 (known):** the pure Fisher–Hartwig symbol gives classical Jacobi-weight products whose odd parts are exactly Kuperberg's two sequences. This is the natural classical end of the map.
- **S2-0045 (weak):** the odd part of A059488 matches Kuperberg's Ã_UU^(2)(4n; x) at x = 2 on the three table values available.
- **S2-0061 (weak):** wave 1's lead S2-0010, det[D(|i−j|)+D(i+j+1)+2], stays round to n = 40; still no formula.
- **S2-0062 (duplicate):** shift c = −1 gives 3·U_{n−1}.
- **S2-0056, S2-0057:** the fortress generator reproduces 5^k and 2·5^k; diamond-shaped square-octagon pieces give 2^(odd)·square but are not round.
- **S2-0058, S2-0060:** spanning trees are round only for integral-Laplacian families.

## Not done / leads not chased

1. Proofs of any survivor. The best entry point is probably the Delannoy ↔ central-binomial splitting (S2-0037), which would reduce wave 1's identities to S2-0035, and then S2-0035 to an associated-Jacobi Hankel evaluation.
2. A formula for M_n (S2-0050), e.g. by fitting the exponent sequence of each prime.
3. Checking G_n(x) against Krattenthaler's survey and the Mills–Robbins–Rumsey / Andrews–Burge literature.
4. Quartered Aztec diamonds and Aztec triangles: my staircase cuts gave only trivial counts and did not reproduce the Jockusch–Propp regions. So s_m, J_m and X_n/4^n were not tested against those enumerations, only against the OEIS and Kuperberg's table.
5. The 3-4-6-4 and 4-6-12 lattices, and tilings under symmetry subgroups: not touched.
6. Roots of unity other than q = −1.
7. About 240 scan-D sequences of the form (small primes) × (short product), held out to n = 26 but not analysed one by one (S2-0055).

## Files

All in `/home/user/pattern-recongizer/areas/round/wave2/`:
- Libraries and scans: `w2lib.py`, `pools.py`, `scanA.py`, `scanB.py`, `scanC.py`, `scanD.py`, `trees.py`, `tilings2.py`
- Analysis: `families.py`, `more.py`, `kills.py`, `trinom.py`, `gtable.py`, `gsym.py`, `ident.py`, `ident2.py`
- Prior art: `prior.py`, `prior2.py`, `prior3.py`
- Checks: `check_cluster.py`, `check_gdet.py`, `check_mrr.py`, with wrappers `check_S2-0035.py`, `check_S2-0036.py`, `check_S2-0037.py`, `check_S2-0038.py`, `check_S2-0050.py`
- Ledger writers: `record2.py`, `fix50.py`
- Cross-area matcher: `gen_sequences.py` writes `sequences.jsonl` (54 sequences in the {"name","desc","offset","terms"} format, 20 or more terms each; rational determinants exported as odd parts of numerators)
- `proofs/lemmas.md`, and scan outputs and logs in `out/`

## CPU estimate

The 19 timed `budget("S2-round", ...)` blocks for wave 2 total about 78 CPU-seconds. Untimed work adds roughly 2 to 4 minutes: check runs (about 25 s), prior-art lookups with OEIS snapshot loads, `more.py`, `gtable.py`, `gsym.py`, `ident*.py`, and inline exploration. My estimate of the total is 4 to 6 CPU-minutes on one core, within about 45 minutes of wall time.

## Engine issues

- A fixed smoothness bound is a trap. My screen's 4n+12 produced one false kill (S2-0050) and initially hid the central-binomial atoms, whose primes run to 8n. A shared roundness test should take the slope as a parameter and report largest-prime/n instead of a yes/no.
- `oeis.lookup_local` needs `min_terms` lowered to about 5 for fast-growing sequences, because OEIS lines hold few terms and the default needle then misses.
- `hunter.budget` times only its own process and counts reruns of the same scan again in `raw_hypotheses`, so the log overstates distinct hypotheses about twofold here.
- `Candidate.validate` rejecting the word "new" in novelty_detail caught nothing harmful, but it also blocks phrases like "Newton"; a word-boundary check would be kinder.
- `families.py` (mine) reports "fit None" for determinants that vanish on a parity class; those cases are covered by `check_cluster.py` instead.
