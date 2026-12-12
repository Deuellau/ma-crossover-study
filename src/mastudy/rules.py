"""Additional rules tested after the registered study (exploratory, not pre-registered).

All rules return a daily 0/1 state set at each close; the study's two-day execution delay
(`signals.positions`) then fills trades at the next open. Unlike the registered crossover rules,
these take their natural state from the start date instead of waiting for a fresh crossover.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .signals import TIE_TOL, moving_average


def _above(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return (a - b > TIE_TOL * np.abs(b)).astype(np.int8)   # NaN compares False


def month_ends(dates: pd.DatetimeIndex) -> np.ndarray:
    """Indices of the last trading day of each calendar month."""
    m = pd.DatetimeIndex(dates).to_period("M")
    return np.where(np.r_[m[1:] != m[:-1], True])[0]


def price_vs_ma_state(close: np.ndarray, window: int, start: int, kind: str = "SMA") -> np.ndarray:
    """1 while the close is above its moving average, from `start` on; 0 before."""
    c = np.asarray(close, float)
    st = _above(c, moving_average(c, kind, window))
    st[:start] = 0
    return st


def monthly_price_vs_ma_state(close: np.ndarray, dates: pd.DatetimeIndex, window: int, start: int,
                              kind: str = "SMA") -> np.ndarray:
    """Checked only at each month's last close: 1 if the close is above its moving average then.
    The state holds until the next month-end, so trades happen on the first day of the next month."""
    c = np.asarray(close, float)
    daily = _above(c, moving_average(c, kind, window))
    me = month_ends(dates)
    me = me[me >= start]
    st = np.zeros(len(c), np.int8)
    owner = np.searchsorted(me, np.arange(len(c)), side="right") - 1   # last month-end on or before t
    ok = owner >= 0
    st[ok] = daily[me[owner[ok]]]
    return st


def crossover_state_natural(close: np.ndarray, short: int, long: int, start: int,
                            kind: str = "SMA") -> np.ndarray:
    """1 while the short moving average is above the long one, from `start` on (no wait for a
    fresh crossover)."""
    c = np.asarray(close, float)
    st = _above(moving_average(c, kind, short), moving_average(c, kind, long))
    st[:start] = 0
    return st
