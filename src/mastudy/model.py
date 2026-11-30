"""Monthly feature panel and a leave-one-country-out, walk-forward logistic model.

Timing for month k (decision day d = first trading day of the month):
- features are read at the close of day d-1;
- the position is taken at the close of day d and held to the close of the next month's first day;
- the target is whether that holding-period return beats cash over the same days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from .contrib import growth_index, month_starts
from .signals import sma

FEATURES = ("spread_50_200", "price_vs_200", "unemployment_gap", "yield_curve")


def monthly_rows(country: str, dates: pd.DatetimeIndex, close: np.ndarray, rf_daily: np.ndarray,
                 ur_gap_daily: np.ndarray, curve_daily: np.ndarray) -> pd.DataFrame:
    """One row per month with features at the previous close and the following month's returns."""
    c = np.asarray(close, float)
    s50, s200 = sma(c, 50), sma(c, 200)
    G = growth_index(rf_daily)
    ms = month_starts(dates)
    rows = []
    for k in range(len(ms) - 1):
        d, nxt = ms[k], ms[k + 1]
        if d == 0:
            continue
        p = d - 1
        rows.append(dict(
            country=country, month=dates[d].to_period("M").to_timestamp(), year=dates[d].year,
            spread_50_200=s50[p] / s200[p] - 1, price_vs_200=c[p] / s200[p] - 1,
            unemployment_gap=ur_gap_daily[p], yield_curve=curve_daily[p],
            ret=c[nxt] / c[d] - 1, cash=G[nxt] / G[d] - 1))
    df = pd.DataFrame(rows)
    df["beat_cash"] = (df.ret > df.cash).astype(int)
    return df


def training_mask(df: pd.DataFrame, test_country: str, year: int) -> np.ndarray:
    """Rows usable when deciding for `test_country` during `year`: other countries only, and only
    months whose outcome was known before the year started (so the prior December is excluded)."""
    cutoff = pd.Timestamp(year=year - 1, month=12, day=1)
    return ((df.country != test_country) & (df.month < cutoff)).to_numpy()


def walk_forward_loco(df: pd.DataFrame, first_year: int, last_year: int, C: float = 1.0,
                      features=FEATURES) -> pd.DataFrame:
    """Add `p` (predicted probability of beating cash) for every country-month from `first_year`,
    retraining each year on the other countries' earlier data. Rows with missing features get NaN."""
    df = df.copy()
    df["p"] = np.nan
    coefs = []
    X_all = df[list(features)].to_numpy(float)
    ok_all = ~np.isnan(X_all).any(1)
    for country in df.country.unique():
        for year in range(first_year, last_year + 1):
            test = ((df.country == country) & (df.year == year)).to_numpy() & ok_all
            if not test.any():
                continue
            tr = training_mask(df, country, year) & ok_all
            X, y = X_all[tr], df.beat_cash.to_numpy()[tr]
            mu, sd = X.mean(0), X.std(0)
            sd[sd == 0] = 1
            m = LogisticRegression(C=C, max_iter=1000).fit((X - mu) / sd, y)
            df.loc[test, "p"] = m.predict_proba((X_all[test] - mu) / sd)[:, 1]
            coefs.append(dict(country=country, year=year, n_train=int(tr.sum()), **dict(zip(features, m.coef_[0]))))
    df.attrs["coefs"] = pd.DataFrame(coefs)
    return df
