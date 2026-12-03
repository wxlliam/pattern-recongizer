"""Load tables (CSV / XLSX / JSON), profile columns, find the time column and derived columns.

A `Table` is the cleaned, time-ordered frame plus everything the generators need
(numeric arrays, calendar features, differenced series).  Nothing here looks at
outcomes; it only describes the data.
"""
from __future__ import annotations

import csv
import itertools
import json
import re
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

SUFFIXES = (".csv", ".tsv", ".txt", ".xlsx", ".xlsm", ".json")
TIME_HINT = re.compile(r"(date|time|day|timestamp|period|posted|booked|month)", re.I)
ID_HINT = re.compile(r"(^|[_\s])(id|ref|no|num|number|code|uuid|key|invoice|txn|transaction)($|[_\s])|(_id$|id$)", re.I)
PRICE_HINT = re.compile(r"(price|close|adj|px|nav|rate|index|open|high|low)", re.I)
SIZE_HINT = re.compile(r"(qty|quantity|units|count|size|volume|items|weight|n_|num_)", re.I)
DATE_RE = re.compile(r"^\s*\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4}")


@dataclass
class ColProfile:
    name: str
    kind: str                 # numeric | categorical | date | identifier | text | constant
    dtype: str
    n_missing: int
    n_unique: int
    small_int: bool = False   # numeric-valued but few levels: usable as feature and as target
    price_like: bool = False
    note: str = ""

    def to_json(self):
        return dict(self.__dict__)


# ---------------------------------------------------------------- loading

def list_files(path: Path) -> list[Path]:
    if path.is_dir():
        return sorted(p for p in path.rglob("*") if p.suffix.lower() in SUFFIXES and p.is_file())
    return [path]


def load_file(path: Path) -> list[tuple[str, pd.DataFrame]]:
    suf = path.suffix.lower()
    if suf in (".csv", ".tsv", ".txt"):
        df = read_delimited(path)
        return [] if df is None else [(path.stem, df)]
    if suf in (".xlsx", ".xlsm"):
        sheets = pd.read_excel(path, sheet_name=None)
        return [(f"{path.stem}[{s}]", d) for s, d in sheets.items() if len(d)]
    if suf == ".json":
        obj = json.loads(path.read_text())
        if isinstance(obj, dict):
            lists = [k for k, v in obj.items() if isinstance(v, list) and v and isinstance(v[0], dict)]
            if lists:
                return [(f"{path.stem}[{k}]", pd.json_normalize(obj[k])) for k in lists]
            return [(path.stem, pd.DataFrame(obj))]
        return [(path.stem, pd.json_normalize(obj))]
    raise ValueError(f"unsupported file type: {path}")


def read_delimited(path: Path) -> pd.DataFrame | None:
    """Read a CSV/TSV export the way people actually get them from banks and shops.

    The delimiter is chosen from , ; tab | by which one gives the most lines a consistent number of
    fields; title lines above the header (account name, export date) are skipped; lines with a
    different number of fields (a totals line, a footer) are skipped and counted in a note.
    Returns None for a file that is not a table (a README, an empty file)."""
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("latin-1")
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < 2:
        return None
    seps = ["\t"] if path.suffix.lower() == ".tsv" else [",", ";", "\t", "|"]
    best = None
    sample = lines[:400]
    for sep in seps:
        counts = np.array([len(r) for r in csv.reader(sample, delimiter=sep)])
        vals, cn = np.unique(counts, return_counts=True)
        m = int(vals[np.argmax(cn)])
        share = float((counts == m).mean())
        if m >= 2 and (best is None or (share, m) > (best[1], best[2])):
            best = (sep, share, m, counts)
    if best is None or best[1] < 0.5:
        return None
    sep, _, m, counts = best
    first = int(np.flatnonzero(counts == m)[0])
    body = lines[first:]
    rows = list(csv.reader(body, delimiter=sep))
    good = [r for r in rows if len(r) == m]
    bad = len(rows) - len(good)
    if len(good) < 2:
        return None
    header = [h.strip() for h in good[0]]
    df = pd.DataFrame(good[1:], columns=header).replace({"": np.nan})
    notes = []
    if first:
        notes.append(f"{first} line(s) above the column headers were skipped (a title or account details)")
    if bad:
        notes.append(f"{bad} line(s) with a different number of fields were skipped (totals or footer lines?)")
    df.attrs["notes"] = notes
    return df


