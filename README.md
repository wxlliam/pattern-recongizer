# Pattern Hunter

A reusable engine that searches for patterns in mathematics, tries hard to kill each one, checks whether it is already known, and keeps a ledger of everything it tried, including the failures.

- **The paper:** `paper/paper.html` (self-contained; open it in a browser).
- **The ledger:** `ledger/ledger.csv` / `ledger/ledger.jsonl`, one row per examined candidate. Every lookup made is in `ledger/queries.jsonl`.
- **Rerun all evidence:** `./reproduce.sh`
- **Status of the work:** `PROGRESS.md` (all phases done). Choices made along the way: `DECISIONS.md`.
- **Debunk reports:** `debunk/<tag>/REPORT.md` and `verdict.json`; proof audits in `debunk/<tag>/audit/`.

## Setup

```bash
uv venv .venv && uv pip install -p .venv/bin/python -r requirements.txt
```

```bash
.venv/bin/python -m pytest tests -q
```

```bash
.venv/bin/python -m hunter fetch-oeis
```

The last command downloads the OEIS bulk snapshot (two files, about 42 MB) into `cache/oeis/`. It is not stored in this repository.

## How the engine works

| Stage | Module | What it does |
|---|---|---|
| Generate | `areas/<area>/` | exact data for families of objects |
| Detect | `hunter/detect/` | equalities up to transforms, recurrences, congruences, infinite-product form, "round" numbers, expansions of constants |
| Kill | `hunter/kill.py` | reruns the pattern on a holdout range at least as large as the range that suggested it |
| Explain away | `hunter/explain.py` | generic reasons a true pattern is only a lemma; finite proofs for C-finite equalities |
| Prior art | `hunter/prior_art/` | local OEIS snapshot, cached and rate-limited OEIS and arXiv queries, all logged |
| Rank | `hunter/rank.py` | surprise (counted double), simplicity, evidence |
| Ledger | `hunter/ledger.py` | append-only record; label rules enforced by `hunter/candidate.py` |

Labels. Truth: Proven / Tested to N / Numerical / Refuted. Novelty: Known / Not found by us. The code refuses anything else.

The design reasons are in `docs/TRAPS.md`: each known way a machine-found pattern turns out worthless, and the rule in the code that guards against it.

## Pointing it at another area

An area is a folder `areas/<name>/` with one required file, `hunt.py`. `python -m hunter hunt <name> [args...]` runs that file as a script and passes the remaining arguments to it. Nothing else is required by the engine.

1. Copy `areas/example_dyck/` to `areas/<name>/`. `hunt.py` there is a complete pass through the pipeline in 80 lines. It prints what it would record and appends to the ledger only when run with `--write`; keep that convention.
2. Write generators that return exact integers (or `Fraction`s). Check one against a known OEIS entry.
3. Pick detectors from `hunter/detect/`:
   - `recur.cfinite`, `recur.precursive`, `recur.hypergeometric`, `recur.polynomial` for recurrences;
   - `match.cluster_equal`, `match.cross_match` for equalities between many sequences;
   - `series.periodic_product` for "this generating function is an infinite product over residue classes";
   - `series.roundness` for counts with only small prime factors;
   - `congr.prime_congruence`, `congr.periodic_mod`, `congr.valuation_profile` for arithmetic patterns;
   - `constants.certified_cf`, `constants.engel_expansion` for exact expansions of constants.
4. Follow `docs/HUNTER_PROTOCOL.md` for each candidate: kill (`hunter.kill`), explain away (`hunter.explain`), prior art (`hunter.prior_art`), record.
5. Write the ledger shard through the API. Choose a strategy name of the form `S<k>-<name>` (for example `S3-patterns`); `Ledger("S3-patterns").add(**fields)` appends to `ledger/shards/S3-patterns.jsonl` and hands out ids `S3-0001`, `S3-0002`, .... Each strategy has its own shard so parallel hunters never touch the same file. A record can be written again as a candidate moves through the pipeline (`Ledger.update`); the last line for an id wins on merge and earlier lines stay as history. `Candidate.validate` (in `hunter/candidate.py`) rejects labels outside the allowed sets, a dropped candidate without a `drop_reason`, a "Tested to N" without N, and the words "new" or "novel" in `novelty_detail`.
6. Write the budget by wrapping the work in `with budget("S3-patterns", "label") as b:` and setting `b["raw_hypotheses"]` to the number of statements screened, including those that failed at once and never became ledger rows. This appends CPU and wall time to `ledger/budget/<strategy>.jsonl`.
7. Optional, for the cross-area pass: write `areas/<name>/sequences.jsonl` (also read from `areas/<name>/<subfolder>/sequences.jsonl`), one line per sequence: `{"name": ..., "desc": ..., "offset": ..., "terms": [...]}`.
8. Run it: `.venv/bin/python -m hunter hunt <name> --write`, then `.venv/bin/python -m hunter ledger` and `.venv/bin/python -m hunter yield`.

### Compute estimates

`budget()` times only the Python process that calls it. Work done in compiled helpers or earlier shell jobs is invisible to it. A strategy can file a correction in `ledger/budget/estimates.json`:

