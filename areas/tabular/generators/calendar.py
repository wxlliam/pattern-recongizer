"""Calendar effects: weekday, month-end, month, quarter."""
from __future__ import annotations

import numpy as np

from ..hypotheses import GenOut
from .groupdiff import GroupDiff


def generate(table, P) -> GenOut:
    hyps = []
    for fname, (codes, labels) in table.feat.items():
        levels = [int(c) for c in np.unique(codes)]
        if fname == "month_end":
            levels = [1]
        for tgt in table.num:
            for lv in levels:
                if (codes == lv).sum() < 2 * P.min_group:
                    continue
                hyps.append(GroupDiff("calendar", tgt, ("cal", fname, lv)))
    return GenOut(hyps)
