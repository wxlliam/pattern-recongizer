"""Group-versus-rest comparison: the engine behind calendar effects, segment differences and thresholds."""
from __future__ import annotations

import numpy as np
from scipy.stats import rankdata

from ..hypotheses import Hyp, Result
from ..stats import mwu, tie_sum

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def level_text(feature: str, level, label) -> str:
    if feature == "weekday":
        return f"on {WEEKDAYS[int(level)]}s"
    if feature == "month_end":
        return "in the last two days of the month"
    if feature == "month":
        return f"in {MONTHS[int(level) - 1]}"
    if feature == "quarter":
        return f"in quarter {int(level)}"
    return str(label)


class GroupDiff(Hyp):
    """Rows in one group have a different distribution of `target` from all other rows.

    spec = ("cal", feature_name, level) | ("cat", column, level) | ("thr", column, quantile)
    """

    def __init__(self, family: str, target: str, spec: tuple):
        self.family = family
        self.target = target
        self.spec = spec
        self.columns = (target, spec[1])

    def key(self):
        return (self.family, self.spec)

    def targets(self):
        return [self.target]

    # -- mask
    def mask(self, sd, detail):
        kind, name, level = self.spec
        if kind == "cal":
            return sd.feature(name) == level, None
        if kind == "cat":
            return sd.cat(name) == level, None
        thr = detail["thr"]
        x = sd.t.num[name][sd.lo:sd.hi]
        return x > thr, np.isfinite(x)

    def _run(self, sd, detail, P):
        if self.spec[0] == "thr" and self.spec[1] == self.target:
            return None
        r, v, ties = sd.rank(self.target)
        if len(v) < 2 * P.min_group:
            return None
        M, fvalid = self.mask(sd, detail)
        if fvalid is not None and not fvalid[v].all():
            keep = fvalid[v]
            v = v[keep]
            a = sd.num(self.target)[v]
            r = rankdata(a)
            ties = tie_sum(r)
        m = M[v]
        pk = sd.pkey()
        res = mwu(r, m, ties, None if pk is None else pk[v])
        if res is None:
            return None
        z, rb, n1, n2, rho = res
        if min(n1, n2) < P.min_group:
            return None
        a = sd.num(self.target)[v]
        from ..stats import p_from_z
        det = dict(detail)
        det.update(n_in=n1, n_out=n2, rho=round(rho, 3), z=z,
                   med_in=float(np.median(a[m])), med_out=float(np.median(a[~m])),
                   mean_in=float(a[m].mean()), mean_out=float(a[~m].mean()))
        return Result(rb, p_from_z(z), n1 + n2, det)

    def discover(self, sd, P):
        detail = {}
        if self.spec[0] == "thr":
            x = sd.t.num[self.spec[1]][sd.lo:sd.hi]
            x = x[np.isfinite(x)]
            if len(x) < 4 * P.min_group:
                return None
            detail["thr"] = float(np.quantile(x, self.spec[2]))
        return self._run(sd, detail, P)

    def replicate(self, sd_h, sd_d, rd, P):
        return self._run(sd_h, {k: rd.detail[k] for k in ("thr",) if k in rd.detail}, P)

    # -- text
    def _where(self):
        kind, name, level = self.spec
        if kind == "cal":
            labels = None
            return level_text(name, level, None)
        if kind == "cat":
            return f"when {name} is {level!r}"
        return f"when {name} is above its {int(level * 100)}th percentile"

    def statement(self, rd, rh=None, P=None):
        kind, name, level = self.spec
        word = "higher" if rd.effect > 0 else "lower"
        d = rd.detail
        s = (f"{self.target} is {word} {self._where()} than otherwise "
             f"(discovery: median {d['med_in']:.4g} versus {d['med_out']:.4g}, effect {rd.effect:+.2f}")
        if rh is not None:
            s += f"; holdout effect {rh.effect:+.2f}, median {rh.detail['med_in']:.4g} versus {rh.detail['med_out']:.4g}"
        s += ")."
        if kind == "thr":
            s += f" Threshold {d['thr']:.4g} was fixed on the discovery period."
        return s

    def formal(self):
        return (f"rank-sum test of {self.target} in group {self.spec} against all other rows; "
                "z shrunk by the AR(1) factor of residual ranks; two-sided; holdout p converted to bits")

    def how_wrong(self):
        w = ["The test compares group means of ranks; it does not model other things that change at the same time.",
             "If another column drives both this group and the target, the difference is real but not causal."]
        if self.spec[0] == "cal":
            w.append("Calendar groups can coincide with campaigns, pay cycles or reporting conventions in the export.")
        if self.spec[0] == "cat":
            w.append("Groups often differ in size or mix (a Simpson-type effect); we only stratified by one size column.")
        return w

    def evidence(self, sd_d, sd_h, rd, rh, P):
        def panel(sd, res):
            if res is None:
                return {"bars": []}
            d = res.detail
            r, v, _ = sd.rank(self.target)
            M, fv = self.mask(sd, {"thr": rd.detail.get("thr")})
            a = sd.num(self.target)
            m = M[v]
            av = a[v]
            out = []
            for lab, g in (("group", av[m]), ("all other rows", av[~m])):
                se = float(g.std(ddof=1) / np.sqrt(len(g))) if len(g) > 1 else 0.0
                out.append(dict(label=lab, value=float(g.mean()), lo=float(g.mean() - 1.96 * se),
                                hi=float(g.mean() + 1.96 * se), n=int(len(g))))
            return {"bars": out, "period": sd.period()}
        return {"type": "bars", "unit": f"mean of {self.target}",
                "discovery": panel(sd_d, rd), "holdout": panel(sd_h, rh)}
