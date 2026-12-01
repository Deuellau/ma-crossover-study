"""Event study: forward returns after upward crossovers versus random days."""
from __future__ import annotations

import numpy as np

from .nulls import stationary_bootstrap_indices


def forward_returns(open_: np.ndarray, h: int) -> np.ndarray:
    """f[t] = open[t+1+h] / open[t+1] - 1: the h-day return from the fill after a signal at close t.
    NaN where the window runs past the end."""
    open_ = np.asarray(open_, dtype=float)
    f = np.full(open_.shape, np.nan)
    T = len(open_)
    if T > h + 1:
        f[: T - 1 - h] = open_[1 + h:] / open_[1: T - h] - 1
    return f


def entry_days(state: np.ndarray) -> np.ndarray:
    """Boolean mask of days whose close produced a new long signal (state 0 -> 1)."""
    e = np.zeros(len(state), bool)
    e[1:] = (state[1:] == 1) & (state[:-1] == 0)
    return e


def event_test(f: np.ndarray, events: np.ndarray, lo: int, hi: int, rng: np.random.Generator,
               n_boot: int = 2000, mean_block: float = 20) -> dict:
    """Compare forward returns after events with all days in [lo, hi).

    Statistics: mean excess (event mean minus all-day mean) and hit-rate excess (share positive).
    Inference: stationary block bootstrap of the (forward return, event) pairs over the window,
    which keeps the dependence from overlapping horizons. Two-sided p-values use the centred
    bootstrap distribution.
    """
    fw, ew = f[lo:hi], events[lo:hi]
    if np.isnan(fw).any():
        raise ValueError("forward returns must be defined over the whole window")
    n_ev = int(ew.sum())
    out = dict(n_events=n_ev, mean_event=np.nan, mean_all=float(fw.mean()), excess=np.nan,
               hit_event=np.nan, hit_all=float((fw > 0).mean()), hit_excess=np.nan,
               p_excess=np.nan, p_hit=np.nan)
    if n_ev == 0:
        return out
    pos = fw > 0
    out.update(mean_event=float(fw[ew].mean()), hit_event=float(pos[ew].mean()))
    out["excess"] = out["mean_event"] - out["mean_all"]
    out["hit_excess"] = out["hit_event"] - out["hit_all"]
    idx = stationary_bootstrap_indices(rng, len(fw), len(fw), n_boot, mean_block)
    fb, eb, pb = fw[idx], ew[idx], pos[idx]
    ne = eb.sum(1)
    ok = ne > 0
    ex_b = (fb * eb).sum(1)[ok] / ne[ok] - fb.mean(1)[ok]
    hit_b = (pb & eb).sum(1)[ok] / ne[ok] - pb.mean(1)[ok]
    out["p_excess"] = float(np.mean(np.abs(ex_b - out["excess"]) >= abs(out["excess"])))
    out["p_hit"] = float(np.mean(np.abs(hit_b - out["hit_excess"]) >= abs(out["hit_excess"])))
    return out


def benjamini_hochberg(p: np.ndarray, q: float) -> np.ndarray:
    """Rejections under Benjamini-Hochberg at level q (NaN p-values are never rejected)."""
    return _step_up(p, q, 1.0)


def benjamini_yekutieli(p: np.ndarray, q: float) -> np.ndarray:
    m = np.sum(~np.isnan(p))
    return _step_up(p, q, float(np.sum(1 / np.arange(1, m + 1))) if m else 1.0)


def _step_up(p, q, c):
    p = np.asarray(p, float)
    rej = np.zeros(len(p), bool)
    valid = np.where(~np.isnan(p))[0]
    m = len(valid)
    if m == 0:
        return rej
    order = valid[np.argsort(p[valid])]
    thresh = q * np.arange(1, m + 1) / (m * c)
    below = np.where(p[order] <= thresh)[0]
    if len(below):
        rej[order[: below.max() + 1]] = True
    return rej


def _ranks(x: np.ndarray) -> np.ndarray:
    """Average ranks along the last axis (ties share their mean rank)."""
    import scipy.stats as st
    return st.rankdata(x, axis=-1)


def rank_ic(signal: np.ndarray, fwd: np.ndarray, rng: np.random.Generator, n_boot: int = 2000,
            mean_block: float = 250, lower_q: float = 0.05) -> dict:
    """Spearman correlation between a signal and forward returns, with a stationary block
    bootstrap interval. Long blocks are needed when the signal is persistent (e.g. MA spreads)."""
    s, f = np.asarray(signal, float), np.asarray(fwd, float)
    ok = ~np.isnan(s) & ~np.isnan(f)
    s, f = s[ok], f[ok]
    ic = float(np.corrcoef(_ranks(s), _ranks(f))[0, 1])
    idx = stationary_bootstrap_indices(rng, len(s), len(s), n_boot, mean_block)
    rs, rf_ = _ranks(s[idx]), _ranks(f[idx])
    rs -= rs.mean(1, keepdims=True)
    rf_ -= rf_.mean(1, keepdims=True)
    b = (rs * rf_).sum(1) / np.sqrt((rs ** 2).sum(1) * (rf_ ** 2).sum(1))
    return dict(ic=ic, lo=float(np.quantile(b, lower_q)), hi=float(np.quantile(b, 1 - lower_q)),
                p=float(np.mean(np.abs(b - ic) >= abs(ic))), n=int(len(s)))


def best_event_edge(f: np.ndarray, entries: np.ndarray, lo: int, hi: int, min_events: int = 5) -> float:
    """Largest event-level excess (mean forward return after entries minus the all-day mean) across
    variants with at least `min_events` events in [lo, hi). entries: (V, T) booleans."""
    fw = f[lo:hi]
    base = fw.mean()
    e = entries[:, lo:hi]
    n = e.sum(1)
    ok = n >= min_events
    if not ok.any():
        return float("nan")
    means = (e * fw).sum(1)[ok] / n[ok]
    return float(means.max() - base)