# ---------------------------------------------------------------- cleaning

def _loose_numeric(s: pd.Series) -> pd.Series | None:
    """Parse '1,234.50', '$12', '(45.00)', '12%' strings; None if fewer than 90% parse."""
    nn = s.dropna().astype(str).str.strip()
    nn = nn[nn != ""]
    if len(nn) == 0:
        return None
    t = s.astype(str).str.strip().str.replace("\u2212", "-", regex=False)
    # bank conventions: (45.00), 45.00-, 45.00 DR are debits; 45.00 CR is a credit
    neg = t.str.match(r"^\(.*\)$") | t.str.match(r"^[^-]*\d-$") | t.str.match(r"(?i)^.*\d\s*DR$")
    t = t.str.replace(r"(?i)\s*(DR|CR)$", "", regex=True).str.replace(r"^([^-]*\d)-$", r"\1", regex=True)
    nn2 = t[s.notna()]
    # decimal comma (1.234,56 or 12,5): every value with a separator ends in ',d' or ',dd', none in '.d' or '.dd'
    if nn2.str.contains(r",\d{1,2}\)?$").mean() > 0.5 and not nn2.str.contains(r"\.\d{1,2}\)?$").any():
        t = t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    t = t.str.replace(r"[()$€£,%\s]", "", regex=True)
    out = pd.to_numeric(t.where(s.notna()), errors="coerce")
    out = out.where(~neg, -out)
    if out.notna().sum() >= 0.9 * len(nn):
        return out
    return None


def _loose_date(s: pd.Series, name: str) -> pd.Series | None:
    nn = s.dropna().astype(str)
    if len(nn) == 0:
        return None
    sample = nn.head(50)
    if not (sample.str.match(DATE_RE).mean() > 0.8):
        return None
    dayfirst, note = _day_month_order(nn, name)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            d = pd.to_datetime(s, errors="coerce", format="mixed", dayfirst=dayfirst)
        except (ValueError, TypeError):
            d = pd.to_datetime(s, errors="coerce", dayfirst=dayfirst)
    if d.notna().sum() < 0.9 * len(nn):
        return None
    if note:
        d.attrs["note"] = note
    return d


DM_RE = re.compile(r"^\s*(\d{1,2})[/.-](\d{1,2})[/.-](\d{2,4})\b")


def _monotone_share(d: pd.Series) -> float:
    v = d.dropna().to_numpy().astype("datetime64[ns]").astype(np.int64)
    if len(v) < 3:
        return 0.0
    dv = np.diff(v)
    return max(float((dv >= 0).mean()), float((dv <= 0).mean()))


def _day_month_order(nn: pd.Series, name: str) -> tuple[bool, str]:
    """Decide once, for the whole column, whether dd/mm/yyyy or mm/dd/yyyy is meant.

    Parsing value by value lets '05/03/2021' and '13/03/2021' be read with different conventions,
    which silently scrambles the time order of every row with a day of 12 or less."""
    m = nn.str.extract(DM_RE)
    m = m.dropna()
    if len(m) < 0.8 * len(nn) or not len(m):
        return False, ""                      # ISO (yyyy-mm-dd) or other unambiguous formats
    a, b = m[0].astype(int), m[1].astype(int)
    if (a > 12).any() and not (b > 12).any():
        return True, ""
    if (b > 12).any() and not (a > 12).any():
        return False, ""
    if (a > 12).any() and (b > 12).any():
        return False, f"{name}: day and month positions are inconsistent within the column; parsed value by value"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        mdy = pd.to_datetime(nn, errors="coerce", format="mixed", dayfirst=False)
        dmy = pd.to_datetime(nn, errors="coerce", format="mixed", dayfirst=True)
    sd, sm = _monotone_share(dmy), _monotone_share(mdy)
    df_ = sd > sm
    why = ("because that keeps the file in date order better" if sd != sm
           else "by default: both readings are equally plausible, so check the dates")
    return bool(df_), (f"{name}: no value shows whether it is day/month or month/day; read as "
                       f"{'day/month' if df_ else 'month/day'}/year {why}")


