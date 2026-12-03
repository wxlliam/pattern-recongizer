# S4-recurrences: self-referential and arithmetic recurrences

Hunter `S4-recurrences`, ledger ids S4-0001 to S4-0044, shard `ledger/shards/S4-recurrences.jsonl`.
All commands are run from the repository root. All evidence is exact integer arithmetic (C with 32/64-bit integers where values are bounded by n, Python integers otherwise).

(Saved by the coordinator from the hunter's hand-back message; the hunter's own file write was blocked by the harness.)

## Counts

| status | count |
|---|---|
| survivor | 3 |
| lemma (Proven, proof in `proofs/`) | 6 |
| weak | 10 |
| killed (counterexample kept) | 18 |
| known | 7 |
| total | 44 |

Raw hypotheses screened: about 164,000 (`ledger/budget/S4-recurrences.jsonl`): 16,594 nested-recurrence runs, about 11,000 feature tests on the 3,652 distinct survivors, 115,600 shift/complement matches against the Hofstadter functions F_r, 560 gcd-recurrence runs, 2,903 division-recurrence runs, 1,843 follow-up probes, and about 15,300 seed scans, level-size fits and level-word decompositions.

CPU time: about 29 CPU-minutes on one core (nested grid 36 s; OEIS lookups a few minutes; gcd runs to 10^7 about 9 min; late-failure scan about 5 min; division grids 2.4 min; survivor kill runs under 1 min; the rest small Python jobs). Wall time about 50 minutes.

## What was searched

### 1. Nested (meta-Fibonacci) recurrences

Grid (`gen_specs.py`, `nested.c`, `analyze_nested.py`), every member run to n = 10^6:
- Q2: a(n) = a(n-s-a(n-p)) + a(n-t-a(n-q)), s,t in 0..3, p,q in 1..4.
- Q3: three such terms, s in 0..2, p in 1..3.
- C2 (Conway type): a(n) = a(a(n-i)-s) + a(n-t-a(n-j)), i,j in 1..3, s,t in 0..2.
- 28 initial conditions each, two conventions: strict (an index outside 1..n-1 kills the sequence) and zero (a(m) = 0 for m <= 0).

16,594 runs. 3,652 distinct sequences survive to 10^6: 718 with eventually periodic differences (one representative proved, S4-0004), 289 slow (differences 0 or 1), 11 monotone but not slow, 2,634 non-monotone. Recorded per run: death index, a(2^k), a(3*2^k), frequency sequence, a(10^5), a(5*10^5), a(10^6).

OEIS coverage (local snapshot, 40 terms each, 2,934 lookups): 75 of 289 slow, 1 of 11 monotone, 104 of 2,634 non-monotone (S4-0023).

Follow-up families:
- a_r, b_r: a(n) = a(a(n-2)) + a(n-1-a(n-2)) with r ones or with 1,2,...,r as seed, r = 2..16, to 3*10^7 (`hofcmp.c`, `flipcmp.c`).
- Same rule, all 252 seeds of length 2..7 with first term 1 or 2 and steps 0 or 1, to 4*10^6; then the 105 seeds "1..j, j, j+1..m-1" with m <= 16 (`seed_scan.py`, `check_S4-0044.py`).
- J family: a(n) = a(n-a(n-j)) + a(n-j-a(n-j-1)), j+1 ones, j = 1..7, to 10^7.
- Identity-start family x(n) = x(x(n-k)) + x(n-t-x(n-k)), x(i) = i for i <= r, k = 1..5, t = 0..4, r <= 8, to 10^6.
- Constant seeds k,k,k (k = 1..5) for the C2 rules, looking for closed forms n - floor(n*alpha).

Calibration: Hofstadter Q equals A005185; Conway's sequence gives a(2^k) = 2^(k-1) for k <= 19; Fox's slow three-term sequence equals A278055; flip-G and flip-H as built by `check_S4-0001.py` equal A123070 and A154951.

### 2. gcd-driven recurrences (`rowland.c`)

a(n) = a(n-1) + gcd(f(n), a(n-1)) and relatives, eight variants: f(n) = n+c, n^2+c, n(n+1)/2+c, 2n-1+c, n^3+c; gcd(n, a(n-2)); gcd(n, a(n-1)+c); gcd(n, a(n-1)) + c. 560 parameter choices. Discovery range n <= 10^4, kill range n <= 10^7 (n^3 variant 3*10^6; triangular variant only 10^4, where all 60 members are already dead).

