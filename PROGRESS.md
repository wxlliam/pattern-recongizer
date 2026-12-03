# Progress

Plan: `/root/.claude/plans/root-claude-uploads-3f2c3070-032d-5684-reflective-mist.md` (phases below).

| Phase | State |
|---|---|
| 0. Scaffold, venv, OEIS snapshot | done |
| 1. Prior systems survey (`docs/PRIOR_SYSTEMS.md`), traps (`docs/TRAPS.md`) | done |
| 2. Engine core + calibration suite (15 tests) | done |
| 3. Wave 1: seven hunters in parallel | done; reports in `areas/*/REPORT.md` |
| 4. Yield comparison, wave 2 | comparison done (DECISIONS 14-16); wave-2 hunters running on S3 (`areas/patterns/wave2/`), S5 (`areas/congruences/wave2/`), S2 (`areas/round/wave2/`); cross-area pass recorded as S8-0001..0010 |
| 5. Debunking (3 attacks per candidate) | see table below |
| 6. Independent recomputation in Go | claim 1 done (`independent/claim_01/`); graveyard running (`independent/graveyard/`) |
| 7. Paper, reproduce.sh, validate, final report | `verify/claim_01.py`, `verify/graveyard.py` written; paper text and figures not started |

## Debunk verdicts

| tag | ledger | verdict | consequence |
|---|---|---|---|
| powersum | S5-0003 | KNOWN (Beluhov arXiv:2506.12789 Prop. 3) | status known |
| fliptree | S4-0001 | TRIVIAL (one-page proof; Cloitre 2026 Thm 14 in tree language) | lemma, novelty Known |
| graycode | S6-0016 | PROVED-NONTRIVIAL (proof in `debunk/graycode/proof.md`) | paper claim 1; proof audit running (`debunk/graycode/audit/`) |
| trinomial | S5-0001 | TRIVIAL (20-line proof via three Lucas sequences) | lemma, Proven / Not found by us |
| cyclicgap | S1-0001 | TRIVIAL (corollary of Xiong-Keith 2019 via Russell 2023) | lemma, novelty Known |
| delannoy | S2-0004..7 | running | |
| autocorr | S6-0030 | running | |
| cyclesinv | S3-0001 | running | |
| ascentsyt | S3-0051 | running | |
| fixedpoint | S3-0002 | running | |
| sqrt2nest | S4-0002 | running | |
| thuemorse16 | S5-0004 | running | |

Not yet sent to debunking: S4-0044, S3-0048 (Baxter), S3-0049, S3-0041..0045, S3-0050, S3-0052, S3-0003..0012, and whatever wave 2 returns.

Reports from sub-agents arrive as text (the harness blocks their REPORT.md writes); the coordinator saves them as `debunk/<tag>/REPORT.md` or `areas/<area>/REPORT.md` and applies the verdict with `tools_apply_verdict.py <tag> key=value ...`.

## Paper plan

- Numbered findings = candidates whose debunk verdict is SURVIVES or PROVED-NONTRIVIAL. Each needs `verify/claim_NN.py` -> `evidence/claim_NN.json`, `independent/claim_NN/` (Go), `paper/findings/claim_NN.html`, a figure in `paper/figures.py`, an entry in `paper/claims.json`, and ledger status `paper`.
- "Lemmas" section: proved statements that were explained away (S5-0001, S4-0001, S1-0001, ...), with labels.
- "Graveyard": eleven instructive kills, recomputed by `verify/graveyard.py` and independently by `independent/graveyard/`.
- Strategy yield table (CPU hours are hunters' estimates, `ledger/budget/estimates.json`).
- If fewer than five findings survive, present fewer and say why.

## Resuming after a context reset

1. `git log --oneline` and this file.
2. `.venv/bin/python -m hunter ledger` for counts and current top survivors; `.venv/bin/python -m hunter yield` for the strategy comparison.
3. `ls debunk/*/verdict.json` against the table above; any tag with a verdict.json but no REPORT.md still has to be processed.
4. Paper claims are registered in `paper/claims.json`; `.venv/bin/python -m hunter validate` lists what is still missing.

Note: the repository had no default branch, so the working branch became the default and no pull request can be opened against it.