def _lag1(x: np.ndarray) -> float:
    x = x[np.isfinite(x)]
    if len(x) < 5:
        return 0.0
    x = x - x.mean()
    d = float((x * x).sum())
    return float((x[:-1] * x[1:]).sum() / d) if d > 0 else 0.0


LEVEL_LAG1 = 0.9      # a non-price column whose lag-1 autocorrelation reaches this is differenced for lead-lag
WHITEN_P = 5          # AR order removed from every lead-lag series before cross-correlating


def prewhiten(series: pd.DataFrame, cut: int, p: int = WHITEN_P) -> pd.DataFrame:
    """Remove each column's own AR(p) dynamics, fitted on the discovery rows [0, cut) only.

    What is left is the part of each series its own past does not predict.  Two series that are
    only correlated on the same day then have no cross-correlation at any lag k >= 1, whatever
    their autocorrelation (Box-Jenkins prewhitening); a genuine lead survives.
    """
    out = {}
    for c in series.columns:
        a = series[c].to_numpy(float)
        n = len(a)
        if n < 4 * p + 10:
            out[c] = a.copy()
            continue
        X = np.column_stack([a[p - i - 1:n - i - 1] for i in range(p)])     # lags 1..p for targets a[p:]
        y = a[p:]
        ok = np.isfinite(X).all(1) & np.isfinite(y)
        fit = ok & (np.arange(p, n) < cut)
        e = np.full(n, np.nan)
        if fit.sum() < 3 * p + 10:
            out[c] = a - np.nanmean(a[:max(cut, 1)])
            continue
        A = np.column_stack([X[fit], np.ones(int(fit.sum()))])
        coef, *_ = np.linalg.lstsq(A, y[fit], rcond=None)
        pred = np.where(ok, np.nan_to_num(X) @ coef[:p] + coef[p], np.nan)
        e[p:] = y - pred
        out[c] = e
    return pd.DataFrame(out)


def clean_frame(df: pd.DataFrame, notes: list | None = None) -> pd.DataFrame:
    notes = [] if notes is None else notes
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    df = df.loc[:, ~df.columns.duplicated()]
    df = df.dropna(axis=1, how="all").dropna(axis=0, how="all").reset_index(drop=True)
    for c in df.columns:
        s = df[c]
        if pd.api.types.is_datetime64_any_dtype(s):
            continue
        if s.dtype == object or pd.api.types.is_string_dtype(s):
            d = _loose_date(s, c)
            if d is not None:
                if d.attrs.get("note"):
                    notes.append(d.attrs["note"])
                df[c] = d
                continue
            n = _loose_numeric(s)
            if n is not None:
                df[c] = n
    return df


# ---------------------------------------------------------------- profiling

