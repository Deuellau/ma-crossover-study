"""Moving averages, crossover state and executed positions.

All functions take arrays shaped (..., T), with time on the last axis.
"""
from __future__ import annotations

import numpy as np
from scipy.signal import lfilter

KINDS = ("SMA", "EMA")
TIE_TOL = 1e-10  # relative tolerance: short must exceed long by more than this to count as "above"
EXECUTION_DELAY = 2  # signal at close t, fill at close t+1, so the position earns day t+2 onward


def _as_2d(x: np.ndarray) -> tuple[np.ndarray, bool]:
    x = np.asarray(x, dtype=float)
    return (x[None, :], True) if x.ndim == 1 else (x, False)


def sma(close: np.ndarray, window: int, exact: bool | None = None) -> np.ndarray:
    """Simple moving average; NaN until `window` observations exist.

    `exact=True` sums each window directly (no running-sum rounding), which matters for
    near-tie crossovers. It defaults to True for a single series and False for batches
    of simulations, where the cumulative-sum shortcut is much faster.
    """
    c, squeeze = _as_2d(close)
    if exact is None:
        exact = c.shape[0] == 1
    out = np.full_like(c, np.nan)
    if c.shape[1] >= window:
        if exact:
            out[:, window - 1:] = np.lib.stride_tricks.sliding_window_view(c, window, axis=1).sum(-1) / window
        else:
            cs = np.cumsum(c, axis=1)
            out[:, window - 1] = cs[:, window - 1] / window
            out[:, window:] = (cs[:, window:] - cs[:, :-window]) / window
    return out[0] if squeeze else out


def ema(close: np.ndarray, window: int) -> np.ndarray:
    """Exponential moving average, alpha = 2/(window+1), seeded with the first close (adjust=False)."""
    c, squeeze = _as_2d(close)
    a = 2 / (window + 1)
    zi = (1 - a) * c[:, :1]
    out = lfilter([a], [1, -(1 - a)], c, axis=1, zi=zi)[0]
    return out[0] if squeeze else out


def moving_average(close: np.ndarray, kind: str, window: int) -> np.ndarray:
    if kind == "SMA":
        return sma(close, window)
    if kind == "EMA":
        return ema(close, window)
    raise ValueError(f"Unknown MA kind: {kind}")


def warmup(kind: str, window: int) -> int:
    """Days of history before an MA is considered usable."""
    return window if kind == "SMA" else 3 * window


def crossover_state(short: np.ndarray, long_: np.ndarray, start: int) -> np.ndarray:
    """Long (1) / flat (0) state after each close.

    - "Above" requires short > long by more than a relative tolerance, so exact ties are "not above".
    - Before `start` the state is 0.
    - From `start`, the state stays 0 until the first crossover (in either direction);
      afterwards it equals the above/below flag.
    """
    s, squeeze = _as_2d(short)
    l, _ = _as_2d(long_)
    above = (s - l > TIE_TOL * np.abs(l)).astype(np.int8)  # NaN compares False
    above[:, :start] = 0
    change = np.zeros_like(above, dtype=bool)
    change[:, start + 1:] = above[:, start + 1:] != above[:, start:-1]
    started = np.cumsum(change, axis=1) > 0
    out = (above * started).astype(np.int8)
    return out[0] if squeeze else out


def positions(state: np.ndarray, delay: int = EXECUTION_DELAY) -> np.ndarray:
    """Position held over each day, given the state after each close."""
    pos = np.zeros_like(state)
    pos[..., delay:] = state[..., :-delay]
    return pos
