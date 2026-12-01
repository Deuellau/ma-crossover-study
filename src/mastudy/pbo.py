"""Probability of backtest overfitting (PBO) via combinatorially symmetric cross-validation.

Bailey, Borwein, Lopez de Prado and Zhu (2017), "The Probability of Backtest Overfitting".
The sample is cut into S equal blocks. For every way of choosing S/2 blocks as in-sample,
the best in-sample variant is found and its relative rank out of sample is recorded.
PBO is the share of splits in which that variant ranks at or below the out-of-sample median.
"""
from __future__ import annotations

from itertools import combinations

import numpy as np

from .metrics import DAYS


def _block_moments(ex: np.ndarray, blocks: list[np.ndarray]):
    """Per-block count, sum and sum of squares of excess returns. ex: (V, T)."""
    n = np.array([len(b) for b in blocks], dtype=float)
    s1 = np.stack([ex[:, b].sum(1) for b in blocks], axis=1)          # (V, S)
    s2 = np.stack([(ex[:, b] ** 2).sum(1) for b in blocks], axis=1)   # (V, S)
    return n, s1, s2


def _sharpe_from_moments(n, s1, s2, mask):
    N = n[mask].sum()
    m = s1[:, mask].sum(1) / N
    var = (s2[:, mask].sum(1) - N * m ** 2) / (N - 1)
    sd = np.sqrt(np.maximum(var, 0))
    return np.where(sd > 1e-12, m / np.where(sd > 1e-12, sd, 1) * np.sqrt(DAYS), 0.0)


def _purged_masks(T: int, edges: np.ndarray, oos_blocks: list[int], embargo: int):
    """Day masks for one split: OOS days are the chosen blocks; IS days are the rest minus any day
    within `embargo` days of an OOS block (purging before it, embargo after it)."""
    oos = np.zeros(T, bool)
    near = np.zeros(T, bool)
    for b in oos_blocks:
        a, z = edges[b], edges[b + 1]
        oos[a:z] = True
        near[max(0, a - embargo):min(T, z + embargo)] = True
    return ~near, oos


def pbo(variant_returns: np.ndarray, bench_returns: np.ndarray, rf: np.ndarray,
        n_blocks: int = 10, embargo: int = 0) -> dict:
    """CSCV estimate of PBO, ranking variants by Sharpe difference versus the benchmark.

    variant_returns: (V, T); rf: (T,); bench_returns: (T,), or (V, T) for a benchmark per variant. Returns pbo, the logit of each split's
    out-of-sample relative rank, and the in-/out-of-sample Sharpe differences of each pick.
    """
    if n_blocks % 2:
        raise ValueError("n_blocks must be even")
    V, T = variant_returns.shape
    edges = np.linspace(0, T, n_blocks + 1).astype(int)
    blocks = [np.arange(edges[i], edges[i + 1]) for i in range(n_blocks)]
    bench = np.asarray(bench_returns)
    per_variant = bench.ndim == 2  # (V, T): each variant has its own benchmark (e.g. its own asset)
    ex = np.vstack([variant_returns - rf, bench - rf if per_variant else (bench - rf)[None]])
    n, s1, s2 = _block_moments(ex, blocks)
    if embargo:
        ex2 = ex ** 2
    logits, is_best, oos_best = [], [], []
    for combo in combinations(range(n_blocks), n_blocks // 2):
        mask = np.zeros(n_blocks, bool)
        mask[list(combo)] = True
        if embargo:   # purged and embargoed: OOS = the other half; IS = chosen half minus days near OOS
            is_days, oos_days = _purged_masks(T, edges, [b for b in range(n_blocks) if not mask[b]], embargo)
            sh_is = _sharpe_from_moments(np.array([is_days.sum()], float), ex[:, is_days].sum(1)[:, None],
                                         ex2[:, is_days].sum(1)[:, None], np.array([True]))
            sh_oos = _sharpe_from_moments(np.array([oos_days.sum()], float), ex[:, oos_days].sum(1)[:, None],
                                          ex2[:, oos_days].sum(1)[:, None], np.array([True]))
        else:
            sh_is = _sharpe_from_moments(n, s1, s2, mask)
            sh_oos = _sharpe_from_moments(n, s1, s2, ~mask)
        b_is, b_oos = (sh_is[V:], sh_oos[V:]) if per_variant else (sh_is[V], sh_oos[V])
        d_is, d_oos = sh_is[:V] - b_is, sh_oos[:V] - b_oos
        k = int(np.argmax(d_is))
        rank = (d_oos < d_oos[k]).sum() + 0.5 * ((d_oos == d_oos[k]).sum() - 1) + 1  # 1..V
        w = rank / (V + 1)
        logits.append(float(np.log(w / (1 - w))))
        is_best.append(float(d_is[k]))
        oos_best.append(float(d_oos[k]))
    logits = np.array(logits)
    return dict(pbo=float((logits <= 0).mean()), logits=logits,
                is_best=np.array(is_best), oos_best=np.array(oos_best), n_splits=len(logits))