def profile_columns(df: pd.DataFrame) -> dict[str, ColProfile]:
    n = len(df)
    prof: dict[str, ColProfile] = {}
    for c in df.columns:
        s = df[c]
        nu = int(s.nunique(dropna=True))
        miss = int(s.isna().sum())
        if pd.api.types.is_datetime64_any_dtype(s):
            prof[c] = ColProfile(c, "date", str(s.dtype), miss, nu)
        elif nu <= 1:
            prof[c] = ColProfile(c, "constant", str(s.dtype), miss, nu)
        elif pd.api.types.is_bool_dtype(s):
            prof[c] = ColProfile(c, "categorical", "bool", miss, nu)
        elif pd.api.types.is_numeric_dtype(s):
            integer = bool(np.all(np.mod(s.dropna().to_numpy(float), 1) == 0)) if nu else False
            ratio = nu / max(n - miss, 1)
            mono = bool(integer and nu and n >= 20 and ratio >= 0.99 and (np.diff(s.dropna().to_numpy(float)) > 0).all())
            if integer and ((ID_HINT.search(c) and ratio >= 0.9 and n >= 20) or mono):
                prof[c] = ColProfile(c, "identifier", str(s.dtype), miss, nu)
            elif integer and nu <= 12:
                prof[c] = ColProfile(c, "categorical", str(s.dtype), miss, nu, small_int=True)
            else:
                v = s.to_numpy(float)
                pl = bool(np.nanmin(v) > 0 and _lag1(v) >= 0.95 and n >= 30)
                prof[c] = ColProfile(c, "numeric", str(s.dtype), miss, nu, price_like=bool(pl))
        else:
            ratio = nu / max(n - miss, 1)
            ml = s.dropna().astype(str).str.len().mean() if nu else 0
            if ratio >= 0.9 and n >= 20 and (ID_HINT.search(c) or ml <= 24):
                prof[c] = ColProfile(c, "identifier", "string", miss, nu)
            elif ml > 40 and ratio > 0.5:
                prof[c] = ColProfile(c, "text", "string", miss, nu)
            elif nu <= max(50, int(0.05 * n)):
                prof[c] = ColProfile(c, "categorical", "string", miss, nu)
            else:
                prof[c] = ColProfile(c, "text", "string", miss, nu, note="high-cardinality strings")
    return prof


def pick_time_col(df: pd.DataFrame, prof: dict[str, ColProfile]) -> str | None:
    cands = [c for c, p in prof.items() if p.kind == "date" and p.n_missing <= 0.2 * len(df)]
    if not cands:
        return None
    hinted = [c for c in cands if TIME_HINT.search(c)]
    pool = hinted or cands
    return max(pool, key=lambda c: prof[c].n_unique)


# ---------------------------------------------------------------- derived columns

def _tol(v: np.ndarray) -> float:
    v = v[np.isfinite(v)]
    if len(v) == 0:
        return 1e-9
    if np.all(np.abs(v * 100 - np.round(v * 100)) < 1e-6):
        return 0.0051
    for d in range(3, 7):          # a column rounded to d decimals (shares, rates): half a unit of the last digit
        if np.all(np.abs(v * 10 ** d - np.round(v * 10 ** d)) < 1e-6):
            return 0.51 * 10.0 ** -d
    return 1e-6 * max(float(np.abs(v).max()), 1.0)


