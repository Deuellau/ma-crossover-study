"""Regime labels from time-t information, crash episodes and exit lag."""
from __future__ import annotations

import numpy as np
import pandas as pd

REGIMES = ("up/calm", "up/volatile", "down/calm", "down/volatile")


def trend_up(close: np.ndarray, lookback: int = 252) -> np.ndarray:
    """1.0 if the trailing `lookback`-day return is positive, 0.0 if not, NaN before enough history."""
    c = np.asarray(close, float)
    out = np.full(len(c), np.nan)
    out[lookback:] = (c[lookback:] / c[:-lookback] > 1).astype(float)
    return out


def vol_high(close: np.ndarray, window: int = 63, min_history: int = 252) -> np.ndarray:
    """1.0 if trailing realised vol is above its expanding median (over at least `min_history`
    vol observations), 0.0 if not, NaN before that."""
    r = pd.Series(np.log(np.asarray(close, float))).diff()
    rv = r.rolling(window).std()
    med = rv.expanding(min_periods=min_history).median()
    out = np.array((rv > med).astype(float), dtype=float)  # writable copy
    out[med.isna().to_numpy()] = np.nan
    return out


def regime_labels(close: np.ndarray) -> np.ndarray:
    """Index into REGIMES for each day, or -1 where undefined."""
    t, v = trend_up(close), vol_high(close)
    lab = np.full(len(close), -1)
    ok = ~np.isnan(t) & ~np.isnan(v)
    lab[ok] = np.where(t[ok] == 1, 0, 2) + v[ok].astype(int)
    return lab


def crash_flag(close: np.ndarray, threshold: float = 0.20) -> np.ndarray:
    c = np.asarray(close, float)
    return c < (1 - threshold) * np.maximum.accumulate(c)


def crash_episodes(close: np.ndarray, threshold: float = 0.20, start: int = 0) -> list[tuple[int, int]]:
    """(peak, trough) index pairs of drawdowns deeper than `threshold`, with peaks at or after
    `start`. An episode runs from a running peak until the price regains that peak."""
    c = np.asarray(close, float)
    eps, i, T = [], start, len(c)
    while i < T:
        peak = i
        j = i + 1
        while j < T and c[j] < c[peak]:
            j += 1
        if j > peak + 1:
            trough = peak + 1 + int(np.argmin(c[peak + 1: j]))
            if c[trough] / c[peak] - 1 <= -threshold:
                eps.append((peak, trough))
        i = j
    return eps


def exit_lag(state: np.ndarray, close: np.ndarray, peak: int, trough: int) -> float | None:
    """Drawdown from the peak at the close that triggered the first exit after the peak.
    None if the rule was already out at the peak; the trough drawdown if it never exited."""
    if state[peak] == 0:
        return None
    for t in range(peak + 1, trough + 1):
        if state[t] == 0:
            return float(close[t] / close[peak] - 1)
    return float(close[trough] / close[peak] - 1)
