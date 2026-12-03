# Traps, and how the engine is built around them

Written before any hunting. The survey of earlier systems is in `PRIOR_SYSTEMS.md`; this file turns their failure modes into rules the code enforces. Each trap names the place in the engine that deals with it.

## 1. Small cases lie

A pattern that holds for the first 10 or 40 cases can still be false. Göbel's sequence is an integer 42 times in a row and then is not. The circle-division counts run 1, 2, 4, 8, 16 and then 31.

- The data that suggested a pattern (discovery range) and the data that tests it (holdout range) are kept apart. `hunter/kill.py`.
- The holdout must contain at least as many data points as the discovery range, unless the compute frontier was reached, and the ledger says which.
- A candidate that passes is labelled **Tested to N**, never "true". Only a written proof earns **Proven**.
- `tests/test_calibration.py` checks that the kill stage does kill Göbel (at 43), circle division (at 6) and Euler's prime polynomial (at 40).

## 2. Looking in a million places

Compare a million pairs of sequences on 8 terms and some will agree by accident. The more hypotheses a search tries, the more agreement each hit needs.

- Every candidate records `hypotheses_tried` and `surplus_bits`: information in the agreeing terms, minus 8 bits per fitted parameter, minus log2(hypotheses tried). `hunter/detect/match.py`.
- Default entry bar is 40 surplus bits. Below that a pattern is logged as `weak`, not `survivor`.
- Constant, tiny-valued and near-empty sequences match everything and are skipped (`is_boring`).

## 3. Formulas that fit because they are flexible

A recurrence with 12 free coefficients fits any 12 numbers.

- Guessers only report a fit when the linear system had at least `margin` more equations than unknowns, and they report how many (`check_terms`). `hunter/detect/recur.py`.
- Modular guesses are cross-checked with a second prime and then re-solved exactly.

## 4. True for a boring reason

Most machine-found truths are instances of a general theorem. These are lemmas. They stay in the ledger, labelled as lemmas.

| Generic reason | Typical disguise | Where handled |
|---|---|---|
| Both sides have constant-coefficient linear recurrences | "these two counts agree" | `explain.prove_cfinite_equality` gives a finite proof |
| Finite-state counting (transfer matrix) | any count of strip tilings, CA preimages, walks on a fixed graph | certified C-finite; equalities and congruences follow |
| Eventually periodic mod m | "a(n) is always even when n ≡ 2 mod 3" for a C-finite or polynomial sequence | `auto_explain` tags |
| Gauss congruences | "a(p) ≡ a(1) mod p" for traces, cyclic counts, necklace-type counts | `explain.satisfies_gauss` |
| Lucas / Kummer | congruences and valuations of single binomial coefficients | named in `GENERIC_REASONS` |
| A group of prime order acting | "the number of ... of size p is ≡ c mod p" | hunter must try the cyclic-action argument first |
| Obvious symmetry | reverse / complement / inverse, reflection, conjugation, colour swap | canonicalise before generating; duplicates are logged as `duplicate` |
| Multiplicative functions | identities between arithmetic functions | check on prime powers = proof |
| Partition ideals of order 1 (Andrews) | "parts repeated < k times" equals "parts not divisible by k" and its relatives | S1 filters conditions on single frequencies |
| Definition restated | the two sides are the same object described twice | hunter judgment, logged as lemma with reason `definition` |

## 5. Already known, under another name

- Local OEIS snapshot lookup tries the sequence as given, with 1 to 3 leading terms dropped, and in absolute value. `hunter/prior_art/oeis.py`.
- A numeric match with an OEIS entry is not the end: if the entry is defined as our object, the candidate is `known`. If the entry is defined as something else, the question becomes whether the entry or the literature already links the two. `oeis.mentions` reads the entry text.
- Survivors get keyword searches on the OEIS and arXiv, and the debunking agent searches again blind. Every query is logged in `ledger/queries.jsonl`.
- The novelty label is only ever **Known** (with reference) or **Not found by us** (with searches). `Candidate.validate` rejects anything else, and `hunter validate` rejects the words "new" and "novel" in the paper.

## 6. Bugs that manufacture patterns

An off-by-one in a generator produces sequences that are in no database and satisfy striking false identities.

- Calibration suite: every detector must rediscover a planted theorem (Catalan recurrence, Rogers–Ramanujan product, Aztec diamond powers of 2, Wolstenholme) from brute-force data.
- Every claim in the paper is recomputed by a second implementation, written by an agent that sees only the plain statement, in a different language (Go), sharing no code. `reproduce.sh` diffs the outputs.
- Generators check themselves against a known OEIS entry on at least one member of each family before the family is trusted.

## 7. Digits are not proof

PSLQ will find a relation for any real number if allowed large enough coefficients.

- Floating point is for exploration. It never appears as evidence.
- Claims about constants use either continued-fraction partial quotients certified from exact rational brackets (`constants.certified_cf`), or rigorous ball arithmetic with the digit count stated. Label: **Numerical** with digits, or **Tested to N** partial quotients.

## 8. Padding the count

- Only statements that held on their whole discovery range are ledger candidates. Hypotheses that failed on sight are counted in `raw_hypotheses` in the budget log and reported separately.
- Near-identical siblings (the same statement for parameter 3, 4, 5, ...) are one candidate with the family stated, unless they behave differently.

## 9. Wanting it to be true

The agent that found a pattern is the worst judge of it.

- Each paper candidate goes to a fresh agent that has not seen the hunter's reasoning and is asked only to destroy it, three ways: counterexample, short proof, prior art.
- Killed candidates are kept, with the counterexample. The ledger of failures is part of the result.

## Addendum after the survey (`PRIOR_SYSTEMS.md`)

The survey confirmed the nine traps above and added five points that change how the engine is run. The label vocabulary stays as the brief fixed it; the extra distinctions go in `novelty_detail` and `notes`.

10. **Three tiers hide inside "Known".** The Ramanujan Machine dispute separated (a) literally in the literature, (b) a specialisation of a classical parametric family (Gauss's continued fraction), and (c) unexplained. Tier (b) is the easy one to miss. Rule: a candidate that is an instance of a classical family is `Known`, with the family named in `novelty_detail`, even if that exact instance is printed nowhere.
11. **"Provable in principle" is its own state.** Anything inside a decidable class (holonomic identities, C-finite identities, automatic sequences modulo prime powers) is routine once someone runs the algorithm. Rule: such candidates carry the note "provable in principle by <method>", rank low on surprise, and go in the paper only if the statement itself is striking.
12. **Some kills need a different kind of computation, not more terms.** Göbel needs modular arithmetic, Mertens needed lattice reduction, the Borwein integrals need exact rationals. Rule: the debunking agent is told to attack with a different method from the one that produced the evidence.
13. **Feed counterexamples back.** Graffiti and TxGraffiti add each counterexample to the test set so the refuted family stops reappearing. Rule: a kill is recorded with its parameters, and a hunter that sees a family die once tests its siblings at the killing point first.
14. **Look for families among survivors.** The lasting result of the Ramanujan Machine was the structure found by clustering thousands of hits, not any one formula. Rule: after wave 1 there is a cross-area pass that groups survivors and asks whether several are one statement.

Two numbers worth keeping in mind from the survey: in one OEIS-mining system, 10 to 22 percent of programs that reproduced every listed term of a sequence were wrong on the next hundred terms; and the search with the best record of genuinely unknown output (Kanade and Russell's partition identities) used a narrow structured family with a filter that is very hard to pass by accident. Strategy S1 copies that design on purpose.