def scan_relations(df: pd.DataFrame, cols: list[str], max_parts: int = 3, sample: int = 120):
    """Look for columns that equal a sum of 1..3 other columns, a product of two, or a ratio of two.

    Returns (relations, tried).  A relation is a dict with target, parts, op, rate (share
    of non-trivial rows that match).  `tried` counts every combination examined, including
    those screened out on a row sample; the multiple-comparison correction needs it.
    """
    cols = [c for c in cols if np.nanstd(df[c].to_numpy(float)) > 0]
    arr = {c: df[c].to_numpy(float) for c in cols}
    n, nc = len(df), len(cols)
    if nc < 2:
        return [], 0
    sel = np.linspace(0, n - 1, min(n, sample)).astype(int)
    X = np.column_stack([arr[c][sel] for c in cols])
    combos, ops = [(i,) for i in range(nc)], ["sum"] * nc
    for k in range(2, max_parts + 1):
        if k == 3 and nc > 25:
            continue
        cs = list(itertools.combinations(range(nc), k))
        combos += cs
        ops += ["sum"] * len(cs)
    pr = list(itertools.combinations(range(nc), 2))
    combos += pr
    ops += ["product"] * len(pr)
    rt = list(itertools.permutations(range(nc), 2))      # a share or rate: target = a / b
    combos += rt
    ops += ["ratio"] * len(rt)
    idx = [np.array([c[j] if j < len(c) else -1 for c in combos]) for j in range(3)]
    S = np.zeros((len(sel), len(combos)))
    for j in range(3):
        col = X[:, np.maximum(idx[j], 0)]
        valid = idx[j] >= 0
        S = S + np.where(valid, col, 0.0) * np.array([1.0 if (o == "sum" or j == 0) else 0.0 for o in ops])
    prodmask = np.array([o == "product" for o in ops])
    if prodmask.any():
        S[:, prodmask] = X[:, idx[0][prodmask]] * X[:, idx[1][prodmask]]
    ratiomask = np.array([o == "ratio" for o in ops])
    if ratiomask.any():
        with np.errstate(divide="ignore", invalid="ignore"):
            S[:, ratiomask] = X[:, idx[0][ratiomask]] / X[:, idx[1][ratiomask]]
    sizes = np.array([1 if o == "ratio" else len(c) for c, o in zip(combos, ops)], float)
    member = np.zeros((len(combos), nc), bool)
    for ci, c in enumerate(combos):
        member[ci, list(c)] = True
    rels, tried = [], 0
    for ti, t in enumerate(cols):
        T = arr[t]
        tol = _tol(T)
        legal = ~member[:, ti]
        tried += int(legal.sum())
        Ts = X[:, ti][:, None]
        ok = np.abs(S - Ts) <= tol * sizes
        nz = ((Ts != 0) | (S != 0)) & np.isfinite(S) & np.isfinite(Ts)
        rate = (ok & nz).sum(0) / np.maximum(nz.sum(0), 1)
        for ci in np.flatnonzero(legal & (rate >= 0.8) & (nz.sum(0) >= 10)):
            c, op = combos[ci], ops[ci]
            parts = [cols[j] for j in c]
            with np.errstate(divide="ignore", invalid="ignore"):
                Sf = (sum(arr[p] for p in parts) if op == "sum" else arr[parts[0]] * arr[parts[1]] if op == "product"
                      else arr[parts[0]] / arr[parts[1]])
            k = 1 if op == "ratio" else len(parts)
            okf = np.abs(Sf - T) <= tol * k
            nzf = ((T != 0) | (Sf != 0)) & np.isfinite(T) & np.isfinite(Sf)
            if nzf.sum() < 10:
                continue
            r = float(okf[nzf].mean())
            if r >= 0.9:
                rels.append(dict(target=t, parts=parts, op=op, rate=r, tol=tol * k))
    best: dict[str, dict] = {}
    for r in rels:
        cur = best.get(r["target"])
        if cur is None or (r["rate"], -len(r["parts"])) > (cur["rate"], -len(cur["parts"])):
            best[r["target"]] = r
    return list(best.values()), tried


# ---------------------------------------------------------------- the Table

