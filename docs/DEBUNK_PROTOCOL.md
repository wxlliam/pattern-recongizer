# Debunking protocol

You have one job: destroy the claim you were given. You have not seen how it was found and you should not care. Assume it is wrong, trivial, or already known until you have failed to show any of the three.

Work only in `debunk/<claim-tag>/`. Do not run git. Do not edit anything else. Python is `.venv/bin/python` from the repo root; Go, Rust and gcc are available. Use about one core. Network is for lookups only: use `hunter.prior_art.oeis` and `hunter.prior_art.arxiv` (cached, rate limited, logged) and log anything found by other means with `hunter.prior_art.arxiv.log_external(service, query, summary, candidate=<ledger id>)`. Never post or submit anything.

## Three attacks, all mandatory

**Attack 1: counterexample.** Write your own code from the formal statement. Do not read or reuse the hunter's code until you have your own numbers. Push at least as far as the stated range, then further, and where possible by a different method (the stated evidence may share a blind spot with its own generator: use modular arithmetic, a transfer matrix, brute force, or a different recurrence). Also test the statement's edges: smallest cases, the boundary of each parameter, the nearest sibling statements (does the claim hold for a reason that makes it hold for everything, which would make it trivial, or fail for the siblings, which would make it suspicious?).

**Attack 2: short proof or trivial reason.** Try in earnest: symmetry, bijection, generating function, transfer matrix, induction, group action, a named theorem (list in `docs/TRAPS.md` section 4), membership in a decidable class. If you find a proof, write it out fully in `debunk/<claim-tag>/proof.md` and say how long and how elementary it is. If you find a partial proof or a reduction to a known hard statement, write that.

**Attack 3: prior art.** Find it under another name. Look up every sequence involved in the local OEIS snapshot (with shifts and transforms), read the matching entries in full, search the OEIS by keywords, search arXiv with several phrasings, and use web search for the standard terminology of the area. Check whether it is an instance of a classical parametric family. List every query. If you find it, give the exact reference and quote the sentence that states it.

## Verdict

Write `debunk/<claim-tag>/REPORT.md` with these sections: Restatement (your own words, exact), Attack 1 (what you computed, how far, result), Attack 2 (result, proof or best attempt), Attack 3 (queries and results), Verdict, How it could still be wrong.

Verdict is exactly one of:
- `REFUTED` with the counterexample;
- `TRIVIAL` with the short proof (the claim becomes a lemma);
- `KNOWN` with the reference;
- `PROVED-NONTRIVIAL` if you proved it but the proof is not short or the statement is still surprising (say why);
- `SURVIVES` if all three attacks failed. Say plainly how hard you tried at each.

Also write `debunk/<claim-tag>/verdict.json`: {"ledger_ids": [...], "verdict": "...", "tested_to": "...", "queries": [qids...], "reference": "...", "summary": "two sentences"}.

A wrong `SURVIVES` is the worst outcome of this whole project. A wrong `KNOWN` or `TRIVIAL` is also bad: do not claim prior art you cannot cite or a proof you have not written out.
