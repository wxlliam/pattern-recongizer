"""Hypothesis generators.  Each exposes generate(table, params) -> GenOut and counts what it tried."""
from __future__ import annotations

from ..hypotheses import GenOut
from . import calendar, exact, leadlag, regime, segments

ALL = (("exact", exact), ("calendar", calendar), ("lead-lag", leadlag), ("segments", segments), ("regime", regime))


def generate_all(table, P, skip_invariant: bool = False):
    """All hypotheses for one table, plus the total number of comparisons tried."""
    hyps, tried, notes = [], 0, []
    for name, mod in ALL:
        out: GenOut = mod.generate(table, P)
        hs = out.hyps
        if skip_invariant:
            hs = [h for h in hs if not h.invariant]   # shuffling cannot break these; they are not rerun
        hyps += hs
        tried += out.extra_tried + sum(h.n_tried for h in hs)
        notes += out.notes
    return hyps, tried, notes
