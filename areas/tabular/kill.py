"""The kill stage: time-ordered split, replication on the holdout, multiple-comparison correction,
and the shuffled-data control.

Discovery is the first 60% of rows by time (row order if there is no time column); the holdout
is the last 40%.  A hypothesis is found on discovery only.  It must replicate on the holdout with
the same sign and at least half the effect size, and its holdout evidence in bits, minus
log2 of every hypothesis tried in the whole run, must reach `threshold_bits` (surplus bits, as in
hunter/detect/match.py).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .hypotheses import Result
from .stats import SliceData, surplus_bits  # noqa: F401  (re-exported: one vocabulary)


@dataclass
class Outcome:
    h: object
    rd: Result
    rh: Result | None = None
    status: str = "held"        # held | refuted | in_sample_only | dropped | clean
    reason: str = ""
    bits: float = 0.0
    baseline: str = ""          # filled by explain


def split(table):
    mc, sc = table.cut
    n = table.n
    sd_d = SliceData(table, 0, mc, 0 if sc is not None else None, sc, "discovery")
    sd_h = SliceData(table, mc, n, sc, len(table.series) if sc is not None else None, "holdout")
    return sd_d, sd_h


def judge(h, sd_d, sd_h, N: int, P) -> Outcome | None:
    """Discover on the first part, replicate on the last.  None if it did not even hold on discovery."""
    rd = h.discover(sd_d, P)
    if not h.held(rd, P):
        return None
    if h.clean:
        return Outcome(h, rd, status="clean", reason="rule holds on every row: a derived column, nothing to report")
    rh = h.replicate(sd_h, sd_d, rd, P)
    if rh is None:
        return Outcome(h, rd, None, "in_sample_only", "the holdout cannot test it (too few rows in a group, or no data)")
    ok, why, hard = h.replicates(rd, rh, P)
    bits = h.bits(rh, N)
    if not ok:
        return Outcome(h, rd, rh, "refuted" if hard else "in_sample_only", why, bits)
    if h.kind == "stat" and abs(rh.effect) < P.min_effect:
        return Outcome(h, rd, rh, "in_sample_only",
                       f"holdout effect {abs(rh.effect):.3f} is below the minimum effect {P.min_effect}", bits)
    if bits < P.threshold_bits:
        return Outcome(h, rd, rh, "in_sample_only",
                       f"holdout evidence {bits:.1f} surplus bits is below the threshold {P.threshold_bits:g}", bits)
    okc, whyc = h.cost_ok(rd, rh, P)
    if not okc:
        return Outcome(h, rd, rh, "dropped", whyc, bits)
    return Outcome(h, rd, rh, "held", "", bits)


def still_holds(h, rd, rh_orig, rr: Result | None, N: int, P) -> bool:
    """Does the pattern survive the holdout test after an adjustment (detrending, seasonal means...)?"""
    if rr is None:
        return False
    if rr.effect * rh_orig.effect <= 0 or abs(rr.effect) < 0.5 * abs(rh_orig.effect):
        return False
    return h.bits(rr, N) >= P.threshold_bits
