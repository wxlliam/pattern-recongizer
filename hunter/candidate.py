"""Candidate record and label rules.

Every candidate carries exactly one truth label and exactly one novelty label.
The words "new" / "novel" are not available as labels on purpose.
"""
from __future__ import annotations

import dataclasses
import datetime as _dt
import re
from dataclasses import dataclass, field

TRUTH = ("Proven", "Tested to N", "Numerical", "Refuted")
NOVELTY = ("Known", "Not found by us")
STATUS = (
    "killed",      # refuted by extending the computation
    "lemma",       # true, but a short elementary argument or generic theorem explains it
    "known",       # found in the OEIS / literature
    "duplicate",   # same statement as another candidate (after symmetry / transform)
    "weak",        # held, but too little evidence or too little surprise to pursue
    "survivor",    # held, not explained, not found; awaiting / passed debunking
    "paper",       # survivor that passed all three attacks and is in the paper
)
KINDS = (
    "equality", "recurrence", "congruence", "closed_form", "product",
    "round", "bijection_hint", "constant", "structure", "inequality", "family",
)


@dataclass
class Candidate:
    id: str                     # e.g. "S1-0007"; unique in the whole ledger
    strategy: str               # e.g. "S1-partitions"
    area: str                   # mathematical area in plain words
    kind: str                   # one of KINDS
    statement: str              # one or two plain sentences
    formal: str                 # precise, machine-checkable definition of the claim
    source: str                 # how it was generated: detector, objects, parameter grid
    discovery_range: str        # the data range that suggested it
    truth: str                  # one of TRUTH
    truth_detail: str           # N / digits / counterexample / pointer to written proof
    novelty: str                # one of NOVELTY
    novelty_detail: str         # reference, or the list of searches that found nothing
    status: str                 # one of STATUS
    drop_reason: str = ""       # required unless status is survivor/paper
    surplus_bits: float = 0.0   # evidence beyond chance, after multiple-comparison correction
    hypotheses_tried: int = 0   # size of the comparison family this came out of
    searches: list = field(default_factory=list)   # query ids in ledger/queries.jsonl
    script: str = ""            # command that reproduces the evidence
    scores: dict = field(default_factory=dict)     # surprise / simplicity / evidence
    notes: str = ""
    updated: str = ""

    def validate(self) -> list[str]:
        errs = []
        if not re.fullmatch(r"[A-Za-z0-9]+-\d{4}", self.id):
            errs.append(f"bad id {self.id!r}")
        if self.truth not in TRUTH:
            errs.append(f"{self.id}: truth label {self.truth!r} not in {TRUTH}")
        if self.novelty not in NOVELTY:
            errs.append(f"{self.id}: novelty label {self.novelty!r} not in {NOVELTY}")
        if self.status not in STATUS:
            errs.append(f"{self.id}: status {self.status!r} not in {STATUS}")
        if self.kind not in KINDS:
            errs.append(f"{self.id}: kind {self.kind!r} not in {KINDS}")
        for f in ("statement", "formal", "source", "discovery_range", "truth_detail", "novelty_detail"):
            if not str(getattr(self, f)).strip():
                errs.append(f"{self.id}: empty field {f}")
        if self.status not in ("survivor", "paper") and not self.drop_reason.strip():
            errs.append(f"{self.id}: dropped ({self.status}) without a drop_reason")
        if self.truth == "Refuted" and self.status not in ("killed",):
            errs.append(f"{self.id}: Refuted but status is {self.status}")
        if self.status == "killed" and self.truth != "Refuted":
            errs.append(f"{self.id}: killed but truth is {self.truth}")
        if self.status == "known" and self.novelty != "Known":
            errs.append(f"{self.id}: status known but novelty is {self.novelty}")
        if self.truth == "Tested to N" and not re.search(r"\d", self.truth_detail):
            errs.append(f"{self.id}: 'Tested to N' needs N stated in truth_detail")
        if self.truth == "Numerical" and not re.search(r"\d+\s*(decimal )?digits", self.truth_detail):
            errs.append(f"{self.id}: 'Numerical' needs a digit count in truth_detail")
        if re.search(r"\b(new|novel)\b", self.novelty_detail, re.I):
            errs.append(f"{self.id}: novelty_detail must not say new/novel")
        return errs

    def to_json(self) -> dict:
        d = dataclasses.asdict(self)
        d["updated"] = self.updated or _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")
        return d

    @classmethod
    def from_json(cls, d: dict) -> "Candidate":
        names = {f.name for f in dataclasses.fields(cls)}
        return cls(**{k: v for k, v in d.items() if k in names})