@dataclass
class Table:
    name: str
    df: pd.DataFrame                         # time-ordered; has __row (1-based data row in the file) and __ooo
    prof: dict
    time_col: str | None
    relations: list = field(default_factory=list)     # exact (rate == 1) derived columns
    rel_candidates: list = field(default_factory=list)  # rate >= 0.9 (includes broken ones)
    rel_tried: int = 0
    monotone: list = field(default_factory=list)   # pairs of columns that are rank-for-rank identical
    notes: list = field(default_factory=list)
    scrambled: bool = False

    # filled by prepare()
    num: dict = field(default_factory=dict)       # name -> float array (main frame)
    feat: dict = field(default_factory=dict)      # calendar feature name -> (codes, labels)
    series: pd.DataFrame | None = None
    series_feat: dict = field(default_factory=dict)
    series_price: dict = field(default_factory=dict)
    series_time: np.ndarray | None = None
    series_w: pd.DataFrame | None = None          # series with each column's own AR(p) past removed (lead-lag ranks)
    series_level: list = field(default_factory=list)  # columns used as levels, not differenced
    panel_key: str | None = None                  # entity column of a long-format panel
    sorted_by: str | None = None                  # no time column and rows sorted by this column
    period_cols: list = field(default_factory=list)   # monthly figures repeated on every row of the month
    panel_codes: np.ndarray | None = None
    cut: tuple | None = None                      # (main_cut_pos, series_cut_pos)

    @property
    def n(self):
        return len(self.df)

    def user_cols(self):
        return [c for c in self.df.columns if not c.startswith("__")]

    def target_cols(self):
        """Numeric-valued columns usable as the thing being explained."""
        out = []
        for c, p in self.prof.items():
            if p.kind == "numeric" or (p.kind == "categorical" and p.small_int):
                out.append(c)
        return out

    def cat_cols(self):
        return [c for c, p in self.prof.items() if p.kind == "categorical" and 2 <= p.n_unique <= 30]

    def derived_map(self) -> dict:
        return {r["target"]: r["parts"] for r in self.relations}

    # -------- preparation
    def prepare(self, P):
        df = self.df
        self.num = {}
        for c in self.target_cols():
            if c in self.period_cols:
                continue
            self.num[c] = df[c].to_numpy(float)
        # binary string columns become rate targets
        for c, p in self.prof.items():
            if p.kind == "categorical" and not p.small_int and p.n_unique == 2:
                vc = df[c].value_counts()
                lvl = vc.index[-1]
                self.num[f"is:{c}={lvl}"] = (df[c] == lvl).to_numpy(float)
        self.feat = {}
        if self.time_col is not None:
            t = df[self.time_col]
            span = (t.max() - t.min()).days if t.notna().any() else 0
            if span >= 28:
                self.feat["weekday"] = (t.dt.day_of_week.to_numpy(), list("Mon Tue Wed Thu Fri Sat Sun".split()))
            if span >= 90:
                me = (t.dt.is_month_end | ((t + pd.Timedelta(days=1)).dt.is_month_end)).to_numpy().astype(int)
                self.feat["month_end"] = (me, ["not month-end", "month-end (last 2 days)"])
            if span >= 400:
                self.feat["month"] = (t.dt.month.to_numpy(), None)
                self.feat["quarter"] = (t.dt.quarter.to_numpy(), None)
        self._prepare_series(P)
        self._prepare_cut(P)

    def _prepare_series(self, P):
        df = self.df
        cols = [c for c, p in self.prof.items() if p.kind == "numeric" and c not in self.period_cols]
        self.series, self.series_feat, self.series_price, self.series_time = None, {}, {}, None
        self.series_w, self.series_level = None, []
        if len(cols) < 2:
            return
        if self.time_col is not None:
            t = df[self.time_col]
            if t.nunique() < 0.95 * len(t):
                base = df.assign(__t=t).groupby("__t", sort=True)[cols].mean()
                tt = base.index.to_numpy()
                base = base.reset_index(drop=True)
                self.notes.append("dates repeat: lead-lag uses the daily mean of each numeric column (sums would mix in how many rows a day has)")
            else:
                base, tt = df[cols].reset_index(drop=True), t.to_numpy()
        else:
            base, tt = df[cols].reset_index(drop=True), None
        out = {}
        for c in cols:
            v = base[c].to_numpy(float)
            pl = self.prof[c].price_like and np.nanmin(v) > 0
            if pl:
                with np.errstate(divide="ignore", invalid="ignore"):
                    out[c] = np.concatenate([[np.nan], np.diff(np.log(v))])
            elif _lag1(v) >= LEVEL_LAG1:
                out[c] = np.concatenate([[np.nan], np.diff(v)])     # a level that wanders: use its changes
            else:
                # already stationary (daily sales, returns, counts): differencing it again would
                # manufacture a lag-1 cross-correlation of -corr/2 between any two correlated columns
                out[c] = v.copy()
                self.series_level.append(c)
            self.series_price[c] = bool(pl)
        self.series = pd.DataFrame(out)
        self.series_time = tt
        if tt is not None:
            tts = pd.Series(pd.to_datetime(tt))
            self.series_feat = {"weekday": tts.dt.day_of_week.to_numpy(), "month": tts.dt.month.to_numpy()}

    def _prepare_cut(self, P):
        n = self.n
        mc = int(round(n * (1 - P.holdout_frac)))
        if self.time_col is not None and n > 10:
            t = self.df[self.time_col].to_numpy()
            ct = t[min(mc, n - 1)]
            pos = int(np.searchsorted(t, ct, side="left"))
            if 0 < pos < n:
                mc = pos
        sc = None
        if self.series is not None:
            if self.series_time is not None:
                ct = self.df[self.time_col].to_numpy()[min(mc, n - 1)]
                sc = int(np.searchsorted(self.series_time, ct, side="left"))
            else:
                sc = int(round(len(self.series) * (1 - P.holdout_frac)))
            self.series_w = prewhiten(self.series, sc)
        self.cut = (mc, sc)

    # -------- scrambled copy for the shuffled-data control
    def scramble(self, rng, P) -> "Table":
        df = self.df.copy()
        for c in self.user_cols():
            if c == self.time_col:
                continue
            df[c] = df[c].to_numpy()[rng.permutation(len(df))]
        t = Table(self.name, df, self.prof, self.time_col, [], [], 0, list(self.notes), scrambled=True)
        t.panel_key, t.panel_codes = self.panel_key, self.panel_codes
        t.sorted_by, t.period_cols = self.sorted_by, list(self.period_cols)
        t.prepare(P)
        return t


