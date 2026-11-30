"""Parameter grids and evaluating every variant on one or many price paths."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .backtest import execution_returns, strategy_returns
from .metrics import summarize
from .signals import KINDS, crossover_state, moving_average, positions

STUDY_SHORTS = (5, 10, 20, 50)
STUDY_LONGS = (20, 50, 100, 200)
EXPLORE_SHORTS = (2, 5, 10, 15, 20, 30, 40, 50, 75, 100)
EXPLORE_LONGS = (10, 20, 30, 40, 50, 75, 100, 125, 150, 200, 250)


@dataclass(frozen=True)
class Variant:
    kind: str
    short: int
    long: int

    @property
    def label(self) -> str:
        return f"{self.kind} {self.short}/{self.long}"

    def as_list(self) -> list:
        return [self.kind, self.short, self.long]


def make_grid(shorts=STUDY_SHORTS, longs=STUDY_LONGS, kinds=KINDS) -> list[Variant]:
    """All (kind, short, long) with short < long, ordered kind -> short -> long."""
    return [Variant(k, s, l) for k in kinds for s in shorts for l in longs if s < l]


def _mas(close2d: np.ndarray, variants: list[Variant]) -> dict:
    need = {(v.kind, w) for v in variants for w in (v.short, v.long)}
    return {key: moving_average(close2d, *key) for key in sorted(need)}


def grid_positions(close: np.ndarray, variants: list[Variant], start: int) -> np.ndarray:
    """Executed positions for every variant. close (T,) -> (V, T); close (n, T) -> (n, V, T)."""
    close = np.asarray(close, dtype=float)
    c2 = close[None] if close.ndim == 1 else close
    m = _mas(c2, variants)
    out = np.stack([positions(crossover_state(m[(v.kind, v.short)], m[(v.kind, v.long)], start))
                    for v in variants], axis=1)
    return out[0] if close.ndim == 1 else out


def evaluate_grid(close: np.ndarray, rf: np.ndarray, variants: list[Variant], start: int,
                  cost_bps: float, cash: bool = True, open_: np.ndarray | None = None) -> tuple[dict, dict]:
    """Metrics for every variant and for buy and hold, scored from `start + 2`.

    close, rf (and open_, if given): (n, T). Signals always use closes. With `open_`, trades
    fill at the next open and returns run open to open (the study's registered execution);
    without it, trades fill at the next close. Returns ({metric: (n, V)}, {metric: (n,)}), where variant metrics
    include `sharpe_diff` = variant Sharpe minus buy-and-hold Sharpe.
    Loops over variants to keep memory bounded for large simulation batches.
    """
    close = np.asarray(close, dtype=float)
    rf = np.asarray(rf, dtype=float)
    r = execution_returns(close, None if open_ is None else np.asarray(open_, dtype=float))
    m = _mas(close, variants)
    sl = slice(start + 2, None)
    bh = summarize(r[:, sl], rf[:, sl])
    cols: dict[str, list] = {}
    for v in variants:
        pos = positions(crossover_state(m[(v.kind, v.short)], m[(v.kind, v.long)], start))
        ret = strategy_returns(pos, r, rf, cost_bps, cash)
        s = summarize(ret[:, sl], rf[:, sl], pos[:, sl])
        s["sharpe_diff"] = s["sharpe"] - bh["sharpe"]
        for k, val in s.items():
            cols.setdefault(k, []).append(val)
    return {k: np.stack(v, axis=1) for k, v in cols.items()}, bh
