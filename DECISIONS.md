# Decisions made on the user's behalf

Newest last. Each entry: what was decided, and why.

1. **Push to the public branch with a draft PR.** Asked the user, because the brief says "no uploads" and the repository is public. Answer: push. Nothing else leaves the machine (no OEIS submissions, no hosted page, no email).
2. **OEIS bulk snapshot is not committed.** `cache/oeis/stripped.gz` and `names.gz` are downloaded once by `python -m hunter fetch-oeis` and git-ignored. Reason: 42 MB of someone else's licensed data does not belong in this repository. Individual cached query replies are committed so the query log can be audited offline.
3. **Python + python-flint for the engine, Go for the independent implementations.** Reason: flint gives exact integers, rationals, matrices and rigorous real balls; Go has big integers in its standard library, so a second implementation in Go shares no code and no libraries with the first.
4. **mpmath pinned below 1.4.** sympy 1.14 requires it.
5. **Seven hunting strategies in the first wave, not four.** Partition identities, round enumerations, pattern-avoidance census, self-referential recurrences, congruences, cellular automata, exact expansions of constants. Reason: the brief prefers several unrelated areas, and a wider first wave makes the yield comparison meaningful. Each hunter is asked to use one core.
6. **Refuted candidates get novelty "Not found by us — no searches run: refuted first".** The brief requires exactly one novelty label per claim; looking up a false statement would waste polite query budget.
7. **A ledger candidate is a statement that held on its whole discovery range.** Hypotheses that failed on sight are counted (`raw_hypotheses` in `ledger/budget/`) but are not ledger rows. Reason: otherwise the 200-candidate target could be met with noise.
8. **Entry bar of 40 surplus bits** (evidence after subtracting fitted parameters and the log of the number of hypotheses tried). Below that a pattern that held is recorded as `weak`. Reason: with searches of up to about a million comparisons, 40 bits leaves roughly a one-in-a-million chance of a coincidence per search.
9. **Parallel hunters run as background agents rather than a scripted workflow.** Reason: I can read each report as it lands and redirect budget without waiting for the whole batch.
