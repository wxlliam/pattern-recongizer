"""Rank-based tests, evidence in bits, and the slice of a table a test runs on.

Evidence vocabulary follows hunter/detect/match.py: surplus bits are the evidence
beyond chance after subtracting fitted parameters and log2 of the hypotheses tried.
Here the evidence is -log2 of a holdout p-value (see `surplus_bits`).

Tests use ranks, not normality.  Because rows in a table are usually ordered in
time, the z-score is shrunk by an AR(1) variance factor computed from the
residual ranks (`deflate`); this is what keeps levels of random walks from
looking like patterns.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.stats import rankdata


def p_from_z(z: float) -> float:
    return math.erfc(abs(z) / math.sqrt(2.0))


def bits_from_p(p: float) -> float:
    return -math.log2(max(p, 1e-300))


def surplus_bits(p: float, hypotheses_tried: int, fitted_params: int = 0, bits_per_param: float = 8.0) -> float:
    """Same arithmetic as hunter.detect.match.surplus_bits, with evidence = -log2(p)."""
    return bits_from_p(p) - fitted_params * bits_per_param - math.log2(max(hypotheses_tried, 1))


def lag1(e: np.ndarray) -> float:
    if len(e) < 5:
        return 0.0
    e = e - e.mean()
    d = float((e * e).sum())
    return float((e[:-1] * e[1:]).sum() / d) if d > 0 else 0.0


def deflate(z: float, rho: float) -> float:
    rho = min(max(rho, 0.0), 0.999)
    return z * math.sqrt((1.0 - rho) / (1.0 + rho))


def tie_sum(ranks: np.ndarray) -> float:
    _, c = np.unique(ranks, return_counts=True)
    return float((c.astype(float) ** 3 - c).sum())


def panel_lag1(e: np.ndarray, codes: np.ndarray | None) -> float:
    """Lag-1 autocorrelation of residuals in row order and, for a long-format panel (several
    entities per date), along each entity's own time line; the larger one is used.  In a panel the
    rows of one entity are interleaved with the others, so row order alone hides how persistent
    each entity's values are (a random-walk price looks independent from row to row)."""
    rho = lag1(e)
    if codes is not None and len(codes) == len(e) and len(e) >= 5:
        o = np.lexsort((np.arange(len(e)), codes))
        rho = max(rho, lag1(e[o]))
    return rho


def mwu(r: np.ndarray, m: np.ndarray, ties: float, codes: np.ndarray | None = None):
    """Rank-sum test of group m against the rest on precomputed ranks r.
    Returns (z_adjusted, rank_biserial, n1, n2, rho) or None."""
    N = len(r)
    n1 = int(m.sum())
    n2 = N - n1
    if n1 < 2 or n2 < 2:
        return None
    R1 = float(r[m].sum())
    U1 = R1 - n1 * (n1 + 1) / 2.0
    var = n1 * n2 / 12.0 * ((N + 1) - ties / (N * (N - 1)))
    if var <= 0:
        return None
    z = (U1 - n1 * n2 / 2.0) / math.sqrt(var)
    rb = 2.0 * U1 / (n1 * n2) - 1.0
    m1, m2 = R1 / n1, (float(r.sum()) - R1) / n2
    rho = panel_lag1(np.where(m, r - m1, r - m2), codes)
    return deflate(z, rho), rb, n1, n2, rho


def spearman_lag(rx: np.ndarray, ry: np.ndarray, k: int):
    """Correlation of rank series rx[t] with ry[t+k]; returns (z_adjusted, r, n) or None."""
    a, b = rx[:-k], ry[k:]
    ok = np.isfinite(a) & np.isfinite(b)
    n = int(ok.sum())
    if n < 30:
        return None
    a, b = a[ok], b[ok]
    a = a - a.mean()
    b = b - b.mean()
    den = math.sqrt(float((a * a).sum() * (b * b).sum()))
    if den == 0:
        return None
    r = float((a * b).sum() / den)
    z = r * math.sqrt(n - 1)
    rx_ = lag1(rx[np.isfinite(rx)])
    ry_ = lag1(ry[np.isfinite(ry)])
    q = rx_ * ry_
    if q > 0:
        z *= math.sqrt((1 - min(q, 0.999)) / (1 + min(q, 0.999)))
    return z, r, n


