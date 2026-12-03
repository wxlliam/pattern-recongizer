"""Adversarial table families for areas/tabular.

Every family returns {file name: DataFrame} built from structure-free or mechanically-explained
randomness (plus, where stated, genuine structure that the tool is allowed to report), and a
predicate `allowed(candidate)` saying which surviving patterns are real.  Anything else that
survives as a pattern is a false survivor.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _d(n, start="2019-01-02", freq="B"):
    return pd.date_range(start, periods=n, freq=freq)


# ------------------------------------------------------------------ 1. markets

def garch_paths(r, n, k, common=0.6, nu=None):
    """k assets, GARCH(1,1) volatility shared, t or normal shocks, one common factor."""
    om, a, b = 2e-6, 0.09, 0.9
    h = np.full(n, om / (1 - a - b))
    z = r.standard_t(nu, (n, k + 1)) / np.sqrt(nu / (nu - 2)) if nu else r.standard_normal((n, k + 1))
    ret = np.zeros((n, k))
    prev = 0.0
    for t in range(n):
        if t:
            h[t] = om + a * prev ** 2 + b * h[t - 1]
        s = np.sqrt(h[t])
        f = z[t, 0]
        e = np.sqrt(common) * f + np.sqrt(1 - common) * z[t, 1:]
        ret[t] = s * e
        prev = ret[t].mean()
    return ret


def markets_garch(seed):
    r = np.random.default_rng(seed)
    n, k = 1200, 6
    ret = garch_paths(r, n, k, nu=5)
    df = pd.DataFrame({"Date": _d(n).strftime("%Y-%m-%d")})
    for j in range(k):
        df[f"close_{'ABCDEF'[j]}"] = (100 * np.exp(np.cumsum(ret[:, j]))).round(2)
    df["volume_A"] = (np.exp(13 + 0.4 * r.standard_normal(n)) * (1 + 50 * np.abs(ret[:, 0]))).round(0)
    return {"prices.csv": df}


def markets_t3_jumps(seed):
    r = np.random.default_rng(seed)
    n, k = 1500, 5
    f = r.standard_t(3, n) * 0.008
    out = {"date": _d(n)}
    for j in range(k):
        e = 0.6 * f + 0.8 * r.standard_t(3, n) * 0.008
        jumps = (r.random(n) < 0.01) * r.normal(0, 0.06, n)
        out[f"px_{j}"] = (50 * np.exp(np.cumsum(e + jumps))).round(3)
    return {"t3.csv": pd.DataFrame(out)}


def markets_returns(seed):
    """Daily returns exported directly (not prices): correlated through one factor, nothing lead-lag."""
    r = np.random.default_rng(seed)
    n, k = 1000, 5
    ret = garch_paths(r, n, k, common=0.6, nu=4)
    df = pd.DataFrame({"date": _d(n)})
    for j in range(k):
        df[f"ret_{'VWXYZ'[j]}"] = ret[:, j].round(5)
    return {"returns.csv": df}


def markets_stale(seed):
    """Asset B is a stale (one-day-late) print of A plus noise: real but trivial lead-lag."""
    r = np.random.default_rng(seed)
    n = 1000
    ra = 0.01 * r.standard_normal(n)
    pa = 100 * np.exp(np.cumsum(ra))
    pb = np.concatenate([[pa[0]], pa[:-1]]) * np.exp(0.002 * r.standard_normal(n))
    pc = 80 * np.exp(np.cumsum(0.6 * ra + 0.008 * r.standard_normal(n)))   # contemporaneous only
    return {"stale.csv": pd.DataFrame({"date": _d(n), "price_A": pa.round(2), "price_B_stale": pb.round(2),
                                        "price_C": pc.round(2)})}


def allowed_stale(c):
    # A -> B_stale at lag 1 is real (a delayed copy) and C -> B_stale at lag 1 too (C is correlated with A)
    return c.family == "lead-lag" and "price_B_stale" == c.columns[1]


# ------------------------------------------------------------------ 2. bank

MERCH = ["Tesco", "Amazon", "Shell", "Uber", "Starbucks", "Netflix", "Boots", "Lidl", "Costa", "Apple",
         "Spotify", "Deliveroo", "TfL", "Argos", "Greggs", "Waitrose", "Zara", "IKEA", "eBay", "PayPal"]


def bank(seed, n_rows=None):
    r = np.random.default_rng(seed)
    n = n_rows or int(r.choice([400, 2000, 8000, 20000]))
    days = 730
    start = pd.Timestamp("2022-01-01")
    t = np.sort(r.random(n)) * days * 86400
    ts = start + pd.to_timedelta(t, unit="s")
    w = 1.0 / np.arange(1, len(MERCH) + 1) ** 1.1
    m = r.choice(MERCH, n, p=w / w.sum())
    amt = -np.exp(r.normal(3.0, 1.0, n))
    refund = r.random(n) < 0.03
    amt[refund] *= -1
    rows = pd.DataFrame({"Transaction Date": ts, "Merchant": m, "Amount": amt.round(2),
                         "Category": np.where(np.isin(m, ["Tesco", "Lidl", "Waitrose"]), "Groceries",
                                              np.where(np.isin(m, ["Uber", "TfL", "Shell"]), "Transport", "Shopping"))})
    months = pd.date_range(start, periods=24, freq="MS")
    sal = pd.DataFrame({"Transaction Date": months + pd.Timedelta(days=24, hours=6), "Merchant": "ACME LTD SALARY",
                        "Amount": 3200.00, "Category": "Income"})
    rent = pd.DataFrame({"Transaction Date": months + pd.Timedelta(hours=7), "Merchant": "Landlord",
                         "Amount": -1250.00, "Category": "Housing"})
    df = pd.concat([rows, sal, rent]).sort_values("Transaction Date", kind="mergesort").reset_index(drop=True)
    df["Balance"] = (1500 + df["Amount"].cumsum()).round(2)
    df["Transaction Date"] = df["Transaction Date"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df.insert(0, "Transaction ID", np.arange(100000, 100000 + len(df)))
    if r.random() < 0.5:   # newest-first, as most banks export
        df = df.iloc[::-1]
    return {"statement.csv": df}


def allowed_bank(c):
    s = c.statement
    if "SALARY" in s or "Landlord" in s or "Income" in s or "Housing" in s:
        return True
    if c.family == "calendar" and ("last two days" in s or "Amount" in c.columns[0]):
        return True     # month-end / month-start pay and rent show up in Amount: genuine calendar structure
    return False


# ------------------------------------------------------------------ 3. business

def sales(seed):
    """Order lines: growth, seasonality, drifting product mix, customers of very different sizes,
    a list-price change, missing values, a double-exported chunk, rounded and converted columns."""
    r = np.random.default_rng(seed)
    n = int(r.choice([1500, 4000, 9000]))
    t = np.sort(r.random(n)) * 1095
    date = pd.Timestamp("2021-01-01") + pd.to_timedelta(t.astype(int), unit="D")
    frac = t / 1095
    # product mix drifts from mostly A to mostly C; products are otherwise identical
    pB = 0.2 + 0.0 * frac
    pC = 0.1 + 0.6 * frac
    u = r.random(n)
    prod = np.where(u < pC, "Widget C", np.where(u < pC + pB, "Widget B", "Widget A"))
    cust_size = np.exp(r.normal(0, 1.2, 40))
    cust = r.choice(40, n, p=cust_size / cust_size.sum())
    qty = np.maximum(1, r.poisson(1 + 3 * cust_size[cust] / cust_size.max() * 5))
    season = 1 + 0.25 * np.sin(2 * np.pi * (date.month.to_numpy() - 3) / 12)
    list_price = np.where(date >= pd.Timestamp("2022-07-01"), 11.5, 10.0) * (1 + 0.15 * frac)   # inflation
    unit = list_price * np.exp(0.05 * r.standard_normal(n))
    revenue = qty * unit * season
    df = pd.DataFrame({"order_no": 50000 + np.cumsum(r.integers(0, 3, n)), "order_date": date.strftime("%d/%m/%Y"),
                       "customer": [f"CUST{c:03d}" for c in cust], "product": prod, "qty": qty,
                       "unit_price": unit.round(2), "revenue_gbp": revenue.round(2)})
    df["revenue_usd"] = (df["revenue_gbp"] * 1.27).round(2)
    df["revenue_k"] = (df["revenue_gbp"] / 1000).round(1)
    miss = r.random(n) < 0.03
    df.loc[miss, "unit_price"] = np.nan
    lo = int(0.3 * n)
    dup = df.iloc[lo:lo + int(0.05 * n)]
    df = pd.concat([df.iloc[:lo + int(0.05 * n)], dup, df.iloc[lo + int(0.05 * n):]]).reset_index(drop=True)
    return {"orders.csv": df}


def allowed_sales(c):
    cols = c.columns
    s = c.statement
    if c.family == "segment" and "customer" in cols:
        return True                         # customers differ in size: real
    if "unit_price" in cols and c.family == "regime":
        return True                         # the list-price change: real
    if c.family == "calendar" and any(x in cols for x in ("revenue_gbp", "revenue_usd", "revenue_k")):
        return True                         # genuine seasonality
    if c.family == "threshold" and set(cols) <= {"qty", "revenue_gbp", "revenue_usd", "revenue_k", "unit_price"}:
        return True                         # revenue = qty x price: real (if mechanical)
    return False


def kpi_daily(seed):
    """Daily KPIs: visits and orders contemporaneously correlated, stationary, no lead-lag at all."""
    r = np.random.default_rng(seed)
    n = 900
    common = r.standard_normal(n)
    visits = 1000 + 120 * (0.8 * common + 0.6 * r.standard_normal(n))
    orders = 40 + 6 * (0.8 * common + 0.6 * r.standard_normal(n))
    aov = 55 + 5 * r.standard_normal(n)
    return {"kpi.csv": pd.DataFrame({"day": pd.date_range("2022-01-01", periods=n).strftime("%Y-%m-%d"),
                                     "visits": visits.round(0), "orders": orders.round(0),
                                     "avg_order_value": aov.round(2), "conversion_pct": (100 * orders / visits).round(3)})}


def growth(seed):
    """Daily revenue with exponential growth and nothing else (no seasonality, no weekday effect)."""
    r = np.random.default_rng(seed)
    n = int(r.integers(700, 1500))
    g = r.uniform(0.3, 1.2) / 365
    rev = 1000 * np.exp(g * np.arange(n) + 0.3 * r.standard_normal(n))
    return {"growth.csv": pd.DataFrame({"date": pd.date_range("2020-03-01", periods=n).strftime("%Y-%m-%d"),
                                        "revenue": rev.round(2), "orders": r.poisson(rev / 50),
                                        "returns": r.poisson(3, n)})}


def ramp(seed):
    """A business launch: logistic ramp of daily orders, then a plateau; no calendar effect."""
    r = np.random.default_rng(seed)
    n = 1100
    t = np.arange(n)
    level = 200 / (1 + np.exp(-(t - r.uniform(150, 400)) / 60))
    orders = r.poisson(level + 5)
    return {"ramp.csv": pd.DataFrame({"date": pd.date_range("2021-01-01", periods=n).strftime("%Y-%m-%d"),
                                      "orders": orders, "basket": np.exp(r.normal(3.5, 0.4, n)).round(2),
                                      "staff": r.integers(3, 9, n)})}


# ------------------------------------------------------------------ 4. structural traps

def sorted_by_amount(seed):
    r = np.random.default_rng(seed)
    n = 1500
    amt = np.exp(r.normal(4, 1, n))
    df = pd.DataFrame({"amount": amt.round(2), "fee": (0.02 * amt + r.exponential(1, n)).round(2),
                       "items": r.integers(1, 9, n), "score": r.standard_normal(n).round(3),
                       "region": r.choice(["N", "S", "E", "W"], n)})
    return {"sorted.csv": df.sort_values("amount").reset_index(drop=True)}


def allowed_sorted(c):
    return set(c.columns) <= {"amount", "fee"} and c.family == "threshold"


def no_date(seed):
    r = np.random.default_rng(seed)
    n = 1200
    return {"nodate.csv": pd.DataFrame({"customer_ref": [f"C{x:05d}" for x in r.permutation(n)],
                                        "spend": np.exp(r.normal(3, 1, n)).round(2), "visits": r.poisson(4, n),
                                        "tenure_m": r.integers(1, 60, n), "segment": r.choice(list("ABC"), n),
                                        "nps": r.integers(0, 11, n)})}


def double_export(seed):
    """No date column; the whole export appended twice (a classic double download)."""
    df = no_date(seed)["nodate.csv"]
    df["region"] = np.random.default_rng(seed + 1).choice(["N", "S", "E", "W"], len(df))
    return {"double.csv": pd.concat([df, df.sample(frac=1.0, random_state=seed)]).reset_index(drop=True)}


def daymonth(seed):
    """Dates written dd/mm/yyyy with no day > 12 in the first rows; a pure random walk balance."""
    r = np.random.default_rng(seed)
    n = 800
    d = pd.date_range("2022-01-01", periods=n, freq="D")
    x = 1000 + np.cumsum(r.standard_normal(n) * 20)
    return {"dm.csv": pd.DataFrame({"date": d.strftime("%d/%m/%Y"), "balance": x.round(2),
                                    "spend": np.exp(r.normal(3, 0.7, n)).round(2),
                                    "n_tx": r.poisson(5, n)})}


def regime_boundary(seed):
    r = np.random.default_rng(seed)
    n = 1000
    y = r.standard_normal(n)
    cut = int(0.6 * n)
    y[cut:] += 1.5                               # shift exactly at the boundary
    z = r.standard_normal(n)
    z[int(0.3 * n):int(0.55 * n)] += 1.5          # a temporary shift in discovery only
    return {"reg.csv": pd.DataFrame({"date": _d(n), "y": y, "z": z, "w": r.standard_normal(n)})}


def allowed_regime(c):
    return False


def panel_long(seed):
    r = np.random.default_rng(seed)
    n, k = 900, 8
    d = _d(n)
    rows = []
    for j in range(k):
        px = 100 * np.exp(np.cumsum(0.015 * r.standard_normal(n)))
        vol = np.exp(12 + 0.5 * r.standard_normal(n))
        rows.append(pd.DataFrame({"date": d, "ticker": f"TK{j}", "close": px.round(2), "volume": vol.round(0)}))
    df = pd.concat(rows).sort_values(["date", "ticker"]).reset_index(drop=True)
    return {"panel.csv": df}


def tiny(seed):
    r = np.random.default_rng(seed)
    n = int(r.choice([50, 80, 120, 200]))
    return {"tiny.csv": pd.DataFrame({"date": pd.date_range("2023-01-01", periods=n, freq="W"),
                                      "sales": np.exp(r.normal(7, 0.5, n)).round(2),
                                      "cost": np.exp(r.normal(6, 0.5, n)).round(2),
                                      "store": r.choice(["X", "Y"], n),
                                      "staff": r.integers(2, 9, n)})}


def wide(seed):
    r = np.random.default_rng(seed)
    n = 700
    d = {"date": pd.date_range("2021-01-01", periods=n).strftime("%Y-%m-%d")}
    for j in range(290):
        if j % 4 == 0:
            d[f"m{j}"] = np.exp(r.normal(2, 1, n)).round(2)
        elif j % 4 == 1:
            d[f"m{j}"] = (100 + np.cumsum(r.standard_normal(n))).round(2)
        elif j % 4 == 2:
            d[f"m{j}"] = r.poisson(3, n)
        else:
            d[f"m{j}"] = r.standard_t(3, n).round(3)
    for j in range(10):
        d[f"c{j}"] = r.choice(list("ABCD"), n)
    return {"wide.csv": pd.DataFrame(d)}


# ------------------------------------------------------------------ 5. leakage

def leakage(seed):
    r = np.random.default_rng(seed)
    n = 3000
    t = np.sort(r.random(n)) * 900
    date = pd.Timestamp("2022-01-01") + pd.to_timedelta(t, unit="D")
    amt = np.exp(r.normal(4, 0.8, n)).round(2)
    df = pd.DataFrame({"date": date.strftime("%Y-%m-%d"), "amount": amt, "channel": r.choice(["web", "shop"], n)})
    mkey = date.to_period("M")
    df["month_total"] = df.groupby(mkey)["amount"].transform("sum").round(2)
    df["month_count"] = df.groupby(mkey)["amount"].transform("count")
    df["cum_to_date"] = df["amount"].cumsum().round(2)
    df["ytd"] = df.groupby(date.year)["amount"].cumsum().round(2)
    df["mtd"] = df.groupby(mkey)["amount"].cumsum().round(2)
    df["share_of_month"] = (df["amount"] / df["month_total"]).round(5)
    return {"leak.csv": df}


def none_allowed(c):
    return False


def same_day_allowed(c):
    """Columns that really move together on the same row: a same-row comparison is real; a lead is not."""
    return c.family in ("threshold", "segment")


FAMILIES = {
    "garch": (markets_garch, none_allowed),
    "t3_jumps": (markets_t3_jumps, none_allowed),
    "returns": (markets_returns, same_day_allowed),
    "stale": (markets_stale, allowed_stale),
    "bank": (bank, allowed_bank),
    "sales": (sales, allowed_sales),
    "kpi": (kpi_daily, same_day_allowed),
    "growth": (growth, same_day_allowed),
    "ramp": (ramp, none_allowed),
    "sorted": (sorted_by_amount, allowed_sorted),
    "nodate": (no_date, none_allowed),
    "daymonth": (daymonth, none_allowed),
    "double": (double_export, none_allowed),
    "regime": (regime_boundary, allowed_regime),
    "panel": (panel_long, none_allowed),
    "tiny": (tiny, none_allowed),
    "wide": (wide, none_allowed),
    "leakage": (leakage, same_day_allowed),
}
