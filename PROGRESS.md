# Progress

Plan: `/root/.claude/plans/root-claude-uploads-3f2c3070-032d-5684-reflective-mist.md` (copied in spirit below).

| Phase | State |
|---|---|
| 0. Scaffold, venv, OEIS snapshot | done |
| 1. Prior systems survey (`docs/PRIOR_SYSTEMS.md`), traps (`docs/TRAPS.md`) | done |
| 2. Engine core + calibration suite (15 tests) | done |
| 3. Wave 1: seven hunters in parallel | S2, S4, S5, S6, S7 reported (reports in `areas/*/REPORT.md`); S1, S3 still running |
| 4. Yield comparison, wave 2 | not started |
| 5. Debunking agents (3 attacks per paper candidate) | running: delannoy (S2-0004..7), fliptree (S4-0001), autocorr (S6-0030), powersum (S5-0003), graycode (S6-0016), trinomial (S5-0001); output in `debunk/<tag>/` |
| 6. Independent recomputation in Go | not started |
| 7. Paper, reproduce.sh, validate, final report | not started |

## Resuming after a context reset

1. `git log --oneline` and this file.
2. `.venv/bin/python -m hunter ledger` for counts and current top survivors; `.venv/bin/python -m hunter yield` for the strategy comparison.
3. Each hunter leaves `areas/<area>/REPORT.md`.
4. Paper claims are registered in `paper/claims.json`; `.venv/bin/python -m hunter validate` lists what is still missing.

## Strategies (wave 1)

S1-partitions · S2-round · S3-patterns · S4-recurrences · S5-congruences · S6-automata · S7-constants

## Built while wave 1 runs

- `hunter/crossarea.py` (cross-area sequence matching over `areas/*/sequences.jsonl`)
- `reproduce.sh`, `verify/compare.py` (evidence format: JSON with a top-level `data` object; integers as decimal strings)
- `docs/DEBUNK_PROTOCOL.md`, `docs/INDEPENDENT_PROTOCOL.md` (briefs for phases 5 and 6)
- `paper/build.py` (needs `paper/claims.json`, `paper/frontmatter.html`, `paper/findings/claim_NN.html`, `paper/figures.py`)

Note: the repository had no default branch, so the working branch became the default and no pull request can be opened against it.

## Wave 1 survivors so far (before debunking)

| id | one line | hunter's own doubt |
|---|---|---|
| S2-0004..0007 | Toeplitz±Hankel determinants of central Delannoy numbers are explicit products (n ≤ 130) | probably explainable via free-fermion / ASM 2-enumeration |
| S4-0001 | mirrored Hofstadter F_r trees all obey b(n)=b(b(n-2))+b(n-1-b(n-2)) (r ≤ 16, n ≤ 2.4e7) | may fall to tree-pruning induction |
| S4-0044 | same rule, seeds 1..j,j,..,m-1: level sizes obey explicit linear recurrences | found late, thin searches |
| S4-0002 | a(1..3)=2, a(n)=a(a(n-3))+a(n-1-a(n-2)) equals 2(n-floor(n/sqrt2)) (n ≤ 1e7) | sporadic; decidable by Walnut in principle |
| S5-0001 | trinomial partial sums mod p^2 for rational-angle triangles | probably a Sun–Tauraso corollary |
| S5-0003 | v2 of sum of even powers of binomial row = number of binary 1s of n | probably short proof |
| S5-0004 | A244973(n) ≡ Thue–Morse sign mod 16 | provable in principle (Rowland–Yassawi) |
| S6-0030 | flip-if-you-see-B ring maps: cycle statistics depend only on autocorrelation of B | none found; not a conjugacy |
| S6-0016 | 3-colour totalistic code 1749: total = 2·inverse-Gray(n)+1 (n ≤ 20000) | provable by induction, half done |

Not yet sent to debunking: S4-0044, S4-0002, S5-0004, and whatever S1 and S3 return.
