"""Walk-forward selection: repeatedly pick the best variant on past data, trade it next.

Variant returns can be computed once over the whole history because every rule is causal:
the position on day t depends only on closes up to t-2. Selection uses only training days.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .backtest import strategy_returns
from .metrics import sharpe


@dataclass
class Selection:
    test_year: int
    variant: int
    train_stat: float
    test_stat: float


@dataclass
class WalkForwardResult:
    pos: np.ndarray            # (T,) stitched position; 0 before oos_start
    returns: np.ndarray        # (T,) strategy returns from stitched position
    oos_start: int             # first out-of-sample day index
    selections: list[Selection] = field(default_factory=list)


def sharpe_diff(ret: np.ndarray, bench: np.ndarray, rf: np.ndarray) -> np.ndarray:
    return sharpe(ret, rf) - sharpe(bench, rf)


def walk_forward(pos: np.ndarray, r: np.ndarray, rf: np.ndarray, dates: pd.DatetimeIndex,
                 score_from: int, train_years: int, test_years: int = 1,
                 cost_bps: float = 5, cash: bool = True, expanding: bool = False,
                 candidates: list[int] | None = None) -> WalkForwardResult:
    """Pick, for each test block, the candidate with the best training-window Sharpe
    difference versus buy and hold, then hold that candidate's positions in the block.

    pos: (V, T) positions of every variant over the full history.
    Training windows contain only days >= score_from and strictly before the test block.
    Rolling windows hold `train_years` calendar years; `expanding=True` uses all prior years.
    """
    V, T = pos.shape
    cand = np.arange(V) if candidates is None else np.asarray(candidates)
    var_ret = strategy_returns(pos[cand], r, rf, cost_bps, cash)  # (C, T)
    years = dates.year.to_numpy()
    first_scored_year = years[score_from]
    # first complete calendar year inside the scored sample
    if dates[score_from] > pd.Timestamp(year=first_scored_year, month=1, day=10):
        first_scored_year += 1
    stitched = np.zeros(T)
    selections: list[Selection] = []
    y = first_scored_year + train_years
    last_year = years[-1]
    oos_start = None
    while y <= last_year:
        test = np.where((years >= y) & (years < y + test_years))[0]
        lo = first_scored_year if expanding else y - train_years
        train = np.where((years >= lo) & (years < y))[0]
        train = train[train >= score_from]
        stats = sharpe_diff(var_ret[:, train], r[train], rf[train])
        best = int(np.argmax(stats))
        stitched[test] = pos[cand[best], test]
        test_stat = float(sharpe_diff(var_ret[best, test], r[test], rf[test]))
        selections.append(Selection(int(y), int(cand[best]), float(stats[best]), test_stat))
        oos_start = test[0] if oos_start is None else oos_start
        y += test_years
    if oos_start is None:
        raise ValueError("Sample too short for the requested training window")
    rets = strategy_returns(stitched, r, rf, cost_bps, cash)
    return WalkForwardResult(stitched, rets, int(oos_start), selections)


def ensemble_position(pos: np.ndarray, members: list[int]) -> np.ndarray:
    """Equal-weight average of member positions: the fraction invested each day."""
    return pos[np.asarray(members)].astype(float).mean(0)
