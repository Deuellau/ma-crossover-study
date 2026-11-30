"""Macro inputs aligned to trading days without look-ahead, and the growth-trend timing rule."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .signals import sma


def available_daily(monthly: pd.Series, dates: pd.DatetimeIndex, release_day: int = 10,
                    extra_months: int = 0) -> np.ndarray:
    """Latest monthly value known at each trading day.

    The value for month m (indexed by its first day) becomes usable on `release_day` of month
    m + 1 + extra_months. Days before the first release get NaN.
    """
    avail = monthly.index + pd.DateOffset(months=1 + extra_months) + pd.DateOffset(days=release_day - 1)
    s = pd.Series(monthly.to_numpy(float), index=avail).sort_index()
    return s.reindex(dates, method="ffill").to_numpy()


def unemployment_rising(monthly_ur: pd.Series, window: int = 12) -> pd.Series:
    """True for months where the unemployment rate is above its trailing `window`-month average
    (the average includes the current month)."""
    return monthly_ur > monthly_ur.rolling(window).mean()


def growth_trend_state(close: np.ndarray, ur_rising_daily: np.ndarray, start: int) -> np.ndarray:
    """State after each close: 0 (out) when price < 200-day SMA and unemployment is rising, else 1.
    Before `start` the state is 0. Unknown macro data counts as 'not rising'."""
    c = np.asarray(close, float)
    below = c < sma(c, 200)
    rising = np.nan_to_num(np.asarray(ur_rising_daily, float), nan=0.0) > 0.5
    st = np.where(below & rising, 0, 1).astype(np.int8)
    st[:start] = 0
    return st


def circular_shifts(pos: np.ndarray, lo: int, rng: np.random.Generator, n: int, min_shift: int = 252) -> np.ndarray:
    """Random-timing control: the position path from `lo` onward rotated by random offsets
    (at least `min_shift` days), keeping time out of the market and the length of each exit."""
    seg = pos[lo:]
    L = len(seg)
    shifts = rng.integers(min_shift, L - min_shift, n)
    out = np.tile(pos, (n, 1)).astype(float)
    for i, k in enumerate(shifts):
        out[i, lo:] = np.roll(seg, k)
    return out
