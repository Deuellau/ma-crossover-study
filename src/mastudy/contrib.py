"""Monthly-contribution plans: plain dollar-cost averaging versus keeping a cash reserve
that is deployed when a downtrend signal is on.

Conventions
- One contribution per month, on the first trading day of the month, bought at that day's close.
- Signals are read from the previous day's close (no look-ahead).
- The cash reserve earns the daily T-bill rate between contribution dates.
- No costs or taxes (identical for all plans, which all buy monthly).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .signals import sma


def month_starts(dates: pd.DatetimeIndex) -> np.ndarray:
    """Index of the first trading day of each month."""
    m = dates.to_period("M")
    return np.where(np.r_[True, m[1:] != m[:-1]])[0]


def downtrend_signals(close: np.ndarray) -> dict[str, np.ndarray]:
    """Boolean 'downtrend' flags at each close, by four definitions."""
    c = np.asarray(close, float)
    s50, s200 = sma(c, 50), sma(c, 200)
    dd = c / np.maximum.accumulate(c) - 1
    return {
        "Price below 200-day SMA": c < s200,
        "SMA 50 below SMA 200": s50 < s200,
        "10% below peak": dd <= -0.10,
        "20% below peak": dd <= -0.20,
    }


def growth_index(rf: np.ndarray) -> np.ndarray:
    """Cumulative growth of $1 in cash; value at day j of $1 deposited at day i = G[j] / G[i]."""
    return np.cumprod(1 + np.asarray(rf, float))


def simulate_plan(close: np.ndarray, G: np.ndarray, days: np.ndarray, end: int, monthly: float,
                  reserve_share: float, deploy: np.ndarray, spread: int = 1) -> dict:
    """Simulate one plan over contribution days `days`, valued at day `end`.

    Each month `monthly` is contributed. When `deploy[k]` is False, (1 - reserve_share) of it
    buys the asset and the rest goes to cash. When True, the whole contribution buys the asset
    and 1/`spread` of the reserve balance at that point is also invested (spread = 1: all of it).
    `deploy` may be 2-D (draws, months) to simulate many deployment schedules at once.
    """
    deploy = np.atleast_2d(deploy)
    n = deploy.shape[0]
    shares = np.zeros(n)
    cash = np.zeros(n)
    tranche = np.zeros(n)
    prev = days[0]
    for k, d in enumerate(days):
        cash *= G[d] / G[prev]
        prev = d
        on = deploy[:, k]
        buy = np.where(on, monthly, monthly * (1 - reserve_share))
        cash += np.where(on, 0.0, monthly * reserve_share)
        # spread > 1: fix the tranche size when a deployment run starts, then draw it monthly
        start = on & ~deploy[:, k - 1] if k > 0 else on  # first month of a deployment run
        tranche = np.where(start, cash / spread, tranche)
        take = np.where(on, np.minimum(cash, tranche if spread > 1 else cash), 0.0)
        cash -= take
        shares += (buy + take) / close[d]
    cash *= G[end] / G[prev]
    wealth = shares * close[end] + cash
    return dict(wealth=wealth, final_cash=cash, contributed=monthly * len(days))