def build_table(name: str, raw: pd.DataFrame, P) -> Table:
    notes = list(raw.attrs.get("notes", []))
    df = clean_frame(raw, notes)
    df["__row"] = np.arange(1, len(df) + 1)
    prof = profile_columns(df.drop(columns="__row"))
    tc = pick_time_col(df, prof)
    df["__ooo"] = False
    if tc is not None:
        if df[tc].isna().any():
            notes.append(f"{int(df[tc].isna().sum())} rows without a {tc} were left out of the analysis")
            df = df[df[tc].notna()].reset_index(drop=True)
        t = df[tc]
        if len(t) > 2 and t.iloc[0] > t.iloc[-1]:
            df = df.iloc[::-1].reset_index(drop=True)
            notes.append("file is newest-first; rows were put in time order")
            t = df[tc]
        prevmax = t.cummax().shift(1)
        df["__ooo"] = (t < prevmax).to_numpy()
        df = df.sort_values(tc, kind="mergesort").reset_index(drop=True)
    tab = Table(name, df, prof, tc, notes=notes)
    if tc is None:
        sb = sorted_by(df, prof)
        if sb is not None:
            tab.sorted_by = sb
            notes.append(f"no date column and the rows are sorted by {sb}: row order is not time order, so level "
                         "shifts and lead-lag were not searched; the first 60% / last 40% split is a split by "
                         f"{sb}, not by time")
    else:
        tab.period_cols = period_aggregates(df, prof, tc)
        for c in tab.period_cols:
            notes.append(f"{c} has one value per calendar month, repeated on every row of the month (a monthly figure, "
                         "possibly computed from the whole month including later rows): it was not used as a "
                         "predictor, a target or in lead-lag")
    pk = panel_key(df, prof, tc)
    if pk is not None:
        tab.panel_key = pk
        tab.panel_codes = pd.factorize(df[pk])[0]
        notes.append(f"long format: one row per {pk} and {tc}; how persistent values are is measured along each {pk}'s own dates")
    nums = [c for c, p in prof.items() if p.kind == "numeric"][:40]
    if len(df) >= 30 and len(nums) >= 2:
        cand, tried = scan_relations(df, nums)
        tab.rel_candidates, tab.rel_tried = cand, tried
        tab.relations = [r for r in cand if r["rate"] >= 0.999999]
    tab.monotone = monotone_pairs(df, nums)
    tab.prepare(P)
    return tab


def sorted_by(df, prof, share: float = 0.98) -> str | None:
    """A non-date column the file is sorted by (numeric, or text in alphabetical order), or None."""
    for c, p in prof.items():
        if p.kind in ("constant", "date") or p.n_unique < 3:
            continue
        s = df[c].dropna()
        if len(s) < 30:
            continue
        if p.kind in ("numeric", "identifier") and pd.api.types.is_numeric_dtype(s):
            d = np.diff(s.to_numpy(float))
            up, down = (d >= 0).mean(), (d <= 0).mean()
            if p.kind == "identifier" and up >= share:
                continue                                  # increasing row ids: the file's own order, no harm
        else:
            v = s.astype(str).to_numpy()
            up, down = (v[1:] >= v[:-1]).mean(), (v[1:] <= v[:-1]).mean()
        if max(up, down) >= share:
            return c
    return None


