"""Performance metrics on daily returns (time on the last axis)."""
from __future__ import annotations

import numpy as np

DAYS = 252
_EPS = 1e-12


def sharpe(ret: np.ndarray, rf: np.ndarray) -> np.ndarray:
    """Annualised Sharpe ratio of returns in excess of rf.

    A series with zero excess-return volatility (e.g. a rule that never trades and earns
    exactly rf) has Sharpe 0.
    """
    ex = np.asarray(ret) - np.asarray(rf)
    sd = ex.std(-1, ddof=1)
    safe = np.where(sd > _EPS, sd, 1.0)
    return np.where(sd > _EPS, ex.mean(-1) / safe * np.sqrt(DAYS), 0.0)


def cagr(ret: np.ndarray) -> np.ndarray:
    ret = np.asarray(ret)
    years = ret.shape[-1] / DAYS
    return np.prod(1 + ret, axis=-1) ** (1 / years) - 1


def max_drawdown(ret: np.ndarray) -> np.ndarray:
    """Most negative peak-to-trough decline (a negative number)."""
    eq = np.cumprod(1 + np.asarray(ret), axis=-1)
    return (eq / np.maximum.accumulate(eq, axis=-1) - 1).min(-1)


def summarize(ret: np.ndarray, rf: np.ndarray, pos: np.ndarray | None = None) -> dict:
    out = dict(sharpe=sharpe(ret, rf), cagr=cagr(ret), maxdd=max_drawdown(ret))
    if pos is not None:
        pos = np.asarray(pos)
        out["trades"] = (np.diff(pos.astype(float), axis=-1) > 0).sum(-1)  # number of entries / increases
        out["inmkt"] = pos.mean(-1)
    return out


def round_trips(pos: np.ndarray, r: np.ndarray, cost_bps: float = 0.0) -> list[tuple[int, int, float]]:
    """Completed long round trips of a 0/1 position: (first held day, days held, net return).

    The net return is the instrument's return while held minus costs on entry and exit.
    A trip still open at the end of the sample is not counted.
    """
    pos = np.asarray(pos).astype(int)
    trips, T, t = [], len(pos), 1
    while t < T:
        if pos[t] == 1 and pos[t - 1] == 0:
            b = t
            while b < T and pos[b] == 1:
                b += 1
            if b == T:
                break
            gross = float(np.prod(1 + r[t:b]) - 1)
            trips.append((t, b - t, gross - 2 * cost_bps / 1e4))
            t = b
        t += 1
    return trips


def whipsaws(pos: np.ndarray, r: np.ndarray, cost_bps: float = 0.0, max_days: int = 10) -> int:
    """Losing round trips closed within `max_days` trading days."""
    return sum(1 for _, n, ret in round_trips(pos, r, cost_bps) if n <= max_days and ret < 0)


def calmar(ret: np.ndarray) -> np.ndarray:
    """CAGR divided by the absolute maximum drawdown."""
    dd = np.abs(max_drawdown(ret))
    return np.where(dd > 1e-12, cagr(ret) / np.where(dd > 1e-12, dd, 1), np.nan)


def turnover(pos: np.ndarray) -> np.ndarray:
    """Annualised one-way turnover: sum of absolute position changes per year, in units of the allocation."""
    pos = np.asarray(pos, float)
    return np.abs(np.diff(pos, axis=-1)).sum(-1) / (pos.shape[-1] / DAYS)


def holding_period(pos: np.ndarray) -> np.ndarray:
    """Average holding period in trading days: 2 x mean position / mean absolute daily change.
    For a 0/1 rule this is the average length of its in-market spells."""
    pos = np.asarray(pos, float)
    chg = np.abs(np.diff(pos, axis=-1)).mean(-1)
    return np.where(chg > 0, 2 * pos.mean(-1) / np.where(chg > 0, chg, 1), np.inf)
