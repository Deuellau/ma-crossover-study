"""Stage 5: one-time holdout access, the matched random benchmark and the registered criteria.

Criteria (PREREGISTRATION.md section 11), applied per candidate-asset combination:
  1. (a) Bonferroni-adjusted 90% bootstrap interval for the Sharpe difference vs buy and hold
         entirely above zero; or
     (b) max drawdown reduced >= 30% relative to buy and hold, CAGR shortfall <= 2 points a year,
         and drawdown reduction above the Bonferroni-adjusted percentile of the matched random strategy.
  2. Stability: the registered comparison rules meet criterion 1 "in direction"
     (positive Sharpe difference, or drawdown reduction >= 30%).
  3. No regime with >= 250 holdout days in which the candidate trails buy and hold by > 5 points a year.
  4. Maximum full-sample drawdown <= 25%.
"""
from __future__ import annotations

import datetime as _dt
import json
from pathlib import Path

import numpy as np

DD_REDUCTION_MIN = 0.30
CAGR_SHORTFALL_MAX = 0.02
REGIME_MIN_DAYS = 250
REGIME_SHORTFALL_MAX = 0.05
LOSS_TOLERANCE = -0.25


# ---------------------------------------------------------------- one-time access
class HoldoutAlreadyOpened(RuntimeError):
    pass


def record_access(log_path: str | Path, note: str) -> dict:
    """Create the access record before any holdout data is read. Refuses if one already exists."""
    p = Path(log_path)
    if p.exists():
        raise HoldoutAlreadyOpened(f"Holdout already opened: {p.read_text().strip()}")
    p.parent.mkdir(parents=True, exist_ok=True)
    rec = dict(opened_at=_dt.datetime.now().astimezone().isoformat(timespec="seconds"), note=note)
    with open(p, "x") as f:  # exclusive create: fails if another run got there first
        f.write(json.dumps(rec, indent=1))
    return rec


# ---------------------------------------------------------------- matched random benchmark
def _spells(pos: np.ndarray) -> list[tuple[int, int]]:
    """(value, length) runs of a 0/1 path."""
    out, start = [], 0
    for t in range(1, len(pos) + 1):
        if t == len(pos) or pos[t] != pos[start]:
            out.append((int(pos[start]), t - start))
            start = t
    return out


def matched_random_paths(pos: np.ndarray, rng: np.random.Generator, n: int) -> np.ndarray:
    """Random paths with the same number of trades and the same distribution of holding and
    waiting periods as `pos`, but at random dates.

    The in-market and out-of-market run lengths are shuffled separately and re-interleaved,
    starting in the same state as `pos`. Time in the market and the number of trades are kept
    exactly; only the timing changes.
    """
    pos = np.asarray(pos).astype(int)
    runs = _spells(pos)
    ins = np.array([n_ for v, n_ in runs if v == 1])
    outs = np.array([n_ for v, n_ in runs if v == 0])
    first = runs[0][0]
    paths = np.empty((n, len(pos)))
    for i in range(n):
        a, b = rng.permutation(ins), rng.permutation(outs)
        seq, ia, ib, state = [], 0, 0, first
        while ia < len(a) or ib < len(b):
            if state == 1 and ia < len(a):
                seq.append(np.ones(a[ia])); ia += 1
            elif state == 0 and ib < len(b):
                seq.append(np.zeros(b[ib])); ib += 1
            state = 1 - state
        paths[i] = np.concatenate(seq)
    return paths


# ---------------------------------------------------------------- criteria
def direction_ok(sharpe_diff: float, dd_reduction: float) -> bool:
    return bool(sharpe_diff > 0 or dd_reduction >= DD_REDUCTION_MIN)


def criterion_1(ci_lower: float, dd_reduction: float, cagr_shortfall: float, random_pct: float,
                random_threshold: float) -> dict:
    a = bool(ci_lower > 0)
    b = bool(dd_reduction >= DD_REDUCTION_MIN and cagr_shortfall <= CAGR_SHORTFALL_MAX
             and random_pct > random_threshold)
    return dict(a=a, b=b, passed=a or b)


def criterion_3(regime_days: dict[str, int], regime_shortfall: dict[str, float]) -> dict:
    """regime_shortfall: annualised (candidate - buy and hold) return per regime."""
    breaches = {k: v for k, v in regime_shortfall.items()
                if regime_days.get(k, 0) >= REGIME_MIN_DAYS and v < -REGIME_SHORTFALL_MAX}
    return dict(passed=not breaches, breaches=breaches)


def criterion_4(full_sample_maxdd: float) -> bool:
    return bool(full_sample_maxdd >= LOSS_TOLERANCE)


def holdout_slice(dates, start) -> slice:
    """Holding intervals that lie wholly on or after `start`.

    Interval t runs from the open of day t-1 to the open of day t. The first interval counted
    begins at the open of the first trading day on or after `start`, i.e. t = i0 + 1.
    (The registered stage-5 run used t = i0, which also counts the interval beginning at the
    last open before `start`; see scripts/holdout_boundary_check.py.)
    """
    import pandas as pd
    i0 = int(np.searchsorted(pd.DatetimeIndex(dates), pd.Timestamp(start)))
    return slice(i0 + 1, None)
