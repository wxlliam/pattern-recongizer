"""Ranking survivors by surprise, simplicity and strength of evidence.

The three scores are each 0..5 and are set partly by rule and partly by judgment;
the rule-based parts are here so they are applied the same way to every candidate.
"""
from __future__ import annotations

import math

from .candidate import Candidate


def evidence_score(c: Candidate) -> float:
    """0..5 from the truth label and the surplus bits."""
    if c.truth == "Refuted":
        return 0.0
    if c.truth == "Proven":
        return 5.0
    base = 1.0 if c.truth == "Numerical" else 2.0
    return min(4.5, base + math.log2(max(c.surplus_bits, 1.0)) / 3.0)


def simplicity_score(c: Candidate) -> float:
    """0..5: shorter plain statements score higher (a proxy; adjust by hand in scores)."""
    words = len(c.statement.split())
    return max(0.0, min(5.0, 6.0 - words / 12.0))


def total(c: Candidate) -> float:
    s = dict(c.scores)
    ev = s.get("evidence", evidence_score(c))
    si = s.get("simplicity", simplicity_score(c))
    su = s.get("surprise", 2.5)   # judgment call: links between unrelated things score high
    return round(su * 2.0 + si + ev, 2)   # surprise counts double


def rank(cands: list[Candidate]) -> list[tuple[float, Candidate]]:
    live = [c for c in cands if c.status in ("survivor", "paper")]
    return sorted(((total(c), c) for c in live), key=lambda t: -t[0])
