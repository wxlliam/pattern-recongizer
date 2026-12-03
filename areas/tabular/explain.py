"""'Already obvious' filters.  A pattern that held out of sample is tried against simple baselines;
if re-running it on adjusted data makes it vanish, it is labelled as explained by that baseline.

Baselines, in order:
  1. a derived column (an exact function of other columns, or a pair made of a column and its own parts),
     or, for lead-lag, a delayed copy (one series repeats another k steps late: a stale print);
  2. an overall linear trend (straight line removed from the numeric columns);
  3. plain seasonality (weekday and month means removed), or, for calendar hypotheses, a simpler
     and stronger calendar hypothesis on the same column already found;
  4. group size (Simpson-type): the comparison redone inside bins of one obvious size column.
"""
from __future__ import annotations

import numpy as np

from .ingest import SIZE_HINT
from .kill import still_holds
from .stats import (detrend_transform, indicator_transform, seasonal_transform, stratify_transform)
from scipy.stats import rankdata


COPY_R = 0.9    # a lead-lag rank correlation this strong on both periods means one series repeats the other


def size_column(table) -> str | None:
    nums = [c for c, p in table.prof.items() if p.kind == "numeric" and c in table.num]
    hinted = [c for c in nums if SIZE_HINT.search(c)]
    if hinted:
        return hinted[0]
    if len(nums) < 3:
        return None
    best, bs = None, 0.0
    ranks = {c: rankdata(np.nan_to_num(table.num[c], nan=np.nanmedian(table.num[c]))) for c in nums}
    for c in nums:
        s = np.mean([abs(np.corrcoef(ranks[c], ranks[o])[0, 1]) for o in nums if o != c])
        if s > bs:
            best, bs = c, s
    return best if bs >= 0.4 else None


def derived_map(table) -> dict:
    m = dict(table.derived_map())
    for r in table.rel_candidates:
        m.setdefault(r["target"], r["parts"])
    return m


def related_sets(table, hyps) -> list:
    """Column groups tied together by an exact rule (sum, product, running balance) or a monotone function."""
    sets = [set(p) for p in table.monotone]
    for h in hyps:
        if h.kind == "rule" and h.family in ("total = sum of parts", "total = product of parts",
                                           "share = ratio of columns", "running balance"):
            sets.append(set(h.columns))
    # join groups that share a column: two running totals of the same amount (month-to-date and
    # cumulative) are tied to each other through it, though no single rule names both
    merged = []
    for st in sets:
        st = set(st)
        keep = []
        for g in merged:
            if g & st:
                st |= g
            else:
                keep.append(g)
        merged = keep + [st]
    return merged


def explain(out, sd_d, sd_h, N, P, table, held_all, size_col, related=()):
    """Return (baseline name, detail) or None for one held-out Outcome."""
    h, rd, rh = out.h, out.rd, out.rh
    if h.family == "outliers":
        z = np.abs(np.concatenate([h._vals(sd_d), h._vals(sd_h)]) - rd.detail["med"]) / rd.detail["mad"]
        z = z[np.isfinite(z)]
        q90, q99 = np.percentile(z, [90, 99])
        if q90 > 0 and q99 / q90 >= 2.0:
            return "a heavy-tailed column", f"its 99th percentile is {q99 / q90:.1f} times its 90th (a Gaussian gives 1.6)"
        return None
    if h.kind == "rule":
        return None
    dm = derived_map(table)
    cols = set(h.columns)
    # 1. derived column
    for rs in related:
        if len(rs & cols) >= 2:
            return "a derived column", f"{' and '.join(sorted(rs & cols))} are tied together by an exact rule or a one-to-one function"
    for t, parts in dm.items():
        if t in cols and any(p in cols for p in parts):
            return "a derived column", f"{t} is computed from {', '.join(parts)}"
    for tgt in h.targets():
        if tgt in dm:
            for o in held_all:
                if o is not out and o.h.family == h.family and o.h.key() == h.key() and set(o.h.targets()) & set(dm[tgt]):
                    return "a derived column", f"{tgt} is computed from {', '.join(dm[tgt])}, which show the same pattern"
    # 1b. a delayed copy: y repeats x (or something moving with x) k steps late, a stale or late print
    if h.family == "lead-lag":
        for o in held_all:
            if (o.h.family == "lead-lag" and o.h.y == h.y and o.h.k == h.k and o.rh is not None
                    and abs(o.rh.effect) >= COPY_R and abs(o.rd.effect) >= COPY_R):
                if o is out:
                    return ("a delayed copy", f"{h.y} repeats {h.x} {h.k} step(s) later (rank correlation "
                            f"{o.rh.effect:+.2f}): a stale or late print of the same quantity, not a lead to act on")
                return ("a delayed copy", f"{h.y} repeats {o.h.x} {h.k} step(s) later (rank correlation {o.rh.effect:+.2f}); "
                        f"{h.x} only moves with {o.h.x} on the same day")
    # 2. linear trend
    if h.family != "lead-lag":
        T = detrend_transform
        rr = h.replicate(sd_h.with_transform(T), sd_d.with_transform(T), rd, P)
        if not still_holds(h, rd, rh, rr, N, P):
            return "an overall linear trend", "the pattern disappears after a straight line is removed from each numeric column"
    # 3. seasonality / simpler hypothesis
    if h.family == "calendar":
        mine = out.bits
        for o in sorted((o for o in held_all if o is not out and o.h.family == "calendar"
                         and o.h.targets() == h.targets() and o.bits > mine), key=lambda o: -o.bits):
            fn = (lambda s, hh=o.h, dd=o.rd.detail: hh.mask(s, dd)[0])
            T = indicator_transform(fn)
            rr = h.replicate(sd_h.with_transform(T), sd_d.with_transform(T), rd, P)
            if not still_holds(h, rd, rh, rr, N, P):
                return "a simpler calendar hypothesis", f"captured by: {o.h.spec[1]} = {o.h.spec[2]} on {o.h.target}"
    elif table.feat or table.series_feat:
        T = seasonal_transform
        rr = h.replicate(sd_h.with_transform(T), sd_d.with_transform(T), rd, P)
        if not still_holds(h, rd, rh, rr, N, P):
            return "plain seasonality", "the pattern disappears after weekday and month averages are removed"
    # 4. group size
    if h.family in ("segment", "threshold") and size_col and size_col not in cols:
        T = stratify_transform(size_col)
        rr = h.replicate(sd_h.with_transform(T), sd_d.with_transform(T), rd, P)
        if not still_holds(h, rd, rh, rr, N, P):
            return "group size", f"the difference disappears when rows are compared inside bins of {size_col}"
    return None