class SliceData:
    """One period (discovery or holdout) of one table, with cached arrays and ranks.

    `transform`, if given, is applied lazily to numeric arrays (detrending,
    seasonal residuals, size stratification) so the same hypothesis can be re-run
    on adjusted data.
    """

    def __init__(self, table, lo: int, hi: int, slo: int | None, shi: int | None, name: str, transform=None):
        self.t = table
        self.lo, self.hi, self.slo, self.shi = lo, hi, slo, shi
        self.name = name
        self.transform = transform
        self._num, self._rank, self._srank = {}, {}, {}

    # -- geometry
    @property
    def n(self):
        return self.hi - self.lo

    def rows(self):
        return self.t.df["__row"].to_numpy()[self.lo:self.hi]

    def period(self) -> str:
        if self.t.time_col is not None and self.n:
            tt = self.t.df[self.t.time_col].iloc[self.lo:self.hi]
            return f"{tt.iloc[0].date()} to {tt.iloc[-1].date()}"
        r = self.rows()
        return f"rows {int(r[0])} to {int(r[-1])}" if len(r) else "empty"

    def row_span(self) -> str:
        r = self.rows()
        return f"{len(r)} rows, data rows {int(r.min())} to {int(r.max())} of the file" if len(r) else "0 rows"

    def with_transform(self, transform):
        return SliceData(self.t, self.lo, self.hi, self.slo, self.shi, self.name, transform)

    # -- main frame
    def num(self, col: str) -> np.ndarray:
        if col not in self._num:
            a = self.t.num[col][self.lo:self.hi]
            if self.transform is not None:
                a = self.transform(self, col, a, False)
            self._num[col] = a
        return self._num[col]

    def rank(self, col: str):
        """(ranks over valid values, local positions of valid values, tie sum)"""
        if col not in self._rank:
            a = self.num(col)
            v = np.flatnonzero(np.isfinite(a))
            r = rankdata(a[v]) if len(v) else np.array([])
            self._rank[col] = (r, v, tie_sum(r) if len(r) else 0.0)
        return self._rank[col]

    def feature(self, name: str) -> np.ndarray:
        return self.t.feat[name][0][self.lo:self.hi]

    def cat(self, col: str) -> np.ndarray:
        return self.t.df[col].to_numpy()[self.lo:self.hi]

    def pkey(self) -> np.ndarray | None:
        """Entity codes of a long-format panel (one row per entity and date), or None."""
        k = getattr(self.t, "panel_codes", None)
        return None if k is None else k[self.lo:self.hi]

    def times(self):
        return self.t.df[self.t.time_col].to_numpy()[self.lo:self.hi]

    # -- series frame (differenced columns)
    def has_series(self) -> bool:
        return self.t.series is not None and self.slo is not None and self.shi - self.slo >= 60

    def sfeature(self, name: str):
        f = self.t.series_feat.get(name)
        return None if f is None else f[self.slo:self.shi]

    def snum(self, col: str) -> np.ndarray:
        if col not in self._srank:
            a = self.t.series[col].to_numpy()[self.slo:self.shi]
            if self.transform is not None:
                a = self.transform(self, col, a, True)
            self._srank[col] = a
        return self._srank[col]

    def swnum(self, col: str) -> np.ndarray:
        """The prewhitened series (own past removed); what lead-lag ranks are computed on."""
        key = ("w", col)
        if key not in self._srank:
            src = self.t.series_w if self.t.series_w is not None else self.t.series
            a = src[col].to_numpy()[self.slo:self.shi]
            if self.transform is not None:
                a = self.transform(self, col, a, True)
            self._srank[key] = a
        return self._srank[key]

    def srank(self, col: str) -> np.ndarray:
        key = ("r", col)
        if key not in self._srank:
            a = self.swnum(col)
            out = np.full(len(a), np.nan)
            v = np.isfinite(a)
            if v.any():
                out[v] = rankdata(a[v])
            self._srank[key] = out
        return self._srank[key]

    def stimes(self):
        return None if self.t.series_time is None else self.t.series_time[self.slo:self.shi]


# ---------------------------------------------------------------- adjustments for the "already obvious" filters

def detrend_transform(sd, col, a, is_series):
    if is_series:
        return a
    ok = np.isfinite(a)
    if ok.sum() < 10:
        return a
    x = np.arange(len(a), dtype=float)
    A = np.vstack([x[ok], np.ones(ok.sum())]).T
    coef, *_ = np.linalg.lstsq(A, a[ok], rcond=None)
    return a - (coef[0] * x + coef[1])


def seasonal_transform(sd, col, a, is_series):
    """Remove weekday and month means."""
    out = a.copy()
    for fname in ("weekday", "month"):
        codes = sd.sfeature(fname) if is_series else (sd.feature(fname) if fname in sd.t.feat else None)
        if codes is None:
            continue
        ok = np.isfinite(out)
        for c in np.unique(codes):
            m = (codes == c) & ok
            if m.sum() >= 5:
                out[m] = out[m] - out[m].mean()
    return out


def indicator_transform(mask_fn):
    """Remove the mean shift of one indicator (a stronger, simpler hypothesis) from every column."""
    def f(sd, col, a, is_series):
        if is_series:
            return a
        m = mask_fn(sd)
        if m is None:
            return a
        out = a.copy()
        ok = np.isfinite(out)
        if (m & ok).sum() >= 5 and ((~m) & ok).sum() >= 5:
            out[m & ok] -= out[m & ok].mean() - out[(~m) & ok].mean()
        return out
    return f


def stratify_transform(size_col: str, bins: int = 5):
    """Replace each column by its rank within quantile bins of the size column."""
    def f(sd, col, a, is_series):
        if is_series or col == size_col:
            return a
        s = sd.t.num[size_col][sd.lo:sd.hi]
        ok = np.isfinite(s) & np.isfinite(a)
        out = np.full(len(a), np.nan)
        if ok.sum() < 50:
            return a
        edges = np.quantile(s[ok], np.linspace(0, 1, bins + 1)[1:-1])
        b = np.searchsorted(edges, s, side="right")
        for k in range(bins):
            m = ok & (b == k)
            if m.sum() >= 5:
                out[m] = (rankdata(a[m]) - 0.5) / m.sum()
        return out
    return f
