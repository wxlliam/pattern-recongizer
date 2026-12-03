"""Segment differences (categorical columns) and simple thresholds (numeric columns)."""
from __future__ import annotations

import numpy as np

from ..hypotheses import GenOut
from .groupdiff import GroupDiff

QUANTILES = (0.1, 0.5, 0.9)


def generate(table, P) -> GenOut:
    hyps = []
    targets = list(table.num)
    for col in table.cat_cols():
        vc = table.df[col].value_counts()
        for lvl, cnt in vc.items():
            if cnt < 2 * P.min_group or table.n - cnt < 2 * P.min_group:
                continue
            for tgt in targets:
                if tgt == col or tgt.startswith(f"is:{col}="):
                    continue
                hyps.append(GroupDiff("segment", tgt, ("cat", col, lvl)))
    num_feats = [c for c, p in table.prof.items() if p.kind == "numeric" and c not in table.period_cols][:P.max_threshold_cols]
    for col in num_feats:
        for q in QUANTILES:
            for tgt in targets:
                if tgt == col:
                    continue
                hyps.append(GroupDiff("threshold", tgt, ("thr", col, q)))
    return GenOut(hyps)
