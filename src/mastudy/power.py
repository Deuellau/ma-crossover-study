"""Confidence interval for a Sharpe-ratio difference, and power analysis for criterion 1(a)."""
from __future__ import annotations

import numpy as np

from .metrics import DAYS
from .nulls import stationary_bootstrap_indices


def _sharpe_rows(ex: np.ndarray) -> np.ndarray:
    sd = ex.std(-1, ddof=1)
    return np.where(sd > 1e-12, ex.mean(-1) / np.where(sd > 1e-12, sd, 1) * np.sqrt(DAYS), 0.0)


def sharpe_diff_interval(ret: np.ndarray, bench: np.ndarray, rf: np.ndarray, rng: np.random.Generator,
                         lower_q: float, n_boot: int = 2000, mean_block: float = 20) -> tuple[float, float]:
    """Point estimate and lower percentile bound of Sharpe(ret) - Sharpe(bench).

    Days are resampled jointly (stationary block bootstrap), so the correlation between the
    strategy and the benchmark is preserved. `lower_q` is the lower tail probability, e.g.
    0.05 for a 90% two-sided interval, or 0.005 for a 90% interval Bonferroni-adjusted for 10 tests.
    """
    ex_s, ex_b = ret - rf, bench - rf
    point = float(_sharpe_rows(ex_s) - _sharpe_rows(ex_b))
    idx = stationary_bootstrap_indices(rng, len(ret), len(ret), n_boot, mean_block)
    diffs = _sharpe_rows(ex_s[idx]) - _sharpe_rows(ex_b[idx])
    return point, float(np.quantile(diffs, lower_q))
