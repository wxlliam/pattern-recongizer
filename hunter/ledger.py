"""Append-only ledger.

Each strategy writes its own shard (ledger/shards/<strategy>.jsonl) so parallel
hunters never touch the same file.  A record may be written several times as a
candidate moves through the pipeline; the last line for an id wins on merge, and
the earlier lines stay in the shard as history.
"""
from __future__ import annotations

import csv
import fcntl
import json
import os
import resource
import time
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

from .candidate import Candidate

ROOT = Path(__file__).resolve().parent.parent
LEDGER_DIR = ROOT / "ledger"


class Ledger:
    def __init__(self, strategy: str, prefix: str | None = None):
        self.strategy = strategy
        self.prefix = prefix or strategy.split("-")[0]
        self.path = LEDGER_DIR / "shards" / f"{strategy}.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def _records(self) -> dict[str, dict]:
        out: dict[str, dict] = {}
        if self.path.exists():
            for line in self.path.read_text().splitlines():
                if line.strip():
                    d = json.loads(line)
                    out[d["id"]] = d
        return out

    def next_id(self) -> str:
        nums = [int(i.split("-")[1]) for i in self._records() if i.startswith(self.prefix + "-")]
        return f"{self.prefix}-{(max(nums) + 1 if nums else 1):04d}"

    def add(self, **fields) -> Candidate:
        """Create a candidate (id assigned automatically) and append it."""
        fields.setdefault("id", self.next_id())
        fields.setdefault("strategy", self.strategy)
        c = Candidate(**fields)
        self.write(c)
        return c

    def write(self, c: Candidate) -> None:
        errs = c.validate()
        if errs:
            raise ValueError("invalid candidate:\n  " + "\n  ".join(errs))
        with open(self.path, "a") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.write(json.dumps(c.to_json(), sort_keys=True) + "\n")

    def get(self, cid: str) -> Candidate:
        return Candidate.from_json(self._records()[cid])

    def update(self, cid: str, **changes) -> Candidate:
        c = self.get(cid)
        for k, v in changes.items():
            setattr(c, k, v)
        c.updated = ""
        self.write(c)
        return c

    def all(self) -> list[Candidate]:
        return [Candidate.from_json(d) for d in self._records().values()]


def merge() -> list[Candidate]:
    """Merge all shards into ledger/ledger.jsonl and ledger/ledger.csv."""
    cands: dict[str, Candidate] = {}
    for shard in sorted((LEDGER_DIR / "shards").glob("*.jsonl")):
        for line in shard.read_text().splitlines():
            if line.strip():
                c = Candidate.from_json(json.loads(line))
                cands[c.id] = c
    out = sorted(cands.values(), key=lambda c: c.id)
    with open(LEDGER_DIR / "ledger.jsonl", "w") as f:
        for c in out:
            f.write(json.dumps(c.to_json(), sort_keys=True) + "\n")
    cols = ["id", "strategy", "area", "kind", "status", "truth", "truth_detail", "novelty",
            "novelty_detail", "statement", "formal", "source", "discovery_range", "drop_reason",
            "surplus_bits", "hypotheses_tried", "script", "notes"]
    with open(LEDGER_DIR / "ledger.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for c in out:
            w.writerow([getattr(c, k) for k in cols])
    return out


def stats(cands: list[Candidate]) -> dict:
    by_status = Counter(c.status for c in cands)
    by_strategy: dict[str, Counter] = {}
    for c in cands:
        by_strategy.setdefault(c.strategy, Counter())[c.status] += 1
    return {
        "total": len(cands),
        "by_status": dict(by_status),
        "by_truth": dict(Counter(c.truth for c in cands)),
        "by_novelty": dict(Counter(c.novelty for c in cands)),
        "by_strategy": {k: dict(v) for k, v in sorted(by_strategy.items())},
    }


# ---------------------------------------------------------------- compute budget

@contextmanager
def budget(strategy: str, label: str, raw_hypotheses: int = 0):
    """Time a block of hunting work (CPU seconds of this process and its children).

    Used to compare strategies by survivors per compute-hour.  `raw_hypotheses`
    counts statements screened inside the block, including the ones that failed
    instantly and never became ledger candidates.
    """
    def cpu():
        s, c = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
        return s.ru_utime + s.ru_stime + c.ru_utime + c.ru_stime
    box = {"raw_hypotheses": raw_hypotheses}
    t0, c0 = time.time(), cpu()
    try:
        yield box
    finally:
        rec = {"strategy": strategy, "label": label, "wall_s": round(time.time() - t0, 2),
               "cpu_s": round(cpu() - c0, 2), "raw_hypotheses": box["raw_hypotheses"],
               "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        p = LEDGER_DIR / "budget" / f"{strategy}.jsonl"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a") as f:
            f.write(json.dumps(rec) + "\n")


def budget_totals() -> dict[str, dict]:
    """CPU seconds, wall seconds and raw hypotheses per strategy.

    `budget()` can only time the process that calls it.  Work done in compiled helpers or
    shell jobs started earlier is invisible to it, so a strategy may file a correction in
    `ledger/budget/estimates.json`:
        {"S6-automata": {"cpu_s": 1800, "raw_hypotheses": 220000, "source": "hunter's estimate"}}
    An estimate replaces the logged figure for the fields it gives, and the row is marked
    `"estimated": true` so that nobody mistakes it for a measurement.
    """
    out: dict[str, dict] = {}
    for p in sorted((LEDGER_DIR / "budget").glob("*.jsonl")):
        tot = {"cpu_s": 0.0, "wall_s": 0.0, "raw_hypotheses": 0, "estimated": False}
        for line in p.read_text().splitlines():
            if line.strip():
                d = json.loads(line)
                for k in ("cpu_s", "wall_s", "raw_hypotheses"):
                    tot[k] += d.get(k, 0)
        tot["logged_cpu_s"] = tot["cpu_s"]
        out[p.stem] = tot
    est = LEDGER_DIR / "budget" / "estimates.json"
    if est.exists():
        for strat, e in json.loads(est.read_text()).items():
            tot = out.setdefault(strat, {"cpu_s": 0.0, "wall_s": 0.0, "raw_hypotheses": 0, "logged_cpu_s": 0.0})
            for k in ("cpu_s", "raw_hypotheses"):
                if k in e:
                    tot[k] = e[k]
            tot["estimated"] = True
            tot["source"] = e.get("source", "")
    return out
