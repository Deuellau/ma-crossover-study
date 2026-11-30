"""Turning positions into daily returns."""
from __future__ import annotations

import numpy as np


def daily_returns(close: np.ndarray) -> np.ndarray:
    """Simple daily returns; r[t] = close[t]/close[t-1] - 1, r[0] = 0."""
    close = np.asarray(close, dtype=float)
    r = np.zeros_like(close)
    r[..., 1:] = close[..., 1:] / close[..., :-1] - 1
    return r


def execution_returns(close: np.ndarray, open_: np.ndarray | None = None) -> np.ndarray:
    """Returns over each holding interval, matched to `signals.EXECUTION_DELAY` = 2.

    - Next-open execution (`open_` given): r[t] = open[t]/open[t-1] - 1, the interval from
      open t-1 to open t. A signal at close t-2 fills at open t-1, so position[t] = state[t-2]
      earns exactly this interval and never the overnight gap after the signal.
    - Next-close execution (`open_` None): r[t] = close[t]/close[t-1] - 1. A signal at close t-2
      fills at close t-1. Used only for series without genuine open prices.
    """
    return daily_returns(close if open_ is None else open_)


def strategy_returns(pos: np.ndarray, r: np.ndarray, rf: np.ndarray,
                     cost_bps: float, cash: bool = True) -> np.ndarray:
    """Daily returns of a long/flat (or fractional) position.

    pos[t] is the fraction invested over day t. The uninvested fraction earns rf if `cash`.
    Costs are charged on every change in position, per unit traded (so a full round trip
    costs 2 x cost_bps). The first day counts as a change from 0.
    """
    pos = np.asarray(pos, dtype=float)
    dp = np.abs(np.diff(pos, axis=-1, prepend=0.0))
    return pos * r + (1 - pos) * rf * float(cash) - cost_bps / 1e4 * dp
