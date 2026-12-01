"""Weekly-frequency rules, defined in reports/followups_plan.md section 2.

Decisions are made only at the close of each week's last trading day. The daily state then
holds that decision until the next week-end, so the usual two-day execution delay fills the
trade at the next open.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .grid import Variant
from .signals import crossover_state, moving_average

DAY_TO_WEEK = {5: 1, 10: 2, 20: 4, 50: 10, 100: 20, 200: 40}


def week_ends(dates: pd.DatetimeIndex) -> np.ndarray:
    """Indices of the last trading day of each calendar week."""
    wk = pd.DatetimeIndex(dates).to_period("W")
    return np.where(np.r_[wk[1:] != wk[:-1], True])[0]


def weekly_variant(v: Variant) -> Variant:
    return Variant(v.kind, DAY_TO_WEEK[v.short], DAY_TO_WEEK[v.long])


def weekly_states(close: np.ndarray, dates: pd.DatetimeIndex, variants: list[Variant], start: int) -> np.ndarray:
    """Daily (V, T) state for weekly-window variants; changes only on week-end days."""
    we = week_ends(dates)
    wc = np.asarray(close, float)[we]
    wstart = int(np.searchsorted(we, start))
    cache = {}
    out = np.zeros((len(variants), len(close)), np.int8)
    owner = np.searchsorted(we, np.arange(len(close)), side="right") - 1   # last week-end on or before each day
    for i, v in enumerate(variants):
        for w in (v.short, v.long):
            if (v.kind, w) not in cache:
                cache[(v.kind, w)] = wc.copy() if w == 1 else moving_average(wc, v.kind, w)
        st = crossover_state(cache[(v.kind, v.short)], cache[(v.kind, v.long)], wstart)
        out[i] = np.where(owner >= 0, st[np.maximum(owner, 0)], 0)
    return out
