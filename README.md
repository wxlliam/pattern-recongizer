# Pattern Hunter

A reusable engine that searches for patterns in mathematics, tries hard to kill each one, checks whether it is already known, and keeps a ledger of everything it tried, including the failures.

- **The paper:** `paper/paper.html` (self-contained; open it in a browser).
- **The ledger:** `ledger/ledger.csv` / `ledger/ledger.jsonl`, one row per examined candidate. Every lookup made is in `ledger/queries.jsonl`.
- **Rerun all evidence:** `./reproduce.sh`
- **Status of the work:** `PROGRESS.md`. Choices made along the way: `DECISIONS.md`.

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

## Pointing it at a new area

1. Copy `areas/example_dyck/` to `areas/<your_area>/`. It is a complete pass through the pipeline in 80 lines.
2. Write generators that return exact integers (or `Fraction`s). Check one against a known OEIS entry.
3. Pick detectors from `hunter/detect/`:
   - `recur.cfinite`, `recur.precursive`, `recur.hypergeometric`, `recur.polynomial` for recurrences;
   - `match.cluster_equal`, `match.cross_match` for equalities between many sequences;
   - `series.periodic_product` for "this generating function is an infinite product over residue classes";
   - `series.roundness` for counts with only small prime factors;
   - `congr.prime_congruence`, `congr.periodic_mod`, `congr.valuation_profile` for arithmetic patterns;
   - `constants.certified_cf`, `constants.engel_expansion` for exact expansions of constants.
4. Follow `docs/HUNTER_PROTOCOL.md` for each candidate: kill, explain away, prior art, record.
5. Run it: `.venv/bin/python -m hunter hunt <your_area>`, then `.venv/bin/python -m hunter ledger` and `.venv/bin/python -m hunter yield`.

## Commands

```bash
.venv/bin/python -m hunter lookup 1,1,2,5,14,42,132
```

```bash
.venv/bin/python -m hunter ledger
```

```bash
.venv/bin/python -m hunter yield
```

```bash
.venv/bin/python -m hunter validate
```

OEIS content is used under the OEIS End-User License; lookups are cached in `cache/` and spaced at least 4 seconds apart.
