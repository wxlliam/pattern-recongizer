"""Hypothesis interface shared by every generator.

A hypothesis states something in plain English, can be tested on any slice of a
table, and says how many comparisons it stands for (`n_tried`), so the run can
subtract log2(total tried) from every piece of evidence.

Lifecycle used by kill.py:  discover(discovery slice) -> Result  (state such as a
threshold or a shift date is frozen into Result.detail) ->  replicate(holdout slice,
discovery slice, that Result) -> Result.  Nothing is refit on the holdout.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .stats import surplus_bits


@dataclass
class Result:
    effect: float            # signed, standardized (rank-biserial, rank correlation, or share of rows)
    p: float                 # two-sided p-value (rules: chance probability of the match)
    n: int
    detail: dict = field(default_factory=dict)


@dataclass
class GenOut:
    hyps: list
    extra_tried: int = 0     # comparisons examined and screened out without becoming a Hyp
    notes: list = field(default_factory=list)


class Hyp:
    family = ""
    kind = "stat"            # "stat" or "rule"
    invariant = False        # unchanged by shuffling each column independently (skipped in scrambled copies)
    clean = False            # a rule with no violations: a derived column, nothing to report
    n_tried = 1
    columns: tuple = ()

    # ---- identity
    def key(self) -> tuple:
        return (self.family,) + tuple(self.columns)

    def targets(self) -> list:
        return list(self.columns[:1])

    def formal(self) -> str:
        return ""

    def statement(self, rd: Result, rh: Result | None = None, P=None) -> str:
        return ""

    def how_wrong(self) -> list[str]:
        return []

    # ---- testing
    def discover(self, sd, P) -> Result | None:
        raise NotImplementedError

    def replicate(self, sd_h, sd_d, rd: Result, P) -> Result | None:
        raise NotImplementedError

    def evidence(self, sd_d, sd_h, rd: Result, rh: Result | None, P) -> dict:
        return {}

    # ---- decisions (overridden by rules and outliers)
    def held(self, rd: Result | None, P) -> bool:
        return rd is not None and rd.p <= P.disc_p and abs(rd.effect) >= P.min_effect

    def replicates(self, rd: Result, rh: Result, P) -> tuple[bool, str, bool]:
        """(ok, reason if not ok, hard) where hard=True means the holdout contradicts it (Refuted)."""
        if rh.effect * rd.effect <= 0:
            return False, "sign flipped on the holdout", True
        if abs(rh.effect) < 0.5 * abs(rd.effect):
            return False, f"holdout effect {abs(rh.effect):.3f} is under half of discovery {abs(rd.effect):.3f}", True
        return True, "", True

    def bits(self, rh: Result, N: int) -> float:
        return surplus_bits(rh.p, N)

    def cost_ok(self, rd, rh, P) -> tuple[bool, str]:
        return True, ""
