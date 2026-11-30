"""Null models: price histories with no timing signal."""
from __future__ import annotations

import numpy as np


def stationary_bootstrap_indices(rng: np.random.Generator, pool_n: int, length: int,
                                 n_paths: int, mean_block: float) -> np.ndarray:
    """Politis-Romano stationary bootstrap: blocks of geometric length (mean `mean_block`),
    wrapping around the end of the pool. Returns (n_paths, length) indices into the pool."""
    p = 1 / mean_block
    idx = np.empty((n_paths, length), dtype=np.int64)
    idx[:, 0] = rng.integers(0, pool_n, n_paths)
    jump = rng.random((n_paths, length)) < p
    fresh = rng.integers(0, pool_n, (n_paths, length))
    for t in range(1, length):
        idx[:, t] = np.where(jump[:, t], fresh[:, t], (idx[:, t - 1] + 1) % pool_n)
    return idx


def bootstrap_paths_with_open(r_pool: np.ndarray, gap_pool: np.ndarray, rf_pool: np.ndarray, length: int,
                              n_paths: int, mean_block: float, start_price: float, rng: np.random.Generator):
    """Like `bootstrap_paths`, but also builds opens for next-open execution.

    Each resampled day carries its close-to-close return, its overnight gap
    (open[t]/close[t-1] - 1) and its cash rate, so intraday and overnight moves stay paired.
    Returns (close, open, rf), each (n_paths, length).
    """
    idx = stationary_bootstrap_indices(rng, len(r_pool), length - 1, n_paths, mean_block)
    close = start_price * np.concatenate([np.ones((n_paths, 1)), np.cumprod(1 + r_pool[idx], axis=1)], axis=1)
    opens = np.empty_like(close)
    opens[:, 0] = start_price
    opens[:, 1:] = close[:, :-1] * (1 + gap_pool[idx])
    rf = np.concatenate([rf_pool[idx][:, :1], rf_pool[idx]], axis=1)
    return close, opens, rf


def bootstrap_paths(r_pool: np.ndarray, rf_pool: np.ndarray, length: int, n_paths: int,
                    mean_block: float, start_price: float, rng: np.random.Generator):
    """Resample (return, cash-rate) pairs jointly and build price paths of `length` days.

    Returns (close, rf), each (n_paths, length). Day 0 has price `start_price`.
    """
    idx = stationary_bootstrap_indices(rng, len(r_pool), length - 1, n_paths, mean_block)
    sim_r, sim_rf = r_pool[idx], rf_pool[idx]
    close = start_price * np.concatenate([np.ones((n_paths, 1)), np.cumprod(1 + sim_r, axis=1)], axis=1)
    rf = np.concatenate([sim_rf[:, :1], sim_rf], axis=1)
    return close, rf


def bootstrap_panel(r_pool: np.ndarray, gap_pool: np.ndarray, rf_pool: np.ndarray, length: int,
                    n_paths: int, mean_block: float, start_prices: np.ndarray, rng: np.random.Generator):
    """Joint stationary bootstrap for several assets: the same dates are drawn for every asset,
    preserving cross-correlation. r_pool, gap_pool: (A, N); rf_pool: (N,).
    Returns close, open: (n_paths, A, length); rf: (n_paths, length)."""
    A = r_pool.shape[0]
    idx = stationary_bootstrap_indices(rng, r_pool.shape[1], length - 1, n_paths, mean_block)
    sim_r = r_pool[:, idx].transpose(1, 0, 2)          # (n, A, length-1)
    sim_g = gap_pool[:, idx].transpose(1, 0, 2)
    sp = np.asarray(start_prices, float)[None, :, None]
    close = sp * np.concatenate([np.ones((n_paths, A, 1)), np.cumprod(1 + sim_r, axis=2)], axis=2)
    opens = np.empty_like(close)
    opens[:, :, 0] = sp[:, :, 0]
    opens[:, :, 1:] = close[:, :, :-1] * (1 + sim_g)
    rf = np.concatenate([rf_pool[idx][:, :1], rf_pool[idx]], axis=1)
    return close, opens, rf