Calibration: start 7 gives non-1 steps 5, 3, 11, 3, 23, 3, 47, 3, 5, 3, 101, 3, 7, 11, 3, 13, 233, ... (A137613).

### 3. Division recurrences (`division.py`, `division_grid.py`, `late_fail_scan.py`)

- Goebel family x(n) = (1 + sum of m-th powers of earlier terms)/n with start a: m = 2..9, a = 2..30, tracked p-adically to n = 700.
- Shifted denominators n+d (d = 1..4), coupled pairs and triples, second order (sum of x(k)x(k-1)), weighted sums (k x(k)^2).
- Somos-k (k = 4..9) and Somos-k plus a constant (264 runs).
- x(n)x(n-2) = x(n-1)^2 + a x(n-1) + b; x(n)x(n-3) = x(n-1)^2 + x(n-2)^2 + c.
- x(n)x(n-4) = x(n-2)(x(n-1)+x(n-3)) + c, c = -6..12, all starts in {1,2,3}^4 (1,539 runs, exact big integers, cut off near 500,000 digits).

Calibration: Goebel fails first at n = 43 (m = 2), 89, 97, 214, 19, 239 (m = 3..7); Somos-4 to Somos-7 integral to n = 400, Somos-8 fails at 17, Somos-9 at 19.

## Survivors

### S4-0001: mirrored Hofstadter trees obey one two-term nested recurrence

Truth: Tested to N. Novelty: Not found by us.

