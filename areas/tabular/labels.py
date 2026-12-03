"""Labels for tabular findings.  A small dataclass that mirrors hunter/candidate.py.

Truth is exactly one of TRUTH; obviousness is exactly one of OBVIOUSNESS.  The code
refuses anything else, and refuses novelty claims in the text fields (same rule as hunter/candidate.py).
"""
from __future__ import annotations

import dataclasses
import re
from dataclasses import dataclass, field

TRUTH = ("Held out of sample", "In-sample only", "Refuted")
OBVIOUSNESS = ("Explained by a baseline", "Not explained by the baselines we tried")
HELD, INSAMPLE, REFUTED = TRUTH
EXPLAINED, NOT_EXPLAINED = OBVIOUSNESS
STATUS = ("survivor", "refuted", "in_sample_only", "explained", "dropped")
KINDS = ("pattern", "data_problem")


@dataclass
class TabCandidate:
    id: str
    table: str
    family: str
    kind: str                      # pattern | data_problem
    statement: str
    formal: str
    columns: list
    discovery_range: str
    holdout_range: str
    truth: str
    truth_detail: str
    obviousness: str
    obviousness_detail: str
    status: str
    drop_reason: str = ""
    surplus_bits: float = 0.0      # holdout evidence in bits minus log2(hypotheses tried)
    hypotheses_tried: int = 0
    effect_discovery: float = 0.0
    effect_holdout: float = 0.0
    p_holdout: float = 1.0
    evidence_file: str = ""
    n_violations: int = 0
    how_wrong: list = field(default_factory=list)
    area: str = "tabular"

    def validate(self) -> list[str]:
        e = []
        if self.truth not in TRUTH:
            e.append(f"{self.id}: truth {self.truth!r} not in {TRUTH}")
        if self.obviousness not in OBVIOUSNESS:
            e.append(f"{self.id}: obviousness {self.obviousness!r} not in {OBVIOUSNESS}")
        if self.status not in STATUS:
            e.append(f"{self.id}: status {self.status!r} not in {STATUS}")
        if self.kind not in KINDS:
            e.append(f"{self.id}: kind {self.kind!r}")
        if self.truth == HELD and not (re.search(r"\d+ (rows|steps|comparisons)", self.truth_detail)
                                       and re.search(r"period|rows? ", self.truth_detail)):
            e.append(f"{self.id}: 'Held out of sample' needs rows and period in truth_detail")
        if self.status == "survivor" and (self.truth != HELD or self.obviousness != NOT_EXPLAINED):
            e.append(f"{self.id}: survivor must be held out and not explained")
        if self.status == "refuted" and self.truth != REFUTED:
            e.append(f"{self.id}: refuted status needs truth Refuted")
        if self.status == "explained" and self.obviousness != EXPLAINED:
            e.append(f"{self.id}: explained status needs obviousness Explained by a baseline")
        if self.obviousness == EXPLAINED and not self.obviousness_detail.strip():
            e.append(f"{self.id}: name the baseline")
        if self.status != "survivor" and not self.drop_reason.strip():
            e.append(f"{self.id}: dropped without a drop_reason")
        for f in ("statement", "truth_detail", "obviousness_detail", "drop_reason"):
            if re.search(r"\b(new|novel)\b", str(getattr(self, f)), re.I):
                e.append(f"{self.id}: {f} must not say new/novel")
        return e

    def to_json(self) -> dict:
        return dataclasses.asdict(self)