```json
{"S6-automata": {"cpu_s": 1800, "raw_hypotheses": 220000, "source": "hunter's estimate"}}
```

An estimate replaces the logged figure for the fields it gives, and `hunter yield` marks the row `estimate`. The file currently holds figures for each strategy, with the source of each.

### Cross-area matcher

`python -m hunter.crossarea [min_terms]` compares every sequence in every `sequences.jsonl` against every sequence from a different area, directly and through a small transform menu, and reports hits with surplus bits corrected for the number of comparisons. `python -m hunter.crossarea_report [min_terms]` (default 12) filters those hits: it drops matches in which a sequence is a polynomial or satisfies a constant-coefficient recurrence of order 3 or less, and groups the rest by pair of areas.

## Commands

All are run as `.venv/bin/python -m hunter <command>`.

| Command | What it does |
|---|---|
| `fetch-oeis` | download the OEIS bulk snapshot (once) |
| `lookup 1,1,2,5,14,42` | look terms up in the local snapshot; logged |
| `search "words or terms"` | cached, rate-limited OEIS web search; logged |
| `hunt <area> [args...]` | run `areas/<area>/hunt.py` |
| `ledger` | merge the shards, write the merged ledger, print statistics and top survivors |
| `yield` | compare strategies by survivors per CPU hour |
| `validate` | check the "done when" conditions: label rules on every ledger row, at least 200 candidates, every claim in `paper/claims.json` has its files and the right ledger status, independent code does not refer to the primary code, the paper does not use the words "new" or "novel" as claims |
| `paper` | rebuild `paper/paper.html` (same as `python paper/build.py`) |

Two scripts at the repository root record the coordinator's work and are run from the root:

- `.venv/bin/python tools_apply_verdict.py <tag> [key=value ...]` reads `debunk/<tag>/verdict.json`, adds its query ids to the `searches` of each ledger id it names, appends the verdict text to `notes`, and sets the fields given (`status=`, `truth=`, `truth_detail=`, `novelty=`, `novelty_detail=`, `drop_reason=`).
- `.venv/bin/python tools_save_report.py <agent-id> <target REPORT.md> [heading prefix]` copies a sub-agent's hand-back report out of its transcript into `REPORT.md` unchanged, with one line saying the coordinator saved it. The harness refuses sub-agent writes of files with that name. It reads transcripts under `/root/.claude/projects/` and is of use only in that setting.

## Registering a paper item

The paper is built from files; `paper/build.py` numbers findings and lemmas separately, in the order of `paper/claims.json`.

1. Debunk first (`docs/DEBUNK_PROTOCOL.md`): `debunk/<tag>/REPORT.md` and `verdict.json`, then `tools_apply_verdict.py`. A complete elementary proof of about a page or less makes a lemma (DECISIONS 19); anything else that survives is a finding.
2. Add an entry to `paper/claims.json` with the fields `n`, `kind` (`"finding"` or `"lemma"`), `title`, `area`, `ledger_ids`, `debunk`, `truth_short`, `novelty_short`, `verify`, `independent`, `evidence`, `independent_evidence`. The ledger status of each id must be `paper` for a finding and `lemma` for a lemma; `validate` checks this and that every path exists.
3. `verify/claim_NN.py` writes `evidence/claim_NN.json`.
4. `independent/claim_NN/` (see the next section) writes `evidence/claim_NN.independent.json`; `verify/compare.py` compares the two value by value.
5. `paper/findings/claim_NN.html` holds the prose, split by markers `<!--caption-->`, `<!--evidence-->`, `<!--novelty-->`, `<!--plain-->`, `<!--proof-->`, `<!--statement-->`, `<!--wrong-->`.
6. `paper/figures.py`: add `FIGURES[n]`, a function taking the parsed `evidence/claim_NN.json` and returning an SVG string, so the picture cannot drift from the evidence.
7. Proved statements that were explained away but not given their own page go in `paper/lemmas.json` (`id`, `plain`, `proof`, optional `ref`). Plain-language summaries of each debunked candidate go in `paper/debunk_notes.json`, keyed by tag (`plain`, `decided`).
8. `paper/leads.json` is optional: it maps a ledger id to a plain-language rewording for the "Still standing, not promoted" table. That table lists every ledger row with status `survivor`; where `leads.json` has no entry (the file does not exist at present) the row's own statement is shown.
9. Other prose is in `paper/frontmatter.html` (summary, method, closing sections, with `{{placeholders}}` filled by `paper/sections.py`) and `paper/text/*.html` (`findings_intro.html`, `short_version.html`, `verified.html`, `yield_comment.html`).

## Independent implementations

Each paper item is recomputed a second time in Go, sharing no code with the first. The rules are in `docs/INDEPENDENT_PROTOCOL.md`:

