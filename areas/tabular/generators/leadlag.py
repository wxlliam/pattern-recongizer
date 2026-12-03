"""Lead-lag relations: change in X at t against change in Y at t+k, for small k.

Wandering series are differenced (log returns for price-like columns) so spurious level correlation
between trending series never enters; stationary series are used as they are, because differencing
them again creates a lag-1 cross-correlation of -corr/2 out of a purely same-day correlation.  Every
series is then prewhitened (its own AR(5) past removed, fitted on discovery), so a same-day
correlation combined with autocorrelation cannot pass for a lead.
"""
from __future__ import annotations

import numpy as np

from ..hypotheses import GenOut, Hyp, Result
from ..stats import p_from_z, spearman_lag

NOT_PROFIT = ("This describes a statistical relation in past data. It is not a claim of profit, "
              "and it was not tested as a trading rule beyond the cost line below.")


class LeadLag(Hyp):
    family = "lead-lag"

    def __init__(self, x: str, y: str, k: int, trading: bool):
        self.x, self.y, self.k, self.trading = x, y, k, trading
        self.columns = (x, y)

    def key(self):
        return (self.family, self.x, self.y, self.k)

    def targets(self):
        return [self.y]

    def _run(self, sd, sign, P):
        if not sd.has_series():
            return None
        res = spearman_lag(sd.srank(self.x), sd.srank(self.y), self.k)
        if res is None:
            return None
        z, r, n = res
        det = dict(n=n)
        if self.trading:
            dx, dy = sd.snum(self.x)[:-self.k], sd.snum(self.y)[self.k:]
            ok = np.isfinite(dx) & np.isfinite(dy)
            if ok.sum() == 0:
                return None
            s = float(np.sign(r)) if sign is None else float(sign)
            pay = np.sign(dx[ok]) * s * dy[ok]
            det.update(gross=float(pay.mean()), net=float(pay.mean() - P.cost), cost=P.cost, sign=s)
        return Result(r, p_from_z(z), n, det)

    def discover(self, sd, P):
        return self._run(sd, None, P)

    def replicate(self, sd_h, sd_d, rd, P):
        sign = np.sign(rd.effect) if self.trading else None
        return self._run(sd_h, sign, P)

    def cost_ok(self, rd, rh, P):
        if not self.trading:
            return True, ""
        net = rh.detail["net"]
        if net <= 0:
            return False, (f"gross {rh.detail['gross']:.5f} per period on the holdout does not cover the "
                           f"cost {P.cost:.5f} (net {net:.5f})")
        return True, ""

    def statement(self, rd, rh=None, P=None):
        s = (f"After an unexpected rise in {self.x}, {self.y} tends to {'rise' if rd.effect > 0 else 'fall'} "
             f"{self.k} step{'s' if self.k > 1 else ''} later, and the other way round after a fall "
             f"('unexpected' = beyond what each column's own recent history predicts; "
             f"rank correlation {rd.effect:+.2f} in discovery")
        if rh is not None:
            s += f", {rh.effect:+.2f} in the holdout"
        s += ")."
        if self.trading and rh is not None:
            d = rh.detail
            s += (f" Holdout effect net of a cost of {d['cost']:.4%} per step: gross {d['gross']:.4%} "
                  f"minus cost = {d['net']:.4%} per step. {NOT_PROFIT}")
        elif self.trading:
            s += f" {NOT_PROFIT}"
        return s

    def formal(self):
        return (f"Spearman correlation of e({self.x})[t] with e({self.y})[t+{self.k}]; e = residual of an AR(5) fitted "
                "on discovery to the log return (price-like columns), the first difference (wandering levels) or the "
                "level itself (stationary columns); z shrunk by the AR(1) factor of both residual series")

    def how_wrong(self):
        w = ["Differences of both series may share a calendar rhythm (weekday, month) that the seasonality check only partly removes.",
             "Rows are treated as equally spaced steps; gaps (weekends, holidays) shift what 'k steps later' means.",
             "A rank correlation of this size is a weak signal; a small shift in cost, timing or data source can erase it."]
        if self.trading:
            w.append("Not a claim of profit: no slippage, taxes, capacity limits or look-ahead in prices were modelled.")
        return w

    def evidence(self, sd_d, sd_h, rd, rh, P):
        def panel(sd):
            if not sd.has_series():
                return {"points": []}
            a, b = sd.snum(self.x)[:-self.k], sd.snum(self.y)[self.k:]
            ok = np.isfinite(a) & np.isfinite(b)
            a, b = a[ok], b[ok]
            if len(a) < 25:
                return {"points": []}
            edges = np.quantile(a, np.linspace(0, 1, 6))
            idx = np.clip(np.searchsorted(edges, a, side="right") - 1, 0, 4)
            pts = [dict(x=float(a[idx == i].mean()), y=float(b[idx == i].mean()), n=int((idx == i).sum()))
                   for i in range(5)]
            return {"points": pts, "period": sd.period()}
        return {"type": "line", "xlabel": f"change in {self.x} (bin mean)",
                "ylabel": f"mean change in {self.y}, {self.k} step{'s' if self.k > 1 else ''} later",
                "discovery": panel(sd_d), "holdout": panel(sd_h)}


def generate(table, P) -> GenOut:
    s = table.series
    if s is None or table.sorted_by is not None:      # rows not in time order: "k steps later" means nothing
        return GenOut([])
    cols = [c for c in s.columns if table.prof[c].kind == "numeric"][:P.max_series]
    hyps = []
    for x in cols:
        for y in cols:
            if x == y:
                continue
            for k in range(1, P.max_lag + 1):
                hyps.append(LeadLag(x, y, k, table.series_price.get(x, False) and table.series_price.get(y, False)))
    return GenOut(hyps)
