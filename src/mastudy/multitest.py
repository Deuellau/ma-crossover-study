"""Multiple-testing tools: Deflated Sharpe Ratio, Romano-Wolf stepdown, White's Reality Check,
Hansen's SPA, and bootstrap Sharpe-ratio differences for many strategies at once.

References: Bailey and Lopez de Prado (2014), "The Deflated Sharpe Ratio"; Romano and Wolf (2005),
"Stepwise multiple testing as formalized data snooping"; White (2000); Hansen (2005), "A test for
superior predictive ability".
"""
from __future__ import annotations

import numpy as np
from scipy import stats

from .metrics import DAYS
from .nulls import stationary_bootstrap_indices

EULER_GAMMA = 0.5772156649015329


# ---------------------------------------------------------------- Deflated Sharpe Ratio
def expected_max_sharpe(sr_variance: float, n_trials: int) -> float:
    """Expected maximum of n_trials Sharpe estimates with zero true mean and the given variance
    (Bailey and Lopez de Prado, eq. for SR_0). Same units as the estimates."""
    if n_trials <= 1:
        return 0.0
    z1 = stats.norm.ppf(1 - 1 / n_trials)
    z2 = stats.norm.ppf(1 - 1 / (n_trials * np.e))
    return float(np.sqrt(sr_variance) * ((1 - EULER_GAMMA) * z1 + EULER_GAMMA * z2))


def deflated_sharpe(returns: np.ndarray, sr0: float) -> dict:
    """Probability that the true per-period Sharpe ratio of `returns` exceeds `sr0`, allowing for
    skewness and kurtosis (Probabilistic Sharpe Ratio at benchmark sr0; with sr0 from
    expected_max_sharpe this is the Deflated Sharpe Ratio)."""
    x = np.asarray(returns, float)
    T = len(x)
    sr = x.mean() / x.std(ddof=1)
    g3 = stats.skew(x)
    g4 = stats.kurtosis(x, fisher=False)
    denom = np.sqrt(max(1e-12, 1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
    z = (sr - sr0) * np.sqrt(T - 1) / denom
    return dict(sr=float(sr), sr_annual=float(sr * np.sqrt(DAYS)), sr0=float(sr0),
                sr0_annual=float(sr0 * np.sqrt(DAYS)), skew=float(g3), kurtosis=float(g4),
                dsr=float(stats.norm.cdf(z)))


# ---------------------------------------------------------------- bootstrap Sharpe differences
def _sharpe_rows(ex: np.ndarray) -> np.ndarray:
    sd = ex.std(-1, ddof=1)
    return np.where(sd > 1e-12, ex.mean(-1) / np.where(sd > 1e-12, sd, 1) * np.sqrt(DAYS), 0.0)


def sharpe_diffs(strat: np.ndarray, bench: np.ndarray, rf: np.ndarray) -> np.ndarray:
    """Sharpe(strategy) - Sharpe(benchmark) for each row. strat, bench: (K, T); rf: (T,)."""
    return _sharpe_rows(strat - rf) - _sharpe_rows(bench - rf)


def bootstrap_sharpe_diffs(strat: np.ndarray, bench: np.ndarray, rf: np.ndarray, rng: np.random.Generator,
                           n_boot: int = 1000, mean_block: float = 20) -> np.ndarray:
    """(n_boot, K) bootstrap Sharpe differences, resampling the same days for every strategy."""
    T = strat.shape[1]
    idx = stationary_bootstrap_indices(rng, T, T, n_boot, mean_block)
    out = np.empty((n_boot, strat.shape[0]))
    for b in range(n_boot):
        i = idx[b]
        out[b] = sharpe_diffs(strat[:, i], bench[:, i], rf[i])
    return out


# ---------------------------------------------------------------- multiple testing
def romano_wolf(observed: np.ndarray, boot: np.ndarray) -> np.ndarray:
    """One-sided Romano-Wolf stepdown adjusted p-values for H0: true difference <= 0.

    observed: (K,) statistics; boot: (B, K) bootstrap statistics. Statistics are studentised by
    their bootstrap standard deviation and the bootstrap distribution is centred at the observed
    values. Adjusted p-values are monotone in the observed ordering."""
    se = boot.std(0, ddof=1)
    se = np.where(se > 1e-12, se, 1.0)
    t = observed / se
    tb = (boot - observed) / se
    order = np.argsort(-t)
    adj = np.empty(len(t))
    running = 0.0
    for j, k in enumerate(order):
        remaining = order[j:]
        p = float(np.mean(tb[:, remaining].max(1) >= t[k]))
        running = max(running, p)
        adj[k] = running
    return adj


def reality_check_and_spa(observed: np.ndarray, boot: np.ndarray, n_obs: int) -> dict:
    """White's Reality Check and Hansen's consistent SPA test of H0: no strategy beats the benchmark.

    Reality Check: max of raw statistics, bootstrap centred at the observed values.
    SPA: studentised; strategies clearly worse than the benchmark (t below -sqrt(2 ln ln n)) are
    centred at zero instead, so poor strategies do not inflate the null."""
    se = boot.std(0, ddof=1)
    se = np.where(se > 1e-12, se, 1.0)
    rc_obs = observed.max()
    rc_boot = (boot - observed).max(1)
    t = observed / se
    thresh = -np.sqrt(2 * np.log(np.log(n_obs)))
    centre = np.where(t >= thresh, observed, 0.0)
    spa_obs = max(t.max(), 0.0)
    spa_boot = np.maximum(((boot - centre) / se).max(1), 0.0)
    return dict(rc_stat=float(rc_obs), rc_p=float(np.mean(rc_boot >= rc_obs)),
                spa_stat=float(spa_obs), spa_p=float(np.mean(spa_boot >= spa_obs)))
