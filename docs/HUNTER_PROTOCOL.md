# Hunter protocol

You are one of several hunters working in parallel, each on a different area. This is the contract. Read `docs/TRAPS.md` first.

## The goal

Find patterns in your area that (a) hold far past the range that suggested them, (b) are not explained by a short elementary argument, and (c) are not in the OEIS or the literature as far as you can find. Honesty outranks yield. "I examined 40 candidates and every survivor turned out known" is a good report. Calling a known theorem unknown is a failed one.

The best candidates can be said in one or two plain sentences, shown in one picture, and link two things that had no obvious reason to be linked.

## Boundaries

- Write only inside `areas/<your-area>/` and, through the API, your own ledger shard. Do not edit `hunter/`, other areas, docs, or the ledger of another strategy. If the engine has a bug or lacks something, work around it locally and say so in your report.
- Do not run git. Do not install anything globally. Python is `.venv/bin/python` from the repo root; Go, Rust and gcc are available for hot loops (keep sources in your area folder).
- Use about one CPU core. Other hunters share this 4-core machine.
- Network is for lookups only, through `hunter.prior_art` (cached, rate limited, logged). If you use a web search tool or read a paper, log it with `hunter.prior_art.arxiv.log_external(service, query, summary, candidate=...)`. Never submit or post anything anywhere.
- All claims about integers and rationals use exact arithmetic. Floats are for exploration only.

## The pipeline, per candidate

```python
import sys; sys.path.insert(0, "<repo root>")
from hunter import Ledger, budget
from hunter import kill, explain
from hunter.detect import recur, series, congr, match
from hunter.prior_art import oeis, arxiv

led = Ledger("S3-patterns")                    # your strategy name; ids become S3-0001, ...
with budget("S3-patterns", "census of size-3 pairs") as b:
    ...                                        # compute; set b["raw_hypotheses"] = number screened
```

1. **Generate.** Compute exact data for many objects. Remove symmetry duplicates before comparing. Check your generator against a known OEIS entry on at least one member of each family.
2. **Detect** on a discovery range. A statement becomes a ledger candidate only if it holds on the whole discovery range. Count the ones that fail on sight in `raw_hypotheses`.
3. **Kill.** Extend the computation: the holdout must hold at least as many data points as the discovery range, or reach the compute frontier (say which). `kill.extend` / `kill.compare_sequences`. A failure gives truth = `Refuted`, status = `killed`, with the counterexample in `truth_detail`. Keep it.
4. **Explain away.** Run `explain.auto_explain`. Then spend a few minutes trying to prove it: symmetry, bijection, transfer matrix, generating function, group action, a named theorem. If a short argument works, write it to `areas/<area>/proofs/<id>.md`, set truth = `Proven`, status = `lemma`.
5. **Prior art.** `oeis.lookup_local(terms, candidate=id)` on every sequence involved. For anything still alive: `oeis.search` with terms and with keywords, `oeis.mentions(anum, [words])` to read matching entries, and at least two `arxiv.search` queries. Put the returned `qid`s in `searches`. `Known` needs a reference (A-number with what the entry says, or a paper).
6. **Record** with `led.add(...)`; later changes with `led.update(id, ...)`.

## Labels (exactly one of each, enforced)

Truth: `Proven` (proof written out) · `Tested to N` (N stated in `truth_detail`) · `Numerical` (digit count stated) · `Refuted` (counterexample stated).

Novelty: `Known` (reference) · `Not found by us` (searches listed). Never "new" or "novel". For a refuted candidate that was never looked up, use `Not found by us` with `novelty_detail = "no searches run: refuted first"`.

Status: `killed` · `lemma` · `known` · `duplicate` · `weak` (held, but under 40 surplus bits or no surprise) · `survivor`.

Fields that must be filled: `area, kind, statement, formal, source, discovery_range, truth, truth_detail, novelty, novelty_detail, status`, plus `drop_reason` unless survivor, `surplus_bits`, `hypotheses_tried`, and `script` (a command that reproduces the evidence) for every survivor.

`statement` is for a curious non-mathematician. `formal` is exact enough that someone else could recompute it without asking you anything: define every object, index and convention.

## What to hand back

- At least 30 examined candidates in your shard (more is fine; no padding with near-identical siblings).
- `areas/<area>/REPORT.md`: what you searched (families, parameter grids, ranges), how many raw hypotheses were screened, counts by status, your top survivors with the exact command that reproduces each, the instructive kills, and the leads you did not have time to chase.
- For each survivor, a standalone script `areas/<area>/check_<id>.py` (or a documented command) that recomputes its evidence and prints the terms.
- Stop when your time budget is spent. A finished small report beats an unfinished large one.

Your final message should be a short summary: counts by status, CPU time used, the top survivors (id, one-line statement, labels, reproduce command), and anything in the engine that got in your way.