For r >= 2 let F_r(n) = n - F_r(F_r(...F_r(n-1))) (r nested, F_r(0) = 0; r = 2 is Hofstadter's G, r = 3 is H). Let T_r be the tree on 1,2,3,... in which the parent of n is F_r(n), and let flipF_r be the parent function of its left-right mirror image relabelled breadth-first (r = 2: A123070, r = 3: A154951). Define b_r(i) = i for i <= r and

    b_r(n) = b_r(b_r(n-2)) + b_r(n-1-b_r(n-2))   for n > r.

Then b_r(n) = flipF_r(n+2) - 1 for all n. Equivalently g = flipF_r satisfies g(n) = g(g(n-2)+1) + g(n-g(n-2)) - 1 for n >= r+3. The parameter r enters only through the seed.

- Evidence: every r = 2..16, every n up to the last complete tree level below 3*10^7 (between 24,157,815 and 29,421,011 depending on r). Discovery range r = 2..5, n <= 3000.
- Reproduce: `.venv/bin/python areas/recurrences/check_S4-0001.py 300000 8` (pure Python, prints terms); fast: `areas/recurrences/flipcmp 30000000 16` (17 s).
- Prior art checked: A154951 has no formula or recurrence; A123070 carries Letouzey's results for flip-G only; Letouzey, arXiv:1509.02479, proves a recursive equation for flip-G and says the H case remains to be done; arXiv:2502.12615 and arXiv:2410.00529 on generalised Hofstadter functions do not mention mirrored trees; b_3 and b_4 are not in the OEIS; Isgur-Reiss-Tanny, Erickson et al. (arXiv:1105.2351, 1107.3852, 1301.5055, 1509.02613) and Fox (arXiv:2203.09340) treat Conolly-type rules with different trees and unbounded frequencies.
- Related ledger entries: S4-0003 (lemma: x -> n+1-x is a symmetry of the rule, so the all-ones seed gives n+1-b_r), S4-0009 (weak), S4-0010 (killed: b_r - F_r in {0,1} fails at r = 4, n = 16), S4-0011 (weak: holds for r = 3 to 10^7), S4-0042, S4-0043, S4-0044.
- Caveats for the debunker. (1) The unflipped F_r only satisfy an implicit variant F(n) = F(F(n)) + F(n-1-F(n-1)). (2) For r = 2 the statement is decidable (Fibonacci numeration, Walnut); for r = 3, 4 the numeration is Pisot and the method works in principle. (3) A level-by-level induction on the block structure W_k = W_{k-r} W_{k-1} of the mirrored tree, or a tree-pruning argument in the style of Isgur-Reiss-Tanny and Fox, is the natural proof attempt. I did not find a short one, and Letouzey's proof of the simpler r = 2 equation needed a Coq development, but a specialist may regard it as routine; then this is a lemma.

### S4-0044: a two-parameter family of trees from the same rule

Truth: Tested to N. Novelty: Not found by us.

Rule x(n) = x(x(n-2)) + x(n-1-x(n-2)), seed S(j,m) = (1,2,...,j, j, j+1, ..., m-1), 2 <= j < m. Tree: g(2) = g(3) = 1, g(n) = x(n-2)+1; L_k = number of labels at depth k. Put d = m-j-3. Then x is slow, every node has at most 2 children, and for all k >= order+2:
- d <= 0: L_k = L_{k-1} + L_{k-j} (contains the S4-0001 seeds as m = j+1);
- d = 2i, i >= 1: L_k = L_{k-1} + L_{k-r}, r = j+i;
- d = 2i-1, i >= 1: L_k = 2L_{k-1} - L_{k-2} + L_{k-2r-1}, r = j+i-1 (characteristic equation t^(2r-1)(t-1)^2 = 1, obtained by multiplying the equations t^(r-1)(t-1) = 1 and t^r(t-1) = 1 of cases r and r+1 side by side).

- Evidence: law fitted on the 45 seeds with m <= 11 (n <= 4*10^6, at least 27 level equations each); predicted, not refitted, for the 60 seeds with m = 12..16: 41 to 87 consecutive level equations hold per seed, orders up to 25. The 15 seeds with m = 6..8 also hold to n = 3*10^7.
- Reproduce: `.venv/bin/python areas/recurrences/check_S4-0044.py 4000000 3 16` (uses the compiled `nested_dump`); pure Python: `.venv/bin/python areas/recurrences/check_S4-0044.py 300000 3 12 pure`.
- Prior art: the sequences for S(2,6), S(3,7), S(2,7), S(2,8) and the case-(iii) level-size sequences are not in the local OEIS snapshot; two arXiv queries plus the reading done for S4-0001 found nothing.
- Caveats. Found late, so the searches are thinner than for S4-0001. The statement is about level sizes; the trees themselves are identified only for m = j+1. Their level child-count words are not concatenations of 2 to 4 whole earlier level words (lags up to 8), so the simple gluing of S4-0001 does not explain the law. Same proof risk as S4-0001. x(n)/n at 4*10^6 differs in the 4th digit between seeds sharing a case-(iii) recurrence, so the slope may converge slowly there.

### S4-0002: a nested recurrence solved exactly by a sqrt(2) Beatty-type sequence

Truth: Tested to N. Novelty: Not found by us.

a(1) = a(2) = a(3) = 2, a(n) = a(a(n-3)) + a(n-1-a(n-2)). Then a(n) = 2(n - floor(n/sqrt 2)) for all n.

- Evidence: every n <= 10^7, exact test 2m^2 <= n^2 < 2(m+1)^2. Discovery range n <= 150.
- Reproduce: `.venv/bin/python areas/recurrences/check_S4-0002.py 1000000`.
- Prior art: n - floor(n/sqrt 2) is A194920 up to indexing, with no nested recurrence listed; Cloitre (arXiv:2604.10822) finds floor(n/sqrt(r)+d) as solutions of a different self-referential equation; Celaya-Ruskey (arXiv:1307.0153) treat G-type nestings. None contains this rule.
- Caveats. Sporadic: constant seeds k,k,k (k = 1..5) on the same rule shapes gave only golden-ratio dilations otherwise. Inside a decidable class: provable in principle by Walnut in the Ostrowski numeration of sqrt 2 (Schaeffer-Shallit-Zorcic, arXiv:2402.08331). The slope equation of the rule is satisfied by every slope, so sqrt 2 comes from the seed.

## Weak candidates worth a second look

- S4-0042: c(1..3) = 1,2,3, c(n) = c(c(n-3)) + c(n-1-c(n-3)). c(n-2)+1 is the parent function of a tree whose level child-count words satisfy W_k = W_{k-3} W_{k-1} for k = 5..36 (labels to 1,427,441): a third tree with the growth of the H-tree, neither H nor flip-H. `.venv/bin/python areas/recurrences/check_S4-0042.py 300000`.
- S4-0013: J-family frequency law, j = 1..7 to 10^7 (Conolly's sequence is j = 1).
- S4-0015, S4-0016: a(2^k) = 2^(k-1) and 2^(k-1)+1 for two Q-type rules, k <= 23.
- S4-0037, S4-0039: x(n)x(n-4) = x(n-2)(x(n-1)+x(n-3)) + c from four ones is integral for every c tried to n = 40 (Laurentness checked symbolically to n = 11); with start 1,1,1,2 integrality holds exactly for even c. Probably a Laurent-phenomenon statement, hence weak.
- S4-0028: gcd(n^2+c, a(n-1)): 63 of 132 members show only 1-or-prime steps to 10^7, with at most 30 non-1 steps each; too little evidence given that the siblings S4-0026/27 died late.
- S4-0011, S4-0012, S4-0009: b_3 - H in {0,1}; golden closed form; coincidence of two rule variants.

## Lemmas (proved, `proofs/`)

- S4-0003: x -> n+1-x maps solutions of x(n) = x(x(n-2)) + x(n-1-x(n-2)) to solutions.
- S4-0004: quasi-linear solution a(n+6) = a(n)+3.
- S4-0005: x(n)x(n-2) = x(n-1)^2 + a x(n-1) + b linearises through a conserved quantity.
- S4-0006: x(n)x(n-3) = x(n-1)^2 + x(n-2)^2 + c has a Markov-type invariant; integrality from 1,1,1 follows.
- S4-0007: the gcd(n, a(n-2)) variant is Rowland's sequence in disguise: a(2m) = R(m) + m + 1.
- S4-0008: three Rowland reparametrisations.

## Instructive kills

- S4-0038: x(n)x(n-4) = x(n-2)(x(n-1)+x(n-3)) + c. With c = 0 and start 1,1,3,3, x(4)..x(45) are integers, x(45) has 181,754 digits, and x(46) is a fraction. With c = 8 and start 3,2,1,2 integrality lasts to x(49) (448,215 digits) and fails at n = 50.
- S4-0017, S4-0018, S4-0019: three chaotic nested sequences well defined for more than 680,000 terms, dying at n = 879,569, 686,718 and 684,913. A cutoff of 5*10^5 would have called them immortal.
- S4-0030: the cubic Goebel sequence started at 11 is integral for 600 terms and fails at n = 601 (instance of the (k,l)-Goebel family, hence Known).
- S4-0026, S4-0027: Rowland-type rules with n^2, 2n-1, n^3+2 produce 55, 17 and 13 prime steps and then a composite one (25 at n = 19,385; 57 at n = 21,974; 187 at n = 214,515).
- S4-0010: b_r - F_r in {0,1} holds for r = 2, 3 and fails for r = 4 at n = 16.
- S4-0014: a(2^k) = 2^(k-1) holds in the J family for j = 1, 3, 7 and fails for j = 2 at k = 4.
- S4-0043: "every slow solution of the b-rule is a tree with at most two children per node" is false: seed 1,2,3,3,4,4 gives a node with 22 children, although its level sizes are exactly Fibonacci. Census of 252 seeds: 12 die, 92 not slow, 148 slow (36 distinct tails). (First recorded with a wrong counterexample from a string-length bug; corrected.)
- S4-0036: x(n)x(n-3) = x(n-1)^2 + x(n-2)^2 + 3 from 1,1,2 is integral for ten terms, then not; the invariant of S4-0006 explains it.
- S4-0040: adding any nonzero constant to Somos-4..7 destroys integrality by n = 15 in all 264 runs.

## Data tables

Goebel-type first non-integer index, rows m = 2..9, columns start a = 2..30:

    m=2: 43,7,17,34,17,17,51,17,7,34,17,17,43,67,59,7,61,43,17,17,43,17,7,43,17,17,34,17,17
    m=3: 89,89,89,89,31,151,79,89,79,601,197,151,158,197,151,89,158,79,89,89,79,151,197,31,79,89,193,89,79
    m=4: 97,17,23,97,149,13,13,83,23,13,97,23,67,173,157,67,23,23,13,13,97,194,13,97,67,23,17,46,97
    m=5: 214,43,139,107,269,107,214,139,251,107,263,263,139,139,107,43,139,107,251,139,139,139,139,269,43,367,367,107,107
    m=6: 19,83,13,19,13,37,13,37,347,19,37,37,37,37,59,13,109,13,83,13,89,37,19,83,47,19,83,109,13
    m=7: 239,191,359,419,127,127,239,191,239,461,191,127,191,239,359,127,419,191,239,191,239,127,239,359,191,461,191,239,127
    m=8: 37,7,23,37,23,37,17,23,7,37,17,37,23,37,37,7,23,67,31,23,37,31,7,17,37,17,59,17,61
    m=9: 79,127,158,79,103,103,163,103,163,79,79,158,158,127,103,179,79,79,103,79,79,79,79,163,79,79,79,79,127

Rowland's rule from starts 1..120: by n = 10^7 the 120 trajectories have merged into 9, with a(10^7) in {10000000 (start 1), 10000002 (starts 2, 3), 20893402, 22137004, 22993888, 23300560, 25567090, 25784452, 29952460} (S4-0025).

Identity-start family x(n) = x(x(n-k)) + x(n-1-x(n-k)), x(i) = i (i <= r), slopes x(10^6)/10^6, all slow: k = 2: 0.618034, 0.682328, 0.724492, 0.754879, 0.778091, 0.796543, 0.811648 (r = 2..8, roots of x^r + x = 1); k = 3: 0.682329, 0.745032, 0.774863, 0.795320, 0.811352, 0.827633 (r = 3..8); k = 4: 0.749662, 0.784513, 0.812867, 0.828943, 0.841154 (r = 4..8); k = 5: 0.789276, 0.815887, 0.834074, 0.849945 (r = 5..8).

## Leads not chased

1. Prove S4-0001 and S4-0044: describe the trees of S4-0044 (their level words are not simple gluings), then try tree pruning. For r = 2, 3 a Walnut run would settle S4-0001 mechanically.
2. Other slow seeds of the b-rule (S4-0043): level sizes are exactly 2^k for the seed 1,1,2,3,3 and exactly Fibonacci for 1,2,3,3,4,4, with unbounded numbers of children; 23 of 36 distinct slow tails have an exact linear recurrence for the level sizes of order <= 7. Is every slow solution of this rule "level-linear"?
3. Identity-start family for k >= 3: which numbers are the slopes 0.745032 (k=3, r=4), 0.749662 (k=4, r=4), 0.789276 (k=5, r=5)? Only (k,r) = (3,3) was identified (S4-0042).
4. The k = 4, t = 2 family has slopes 0.618034, 0.618034, 0.682330, 0.682330, 0.724492 for r = 4..8 and looks like two-fold dilations of the flip family; not verified.
5. S4-0002: is there a parametric family behind the sqrt(2) closed form?
6. S4-0037: prove the Laurent property with c as a variable; explain the parity rule S4-0039 and the very late failures S4-0038.
7. 214 of the 289 slow grid sequences and 2,530 of the non-monotone ones are not in the OEIS; only slow ones with recognisable slopes were examined. `data/nested_classified.json` lists them; `sequences.jsonl` has 60 terms of each.
8. Goebel table: first-failure indices are primes or twice primes (the known mechanism); not examined further.
9. gcd rule with n^2+c: the 63 clean members of S4-0028 need runs to 10^9 or a Rowland-style regime proof.

## Files

- `nested.c`, `gen_specs.py`, `analyze_nested.py`, `nested_dump.c`, `nd.py`, `seed_scan.py`: nested recurrences.
- `hofcmp.c`, `flipcmp.c`, `check_S4-0001.py`, `check_S4-0002.py`, `check_S4-0042.py`, `check_S4-0044.py`, `check_misc.py`: checks.
- `rowland.c`: gcd variants. `division.py`, `division_grid.py`, `late_fail_scan.py`: division recurrences.
- `proofs/S4-0003.md` to `proofs/S4-0008.md`.
- `record.py`: wrote entries 1 to 41 (do not rerun with `--write`); entries 42 to 44 were added through the Ledger API.
- `sequences.jsonl`: 3,850 sequences for the cross-area matching pass.
- `data/`: grid specifications and outputs. Binaries are built with `gcc -O2 -o X X.c`.

## Engine notes

- `oeis.lookup_local` costs about 0.25 s per call; 2,934 lookups took about 12 minutes of wall time. A batch interface would help.
- `budget` only measures Python inside the context manager. Compiled jobs were re-timed with `budget_rerun.py`; the long gcd runs and the late-failure scan are logged with hypothesis counts but without CPU time.
- `kill.extend` was not used for the 10^7-term runs; that kill stage is in the C drivers.
- Python's 4,300-digit limit on int-to-str conversion crashed the first division-grid run; `sys.set_int_max_str_digits(0)` is needed.
- `hunter validate` reports only global conditions (`paper/claims.json` missing, total ledger size).
- The hunter's own `rowland.c` uses trial division and stalled on the triangular variant at 10^7; that variant was run to 10^4 only.