- Go standard library only (`math/big` for large integers), exact arithmetic, no floating point.
- Work only in `independent/claim_NN/`, with `go.mod` (module `claimNN`, no dependencies) and a `NOTES.md` saying what was computed, how, and how long it took.
- `go run .` prints one JSON object and nothing else on stdout: `{"claim": N, "data": {...}}`, with the keys and shapes given in the brief and integers as decimal strings.
- Source files must not mention the primary code; `validate` greps for `hunter`, `areas` and `verify/`.
- The brief given to the implementer is in `independent/briefs/` (`common.txt` plus `c2.txt` .. `c7.txt`). The implementer is not shown the primary code, the debunk folders or the evidence.
- If the two sets of numbers disagree, `verify/compare.py` reports it; nothing is adjusted to make them agree.

`independent/graveyard/` does the same for the refuted guesses in `verify/graveyard.py`.

## Rerunning everything

```bash
./reproduce.sh
```

runs the calibration tests, every `verify/claim_*.py` and `verify/graveyard.py`, every Go program under `independent/`, `verify/compare.py` (the two implementations agree on 8,013 values), rebuilds the paper, and ends with `.venv/bin/python -m hunter validate`. It needs no network access and takes about 80 seconds. Go must be installed.

OEIS content is used under the OEIS End-User License; lookups are cached in `cache/` and spaced at least 4 seconds apart.

## Covering designs (areas/coverings)

Local search for covering designs C(v,k,t), compared with the best-known sizes in the frozen La Jolla Covering Repository release (Zenodo 10.5281/zenodo.24119701). Table values are read-only fetches, cached in `cache/coverings/`. Nothing is submitted anywhere.

```bash
.venv/bin/python areas/coverings/fetch.py            # cache coverdata.json (GET, 4 s spacing, logged)
.venv/bin/python areas/coverings/scope.py            # writes areas/coverings/table.json, prints tractable gaps
gcc -O2 -march=native -o areas/coverings/search areas/coverings/search.c -lm
.venv/bin/python areas/coverings/run.py --n 40 --per 30 --workers 2   # writes results.jsonl, designs/
.venv/bin/python areas/coverings/check.py 7 3 2 areas/coverings/designs/C_7_3_2.txt   # exact verifier
.venv/bin/python -m pytest areas/coverings/tests -q
```

`search.c` is simulated annealing on a fixed block count (deterministic per seed); `check.py` shares no code with it. See `areas/coverings/scoping.md` for what was reachable.

## Your own data (areas/tabular)

The same method pointed at private financial and business tables: bank transactions, sales by product or customer, invoices, daily prices (CSV, XLSX or JSON). It first looks for rules that should always hold and reports the rows that break them. It then looks for patterns, finds them on the first 60% of the data (by time), and only keeps those that hold up on the last 40% after paying for every comparison it made.

**Privacy.** Put files under `data/private/` (git-ignored). Everything the tool writes about them (ledger, evidence, report) goes to the `--out` directory, which inside this repository must also be under `data/private/`; the tool refuses to write into `ledger/`, `evidence/`, `paper/` or anywhere else tracked. Do not paste real rows into issues, commits or the paper.

```bash
cp ~/exports/bank.csv data/private/            # or a whole folder of exports
.venv/bin/python -m areas.tabular run data/private/bank.csv --out data/private/run1
open data/private/run1/report.html             # self-contained; light and dark mode
```

Useful options: `--threshold-bits 10` (surplus bits required on the holdout), `--min-effect 0.10`, `--scramble 5` (scrambled copies for the control), `--cost 0.0005` (per-step cost charged against lead-lag effects on prices), `--seed`. In `--out`: `report.html`, `ledger.jsonl` (every hypothesis that held on discovery, with its fate and drop reason), `counts.json` (tried / held on discovery / refuted / explained / survived), `evidence/<id>.json` (the numbers each figure is drawn from), `profile.json`, `params.json`.

**Reading the report.** Data problems come first: rules such as "total = subtotal + tax", "balance rolls forward", "invoice ids are unique", "debits are negative", "dates in order", with the data row numbers (1 is the first row under the header) that break them. Then surviving patterns, each with a plain statement, a figure of discovery against holdout, both labels, and "how this could still be wrong". Last, what was set aside and why.

**Labels.** Truth is exactly one of: *Held out of sample* (replicated on rows the search never saw; the rows and period are stated), *In-sample only* (held on the first 60% but not confirmed: too little evidence or too few rows out of sample), *Refuted* (failed on the holdout: sign flipped or effect under half). Obviousness is exactly one of: *Explained by a baseline* (the baseline is named: a derived column, an overall linear trend, plain seasonality or a simpler calendar hypothesis, group size) or *Not explained by the baselines we tried*.

**How much to believe it.** Evidence is in surplus bits, as in the rest of this repository: holdout evidence in bits minus log2 of every comparison tried in the run. The run also repeats the whole search on scrambled copies of your tables (each column shuffled independently); if any scrambled copy yields a survivor the report is marked INVALID and nothing in it should be trusted. Lead-lag effects on prices are statements about past data, not claims of profit; they are reported net of a cost and dropped if the cost removes them. Calibration on synthetic tables (planted patterns found, pure noise and random walks giving zero survivors) is in `tests/test_tabular.py`.
