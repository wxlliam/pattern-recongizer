# Progress

Plan: `/root/.claude/plans/root-claude-uploads-3f2c3070-032d-5684-reflective-mist.md` (copied in spirit below).

| Phase | State |
|---|---|
| 0. Scaffold, venv, OEIS snapshot | done |
| 1. Prior systems survey (`docs/PRIOR_SYSTEMS.md`), traps (`docs/TRAPS.md`) | traps done; survey agent running |
| 2. Engine core + calibration suite (15 tests) | done |
| 3. Wave 1: seven hunters in parallel | starting |
| 4. Yield comparison, wave 2 | not started |
| 5. Debunking agents (3 attacks per paper candidate) | not started |
| 6. Independent recomputation in Go | not started |
| 7. Paper, reproduce.sh, validate, final report | not started |

## Resuming after a context reset

1. `git log --oneline` and this file.
2. `.venv/bin/python -m hunter ledger` for counts and current top survivors; `.venv/bin/python -m hunter yield` for the strategy comparison.
3. Each hunter leaves `areas/<area>/REPORT.md`.
4. Paper claims are registered in `paper/claims.json`; `.venv/bin/python -m hunter validate` lists what is still missing.

## Strategies (wave 1)

S1-partitions · S2-round · S3-patterns · S4-recurrences · S5-congruences · S6-automata · S7-constants