def period_aggregates(df, prof, tc) -> list[str]:
    """Numeric columns that are constant within each calendar month (a monthly total or count repeated on rows)."""
    mon = df[tc].dt.to_period("M")
    nm = mon.nunique()
    if nm < 3 or len(df) < 3 * nm:
        return []
    out = []
    for c, p in prof.items():
        if p.kind != "numeric":
            continue
        g = df.groupby(mon)[c].nunique(dropna=True)
        if (g <= 1).mean() >= 0.95 and df[c].nunique() > 1:
            out.append(c)
    return out


def panel_key(df, prof, tc) -> str | None:
    """The entity column of a long-format panel: dates repeat, and (date, entity) is (almost) unique."""
    if tc is None or len(df) < 30 or df[tc].nunique() >= 0.95 * len(df):
        return None
    best = None
    for c, p in prof.items():
        if p.kind not in ("categorical", "identifier") or not (2 <= p.n_unique <= 0.5 * len(df)):
            continue
        if df.duplicated([tc, c]).mean() < 0.05 and (best is None or p.n_unique > prof[best].n_unique):
            best = c
    return best


def monotone_pairs(df, cols, thresh: float = 0.999):
    """Pairs of numeric columns where one is (nearly) a monotone function of the other."""
    from scipy.stats import rankdata
    if len(df) < 30 or len(cols) < 2:
        return []
    R = np.column_stack([rankdata(np.nan_to_num(df[c].to_numpy(float), nan=np.nanmedian(df[c].to_numpy(float)))) for c in cols])
    C = np.corrcoef(R, rowvar=False)
    return [(cols[i], cols[j]) for i in range(len(cols)) for j in range(i + 1, len(cols)) if abs(C[i, j]) >= thresh]


def long_to_wide(tab: Table, P) -> Table | None:
    """Daily prices in long form (date, symbol, price) become a wide table, one column per symbol."""
    if tab.time_col is None:
        return None
    cats = [c for c in tab.cat_cols() if 2 <= tab.prof[c].n_unique <= 60 and tab.prof[c].dtype == "string"]
    prices = [c for c, p in tab.prof.items() if p.kind == "numeric" and PRICE_HINT.search(c)]
    if len(cats) != 1 or len(prices) < 1:
        return None
    sym, px = cats[0], prices[0]
    d = tab.df
    if d.duplicated([tab.time_col, sym]).mean() > 0.05:
        return None
    w = d.pivot_table(index=tab.time_col, columns=sym, values=px, aggfunc="first")
    w = w.dropna(thresh=int(0.9 * w.shape[1])).ffill().dropna()
    if len(w) < 60 or w.shape[1] < 2:
        return None
    w.columns = [f"{px}[{c}]" for c in w.columns]
    return build_table(f"{tab.name}::wide({px} by {sym})", w.reset_index(), P)


def load_tables(path: str | Path, P, skipped: list | None = None) -> list[Table]:
    """Every table in a file or folder.  A file that cannot be read is skipped with its reason in
    `skipped` (one unreadable file must not stop the run on the others)."""
    out = []
    skipped = [] if skipped is None else skipped
    for f in list_files(Path(path)):
        try:
            loaded = load_file(f)
        except Exception as e:   # noqa: BLE001  (any unreadable file: say so, carry on)
            skipped.append((str(f), f"{type(e).__name__}: {str(e)[:200]}"))
            continue
        if not loaded:
            skipped.append((str(f), "not a table (empty, or no consistent columns)"))
        for name, raw in loaded:
            if len(raw) < 30:
                skipped.append((f"{f} ({name})", f"only {len(raw)} rows; at least 30 are needed"))
                continue
            try:
                tab = build_table(name, raw, P)
                w = long_to_wide(tab, P)
            except Exception as e:   # noqa: BLE001
                skipped.append((f"{f} ({name})", f"could not be prepared: {type(e).__name__}: {str(e)[:200]}"))
                continue
            out.append(tab)
            if w is not None:
                out.append(w)
    return out
