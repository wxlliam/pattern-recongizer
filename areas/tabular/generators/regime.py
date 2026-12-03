"""Outliers and regime changes (a level shift at a date)."""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import norm, rankdata

from ..hypotheses import GenOut, Hyp, Result
from ..stats import deflate, lag1, p_from_z, panel_lag1, surplus_bits, tie_sum


class Regime(Hyp):
    family = "regime"

    def __init__(self, target: str, grid: int):
        self.target = target
        self.columns = (target,)
        self.n_tried = grid
        self.grid = grid

    def key(self):
        return (self.family, self.target)

    def _label(self, sd, pos):
        if sd.t.time_col is not None:
            return str(sd.times()[pos])[:10]
        return f"row {int(sd.rows()[pos])}"

    def discover(self, sd, P):
        r, v, ties = sd.rank(self.target)
        N = len(r)
        if N < 4 * P.min_group:
            return None
        lo, hi = max(P.min_group, int(0.15 * N)), min(N - P.min_group, int(0.85 * N))
        cands = np.unique(np.linspace(lo, hi, self.grid).astype(int))
        cs = np.concatenate([[0.0], np.cumsum(r)])
        best, bz = None, 0.0
        for c in cands:
            n2, n1 = c, N - c                      # before: first c, after: the rest
            R1 = cs[-1] - cs[c]
            U1 = R1 - n1 * (n1 + 1) / 2.0
            var = n1 * n2 / 12.0 * ((N + 1) - ties / (N * (N - 1)))
            z = (U1 - n1 * n2 / 2.0) / math.sqrt(var) if var > 0 else 0.0
            if abs(z) > abs(bz):
                best, bz = int(c), z
        if best is None:
            return None
        m = np.zeros(N, bool)
        m[best:] = True
        n1, n2 = N - best, best
        U1 = r[m].sum() - n1 * (n1 + 1) / 2.0
        rb = 2 * U1 / (n1 * n2) - 1
        e = np.where(m, r - r[m].mean(), r - r[~m].mean())
        pk = sd.pkey()
        z = deflate(bz, panel_lag1(e, None if pk is None else pk[v]))
        a = sd.num(self.target)[v]
        pos = int(v[best])
        det = dict(cut_local=pos, label=self._label(sd, pos), z=z,
                   med_before=float(np.median(a[:best])), med_after=float(np.median(a[best:])))
        return Result(rb, p_from_z(z), N, det)

    def replicate(self, sd_h, sd_d, rd, P):
        pre = sd_d.num(self.target)[:rd.detail["cut_local"]]
        hold = sd_h.num(self.target)
        kd, kh = sd_d.pkey(), sd_h.pkey()
        codes = None
        if kd is not None:
            codes = np.concatenate([kd[:rd.detail["cut_local"]][np.isfinite(pre)], kh[np.isfinite(hold)]])
        pre, hold = pre[np.isfinite(pre)], hold[np.isfinite(hold)]
        if len(pre) < P.min_group or len(hold) < P.min_group:
            return None
        a = np.concatenate([pre, hold])
        r = rankdata(a)
        m = np.zeros(len(a), bool)
        m[len(pre):] = True
        n1, n2 = len(hold), len(pre)
        N = n1 + n2
        U1 = r[m].sum() - n1 * (n1 + 1) / 2.0
        ties = tie_sum(r)
        var = n1 * n2 / 12.0 * ((N + 1) - ties / (N * (N - 1)))
        if var <= 0:
            return None
        z = (U1 - n1 * n2 / 2.0) / math.sqrt(var)
        rb = 2 * U1 / (n1 * n2) - 1
        e = np.where(m, r - r[m].mean(), r - r[~m].mean())
        z = deflate(z, panel_lag1(e, codes))
        det = dict(med_before=float(np.median(pre)), med_after=float(np.median(hold)), z=z)
        return Result(rb, p_from_z(z), N, det)

    def statement(self, rd, rh=None, P=None):
        d = rd.detail
        word = "up" if rd.effect > 0 else "down"
        s = (f"The level of {self.target} shifted {word} around {d['label']}: median {d['med_before']:.4g} before, "
             f"{d['med_after']:.4g} after (effect {rd.effect:+.2f}, date picked from {self.grid} candidates on the discovery period)")
        if rh is not None:
            s += (f"; in the holdout the median is {rh.detail['med_after']:.4g} against the "
                  f"pre-shift {rh.detail['med_before']:.4g} (effect {rh.effect:+.2f})")
        return s + "."

    def formal(self):
        return (f"best split date of {self.target} on discovery by rank-sum z over {self.grid} candidates; "
                "holdout compared with the pre-shift discovery rows; AR(1)-shrunk z")

    def how_wrong(self):
        return ["A level shift can be a one-off event (price change, reclassification, data migration), not something that recurs.",
                "The date was chosen from the discovery period; only the persistence of the shifted level was tested on the holdout.",
                "Slow drift looks like a shift when seen through one split; the linear-trend check removes only a straight line."]

    def evidence(self, sd_d, sd_h, rd, rh, P):
        def panel(sd, mark=None):
            a = sd.num(self.target)
            v = np.flatnonzero(np.isfinite(a))
            step = max(1, len(v) // 120)
            pts = [dict(x=int(i), y=float(a[i])) for i in v[::step]]
            return {"points": pts, "mark": mark, "period": sd.period()}
        return {"type": "series", "ylabel": self.target, "discovery": panel(sd_d, rd.detail["cut_local"]),
                "holdout": panel(sd_h)}


class Outliers(Hyp):
    family = "outliers"
    kind = "rule"
    invariant = True

    def __init__(self, target: str, persistent: bool, log: bool = False):
        self.target = target
        self.columns = (target,)
        self.persistent = persistent
        self.log = log

    def key(self):
        return (self.family, self.target)

    def _vals(self, sd):
        a = sd.num(self.target)
        if self.log:
            with np.errstate(invalid="ignore", divide="ignore"):
                a = np.log(a)
        if self.persistent:
            a = np.concatenate([[np.nan], np.diff(a)])
        return a

    def discover(self, sd, P):
        a = self._vals(sd)
        v = a[np.isfinite(a)]
        if len(v) < P.min_rule_rows:
            return None
        med = float(np.median(v))
        mad = float(np.median(np.abs(v - med))) * 1.4826
        if mad <= 0:
            return None
        return self._count(sd, med, mad, P)

    def _count(self, sd, med, mad, P):
        a = self._vals(sd)
        z = np.abs((a - med) / mad)
        fin = np.isfinite(z)
        # an unusual value must also stand clear of the largest ordinary value in its own period,
        # so the natural tail of a heavy-tailed column is not mistaken for a spike
        ordinary = z[fin & (z <= P.outlier_k)]
        top = float(ordinary.max()) if len(ordinary) else 0.0
        hit = np.flatnonzero(fin & (z > P.outlier_k) & (z > 2.0 * top))
        rows = sd.rows()[hit]
        p1 = 2 * norm.sf(P.outlier_k)
        return Result(float(len(hit)), max(p1 ** max(len(hit), 1), 1e-300) if len(hit) else 1.0, int(fin.sum()),
                      dict(med=med, mad=mad, rows=[int(r) for r in rows[:50]], values=[float(a[i]) for i in hit[:50]],
                           count=int(len(hit))))

    def held(self, rd, P):
        return rd is not None and rd.detail["count"] >= 1

    def replicate(self, sd_h, sd_d, rd, P):
        return self._count(sd_h, rd.detail["med"], rd.detail["mad"], P)

    def replicates(self, rd, rh, P):
        if rh.detail["count"] >= 1:
            return True, "", False
        return False, "no extreme values in the holdout, so nothing could be held out", False

    def statement(self, rd, rh=None, P=None):
        what = "day-to-day changes in" if self.persistent else ("log values of" if self.log else "values of")
        s = (f"Some {what} {self.target} lie more than {P.outlier_k:g} robust standard deviations from the typical value: "
             f"{rd.detail['count']} rows in discovery")
        if rh is not None:
            s += f", {rh.detail['count']} in the holdout"
        return s + ". Gaussian chance would give essentially none, but heavy-tailed money data often has some."

    def formal(self):
        return f"|x - median| / (1.4826 MAD) > k with median and MAD fixed on discovery; k = outlier_k"

    def how_wrong(self):
        return ["Heavy tails are normal in sales and bank data; a few large rows may be legitimate (bulk orders, annual fees).",
                "The robust scale is estimated from the discovery period only."]

    def evidence(self, sd_d, sd_h, rd, rh, P):
        return {"type": "bars", "unit": "extreme rows",
                "discovery": {"bars": [dict(label="extreme rows", value=float(rd.detail["count"]), lo=0, hi=0, n=rd.n)],
                              "period": sd_d.period()},
                "holdout": {"bars": [dict(label="extreme rows", value=float(rh.detail["count"]), lo=0, hi=0, n=rh.n)],
                            "period": sd_h.period()},
                "violations": {"count": rd.detail["count"] + rh.detail["count"],
                               "rows": rd.detail["rows"] + rh.detail["rows"]}}


def generate(table, P) -> GenOut:
    hyps = []
    for c in table.num:
        p = table.prof.get(c)
        if p is None or p.kind != "numeric":
            continue
        if table.sorted_by is None:                    # a "shift at row r" in a value-sorted file is the sort itself
            hyps.append(Regime(c, P.regime_grid))
        a = table.num[c]
        a = a[np.isfinite(a)]
        skewed = len(a) > 10 and a.min() > 0 and _skew(a) > 1.0
        hyps.append(Outliers(c, persistent=p.price_like or abs(_lag1(table.num[c])) > 0.9, log=bool(skewed)))
    return GenOut(hyps)


def _lag1(a):
    a = a[np.isfinite(a)]
    return lag1(a)


def _skew(a):
    s = a.std()
    return float(((a - a.mean()) ** 3).mean() / s ** 3) if s > 0 else 0.0
