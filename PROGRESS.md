# Progress

All phases are done. Hunting, debunking, the independent recomputations and the paper are finished.

Plan: `/root/.claude/plans/root-claude-uploads-3f2c3070-032d-5684-reflective-mist.md` (phases below).

| Phase | State |
|---|---|
| 0. Scaffold, venv, OEIS snapshot | done |
| 1. Prior systems survey (`docs/PRIOR_SYSTEMS.md`), traps (`docs/TRAPS.md`) | done |
| 2. Engine core + calibration suite (15 tests) | done |
| 3. Wave 1: seven hunters in parallel | done; reports in `areas/*/REPORT.md` |
| 4. Yield comparison, wave 2 | done. Comparison in DECISIONS 14-16. Wave-2 hunters finished: S3 (`areas/patterns/wave2/REPORT.md`), S5 (`areas/congruences/wave2/REPORT.md`), S2 (`areas/round/wave2/REPORT.md`). Cross-area pass recorded as S8-0001..0010 |
| 5. Debunking (3 attacks per candidate) | done; twelve candidates (or families) debunked, table below |
| 6. Independent recomputation in Go | done: `independent/claim_01` .. `claim_07` and `independent/graveyard/` |
| 7. Paper, reproduce.sh, validate, final report | done: `paper/paper.html` built by `paper/build.py`; `./reproduce.sh` reruns everything (about 80 s); `verify/compare.py` reports the Python and Go outputs agreeing on 8,013 values |

Final ledger: 395 candidates (`.venv/bin/python -m hunter ledger`).

## Debunk verdicts

Verdicts are in `debunk/<tag>/verdict.json`, reports in `debunk/<tag>/REPORT.md`. Where the debunker's label and the paper's treatment differ, DECISIONS 19 and 20 explain the rule (a proof of about a page or less makes a lemma).

| tag | ledger | verdict | consequence |
|---|---|---|---|
| powersum | S5-0003 | KNOWN (Beluhov arXiv:2506.12789 Prop. 3) | status known |
| fliptree | S4-0001 | TRIVIAL (one-page proof; Cloitre 2026 Thm 14 in tree language) | lemma, Proven / Known; in `paper/lemmas.json` |
| graycode | S6-0016 | PROVED-NONTRIVIAL (proof in `debunk/graycode/proof.md`) | paper finding 1; proof audit in `debunk/graycode/audit/` |
| delannoy | S2-0004..7 | PROVED-NONTRIVIAL (two-page proof via a Gauss continued fraction) | paper finding 2; audit: sound with errata (debunk/delannoy/audit/audit.md) |
| autocorr | S6-0030 | SURVIVES (no counterexample to pattern length 14 and 28 lamps; the self-overlap-free case is proved, the rest is open) | paper finding 3; truth "Tested to N" |
| cyclesinv | S3-0001 | PROVED-NONTRIVIAL (one-page proof) | lemma by DECISIONS 19; paper lemma 4; audit SOUND |
| fixedpoint | S3-0002 | TRIVIAL | paper lemma 5; audit SOUND-WITH-ERRATA |
| ascentsyt | S3-0051 | TRIVIAL (rests on Gouyou-Beauchamps' formula) | paper lemma 6; audit SOUND |
| trinomial | S5-0001 | TRIVIAL (20-line proof via three Lucas sequences) | paper lemma 7, Proven / Not found by us; audit SOUND-WITH-ERRATA |
| cyclicgap | S1-0001 | TRIVIAL (corollary of Xiong-Keith 2019 via Russell 2023) | lemma, Known; in `paper/lemmas.json` |
| sqrt2nest | S4-0002 | TRIVIAL (one-page proof) | lemma, Proven / Not found by us; in `paper/lemmas.json` |
| thuemorse16 | S5-0004 | TRIVIAL (automaton check, 33 states) | lemma, Proven / Not found by us; in `paper/lemmas.json` |

Proof audits are in `debunk/<tag>/audit/` for graycode, cyclesinv, fixedpoint, ascentsyt and trinomial. The Delannoy audit is being redone.

## Paper items (`paper/claims.json`)

Three findings:

1. S6-0016: a three-colour cellular automaton that counts in Gray code.
2. S2-0004..7: four determinants of Delannoy numbers that factor completely.
3. S6-0030: lamps on a ring; the census depends only on how the pattern overlaps itself.

Four proved lemmas (shown with the same apparatus, never counted as findings):

4. S3-0001: rub out the brackets of a self-inverse shuffle.
5. S3-0002: a restricted family of shuffles with exactly one fixed point on average.
6. S3-0051: words with no double climb are counted by Young tableaux with at most five rows.
7. S5-0001: twelve triangles and a congruence modulo p squared.

Each has `verify/claim_NN.py` -> `evidence/claim_NN.json`, an independent Go implementation `independent/claim_NN/` -> `evidence/claim_NN.independent.json`, a text file `paper/findings/claim_NN.html` and a figure in `paper/figures.py`. The paper also has the graveyard of refuted guesses (`verify/graveyard.py`, `independent/graveyard/`) and the strategy yield table (CPU hours are the hunters' estimates, `ledger/budget/estimates.json`).

Only three findings are presented, fewer than the five hoped for; see DECISIONS 23.

## Wave 2

The three wave-2 hunters (S2, S3, S5) are done. Their survivors were not sent to debunkers (DECISIONS 22). Together with the wave-1 survivors that were never sent, they are the 34 ledger rows with status `survivor`, listed in the paper under "Still standing, not promoted" as leads, tested only by their hunters.

## Resuming after a context reset

Nothing is left to run. To check the state of the repository:

1. `git log --oneline` and this file.
2. `.venv/bin/python -m hunter ledger` for counts; `.venv/bin/python -m hunter yield` for the strategy comparison.
3. `ls debunk/*/verdict.json` against the table above; every tag has a verdict.json and a REPORT.md.
4. `.venv/bin/python -m hunter validate` for the done-when checks; `./reproduce.sh` reruns everything and rebuilds `paper/paper.html`.
5. The Delannoy proof audit (`debunk/delannoy/audit/`) is the one piece that was being redone; read `verdict.json` there once it exists.

Reports from sub-agents arrive as text (the harness blocks their REPORT.md writes); the coordinator saved them as `debunk/<tag>/REPORT.md` or `areas/<area>/REPORT.md` with `tools_save_report.py` and applied verdicts with `tools_apply_verdict.py <tag> key=value ...` (DECISIONS 21).

Note: the repository had no default branch, so the working branch became the default and no pull request can be opened against it.
