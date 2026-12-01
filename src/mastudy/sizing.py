"""Volatility-targeted sizing, defined in reports/followups_plan.md section 4."""
from __future__ import annotations

import numpy as np
import pandas as pd


def vol_scale(close: np.ndarray, window: int = 63, min_history: int = 252) -> np.ndarray:
    """Scale known at each close: min(1, expanding median of trailing vol / trailing vol).
    1.0 until the median has `min_history` observations."""
    r = pd.Series(np.log(np.asarray(close, float))).diff()
    vol = r.rolling(window).std()
    med = vol.expanding(min_periods=min_history).median()
    w = np.minimum(1.0, (med / vol).to_numpy())
    return np.where(np.isnan(w), 1.0, w)
