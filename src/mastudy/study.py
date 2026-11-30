"""Loading the study panel with a hard holdout guard."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .data import load_series

ASSETS = ("SPY", "EEM", "TLT", "GLD", "DBC")
DEV_END = pd.Timestamp("2020-12-31")
HOLDOUT_START = pd.Timestamp("2021-01-01")
SCORING_WARMUP = 600  # EMA-200 warm-up in trading days


@dataclass(frozen=True)
class Panel:
    """Aligned daily data for all study assets on a common calendar."""
    dates: pd.DatetimeIndex
    close: np.ndarray   # (A, T)
    open: np.ndarray    # (A, T)
    rf: np.ndarray      # (T,)
    assets: tuple
    s0: int             # scoring start index (crossovers counted from here)

    def asset(self, name: str) -> int:
        return self.assets.index(name)


def load_development_panel(raw_dir: str | Path, assets=ASSETS) -> Panel:
    """Load all assets, align them to their common dates and cut at 31 Dec 2020.

    Raises if any holdout date survives the cut. Nothing from 2021 onward is returned.
    """
    raw = Path(raw_dir)
    series = [load_series(raw / f"{a}.csv", raw / "IRX.csv", with_open=True) for a in assets]
    common = series[0].dates
    for s in series[1:]:
        common = common.intersection(s.dates)
    common = common[common <= DEV_END]
    if len(common) == 0 or common.max() >= HOLDOUT_START:
        raise RuntimeError("Holdout guard: development panel contains dates from 2021 onward")

    def align(s, arr):
        return pd.Series(arr, index=s.dates).reindex(common).to_numpy()

    close = np.vstack([align(s, s.close) for s in series])
    opens = np.vstack([align(s, s.open) for s in series])
    rf = align(series[0], series[0].rf)
    if np.isnan(close).any() or np.isnan(opens).any():
        raise ValueError("Missing prices on common calendar")
    return Panel(common, close, opens, rf, tuple(assets), s0=SCORING_WARMUP)


def load_full_panel(raw_dir: str | Path, opening_holdout: bool, assets=ASSETS) -> Panel:
    """Load all data including the holdout. Requires `opening_holdout=True`, which callers must
    pass only after recording holdout access (see mastudy.holdout.record_access)."""
    if opening_holdout is not True:
        raise RuntimeError("Holdout guard: load_full_panel requires opening_holdout=True")
    raw = Path(raw_dir)
    series = [load_series(raw / f"{a}.csv", raw / "IRX.csv", with_open=True) for a in assets]
    common = series[0].dates
    for s in series[1:]:
        common = common.intersection(s.dates)

    def align(s, arr):
        return pd.Series(arr, index=s.dates).reindex(common).to_numpy()

    close = np.vstack([align(s, s.close) for s in series])
    opens = np.vstack([align(s, s.open) for s in series])
    rf = align(series[0], series[0].rf)
    if np.isnan(close).any() or np.isnan(opens).any():
        raise ValueError("Missing prices on common calendar")
    return Panel(common, close, opens, rf, tuple(assets), s0=SCORING_WARMUP)
