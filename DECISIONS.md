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
10. **Hunter reports are saved by the coordinator.** The harness refuses report-file writes from sub-agents, so each hunter returns its report as text and the coordinator saves it as `areas/<area>/REPORT.md`, marked as such. Nothing was done to get around the refusal.
11. **Debunking started before wave 1 finished.** Five hunters had reported and their cores were idle, so six debunking agents were launched on the strongest survivors (Delannoy determinants, mirrored Hofstadter trees, autocorrelation ring maps, binomial power sums, the Gray-code automaton, the trinomial supercongruence) while S1 and S3 were still running. Reason: debunking is the bottleneck for the paper, and a survivor that dies early should not attract wave-2 budget.
12. **Debunkers get the formal statement and a list of attack directions, not the hunter's reasoning.** They may read the hunter's code only after producing their own numbers.
13. **Large regenerable intermediate data and compiled binaries are not tracked** (`.gitignore`). Sources and the scripts that rebuild the data are.
14. **Compute per strategy is taken from the hunters' own estimates where the meter could not see it.** `budget()` only times the Python process that calls it; compiled census and simulation runs were invisible (S6 logged 0.13 s for about 30 CPU-minutes). `ledger/budget/estimates.json` now carries each hunter's stated figure, and `hunter yield` marks those rows `estimate`. Reason: the comparison the brief asks for is meaningless with under-counted hours, and a marked estimate is more honest than a precise wrong number.
15. **Wave 2 goes to S3 (pattern classes), S5 (congruences) and S2 (round determinants).** Survivors per CPU-hour before debunking: S3 33, S5 18, S2 11.6, S4 6.2, S6 4.0, S1 0, S7 0. The three wave-2 hunters are each steered at the kind of statement that survived in their area (cycle structure inside pattern classes; exact valuation and digit laws; Toeplitz plus Hankel determinants and the lattices wave 1 skipped) rather than repeating the wave-1 grid. Caveat recorded at the time: this ranking uses survivors that had not yet been through debunking, because waiting for all verdicts would have left the machine idle. The table is recomputed after debunking in the paper.
16. **S1 and S7 get no wave-2 budget.** S7 (expansions of constants) produced no survivor in about one CPU-hour over 33 million screened expansions: everything regular had a proof or a reference. S1 (partition identities) produced three proved families and no unproved survivor; its remaining leads are of the same provable kind.
17. **Cross-area matches are recorded under their own strategy name, `S8-crossarea`,** with the coordinator as source. They cost about a minute of compute, so they are left out of the per-hour comparison.
18. **The "new"/"novel" check on `novelty_detail` stays strict** even though it rejected an innocent phrase ("a new maximum") from one hunter. Reason: rewording costs nothing, and a loophole in that check is worse than a false alarm.

## 19. One-page proofs make lemmas, whatever the debunker called them

Debunkers disagreed on where "trivial" ends: three labelled a one-page elementary proof TRIVIAL (S3-0002, S3-0051, S5-0001) and one labelled a proof of the same length PROVED-NONTRIVIAL (S3-0001), each saying the label was the coordinator's call. The brief says "if a short, elementary proof exists, the pattern is a lemma, not a discovery. Keep it, labelled as such." Rule adopted: a complete proof of about one page or less with elementary tools makes the statement a **lemma** (ledger status `lemma`, truth `Proven`), regardless of the debunker's word. S6-0016 (Gray-code automaton) stays a finding: its proof runs a page and a half, needs two nested inductions, and the auditor had to expand five steps; the paper says plainly that a reader may still call it a lemma.

Reason: the error the brief fears most is overclaiming. Under-ranking a proved statement costs little, because lemmas are kept.

## 20. The paper shows proved lemmas next to findings, with the same apparatus

Lemmas that are `Proven`, `Not found by us` and went through a fresh debunker (S3-0001, S3-0002, S3-0051, S5-0001) are presented in the paper with statement, picture, labels, proof sketch, a `verify/` script and an independent Go recomputation, under the heading "lemma" and never counted as findings. `paper/claims.json` carries `"kind": "finding"` or `"kind": "lemma"`; the validator requires ledger status `paper` for the first and `lemma` for the second.

Reason: the brief asks to keep lemmas "labelled as such", and a curious reader gets more from five illustrated true statements with honest labels than from one finding and a table.

## 21. Sub-agent reports are saved from their hand-back text

The harness refuses sub-agent writes of files named REPORT.md. `tools_save_report.py` copies the report text out of the agent's transcript unchanged and adds one line saying the coordinator saved it.

## 22. Wave-2 survivors were not sent to debunkers

The three wave-2 hunters (S2, S3, S5) finished with survivors of their own. None was sent to a blind debunker. They are listed in the paper under "Still standing, not promoted", as leads, together with the wave-1 survivors that were never sent.

Reason: twelve debunks had already shown that most hunter survivors are explained or found in print, and the paper says so. Presenting untested leads as findings would overclaim.

## 23. The paper presents three findings, not five to ten

The brief hoped for five to ten findings. The paper has three (S6-0016, S2-0004..7, S6-0030) and four proved lemmas shown separately.

Reason: the brief allows fewer, with an explanation. Only three candidates survived a blind debunker without a proof of a page or less (DECISIONS 19), so adding more would have meant relabelling lemmas or untested leads as findings.

## 24. Smaller models for sub-agents from the final stage on

From the final stage on, sub-agents ran on smaller models at the user's request. The audit of the Delannoy proof, which had been interrupted, was restarted on one. Its result is in `debunk/delannoy/audit/verdict.json` once written.

Reason: the user asked for it. No result in the paper depends on which model ran an audit, because each audit's checks are scripts in `debunk/<tag>/audit/` that can be rerun.

## 25. Round 2: the covering-design search stops after its scoping round

One small round (40 parameter sets, about 54 core-minutes) matched the frozen La Jolla table on 12 easy instances, fell short on 28 and improved none. Plain annealing is already 1 to 3 blocks behind the best-known sizes at a few thousand t-subsets, and those entries come from thirty years of dedicated heuristics and algebraic constructions.

Reason: the scoping round existed to find out cheaply whether the table has reachable slack; it does not, at this budget. The code, checker and results stay in `areas/coverings/`. No second math target is started without the user's say, because the user asked to limit compute. The downloaded table (8 MB) is not tracked; `areas/coverings/fetch.py` fetches it again.

## 26. Round 2: the data tool was attacked before any real file was read

A second agent ran 600 synthetic runs in 20 families shaped like real exports (heavy-tailed returns, bank transactions, drifting product mix, long-format panels, leaked future columns, wrongly parsed dates). Before fixes, six families produced false survivors in 25 to 30 of 30 runs; after eight method fixes, each with a regression test, all 20 families gave zero. Known gaps left open: no detector for recurring payments (small monthly groups are never found), mechanical but inexact relations (revenue against quantity) are reported as unexplained, and row order is treated as time when there is no date column.

Reason: the author's own calibration used Gaussian noise and random walks only, which is not what financial exports look like. Scripts are in `debunk/tabular/`.
