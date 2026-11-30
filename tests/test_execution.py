"""Next-open execution: signal at close t, fill at open t+1, returns open to open."""
import numpy as np
import pandas as pd

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.data import load_series
from mastudy.grid import evaluate_grid, grid_positions, make_grid
from mastudy.metrics import cagr
from mastudy.nulls import bootstrap_paths_with_open
from mastudy.signals import positions


def test_open_returns_are_open_to_open():
    o = np.array([100, 102, 99, 105.0])
    c = np.array([101, 100, 104, 106.0])
    np.testing.assert_allclose(execution_returns(c, o), [0, 0.02, 99 / 102 - 1, 105 / 99 - 1])
    np.testing.assert_allclose(execution_returns(c), [0, 100 / 101 - 1, 1.04 - 1, 106 / 104 - 1])


def test_entry_fills_at_next_open_and_exit_at_next_open():
    # signal long after close 2, flat after close 5
    state = np.array([0, 0, 1, 1, 1, 0, 0, 0], np.int8)
    o = np.array([10, 11, 12, 13, 14, 15, 16, 17.0])
    c = o + 0.5
    pos = positions(state)
    ret = strategy_returns(pos, execution_returns(c, o), np.zeros(8), cost_bps=0)
    # bought at open 3 (13), sold at open 6 (16)
    assert np.isclose(np.prod(1 + ret) - 1, 16 / 13 - 1)


def test_overnight_gap_after_signal_is_not_captured():
    """A huge gap between the signal close and the next open must not be earned."""
    state = np.array([0, 0, 1, 1, 1], np.int8)          # signal at close 2
    c = np.array([10, 10, 10, 10, 10.0])
    o = np.array([10, 10, 10, 20, 20.0])                # price doubles overnight before the fill
    ret = strategy_returns(positions(state), execution_returns(c, o), np.zeros(5), cost_bps=0)
    assert np.isclose(np.prod(1 + ret), 1.0)            # bought at 20, still 20


def test_later_opens_do_not_change_returns_up_to_the_first_held_day():
    rng = np.random.default_rng(3)
    c = 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, 800))
    o = np.r_[c[0], c[:-1] * (1 + rng.normal(0, 0.003, 799))]
    v = make_grid((10,), (50,), ("SMA",))
    pos = grid_positions(c, v, 300)[0]
    entries = np.where(np.diff(pos.astype(int)) == 1)[0] + 1      # first day held
    k = entries[0]
    o2 = o.copy()
    o2[k + 1:] *= 1.3                                              # later opens change; fill at open k-1 must not
    r1 = strategy_returns(pos, execution_returns(c, o), np.zeros(800), 0)
    r2 = strategy_returns(pos, execution_returns(c, o2), np.zeros(800), 0)
    np.testing.assert_array_equal(r1[: k + 1], r2[: k + 1])


def test_evaluate_grid_open_matches_manual():
    rng = np.random.default_rng(4)
    T = 1500
    c = 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, T))
    o = np.r_[c[0], c[:-1] * (1 + rng.normal(0, 0.004, T - 1))]
    rf = np.full(T, 1e-4)
    v = make_grid((10, 20), (50, 100))
    res, _ = evaluate_grid(c[None], rf[None], v, 300, 5, open_=o[None])
    pos = grid_positions(c, v, 300)
    for j in range(len(v)):
        ret = strategy_returns(pos[j], execution_returns(c, o), rf, 5)
        assert np.isclose(res["cagr"][0, j], cagr(ret[302:]))
    res_close, _ = evaluate_grid(c[None], rf[None], v, 300, 5)
    assert not np.allclose(res["cagr"], res_close["cagr"])


def test_bootstrap_with_open_rebuilds_gaps():
    rng = np.random.default_rng(5)
    r_pool = np.array([0.01, -0.02, 0.03])
    gap_pool = np.array([0.001, -0.002, 0.004])
    c, o, rf = bootstrap_paths_with_open(r_pool, gap_pool, np.full(3, 1e-4), 200, 4, 5, 50.0, rng)
    assert c.shape == o.shape == rf.shape == (4, 200)
    gaps = o[:, 1:] / c[:, :-1] - 1
    rets = c[:, 1:] / c[:, :-1] - 1
    for g, r in zip(gaps.ravel(), rets.ravel()):          # each day's gap and return come from the same pool row
        k = int(np.argmin(np.abs(r_pool - r)))
        assert np.isclose(g, gap_pool[k])


def test_load_series_with_open(tmp_path):
    idx = pd.bdate_range("2020-01-01", periods=5)
    pd.DataFrame({"Open": [1.00001, 2, 3, 4, 5], "Close": [1, 2, 3, 4, 5]}, index=idx).to_csv(tmp_path / "X.csv")
    pd.DataFrame({"Close": [5.0] * 5}, index=idx).to_csv(tmp_path / "IRX.csv")
    s = load_series(tmp_path / "X.csv", tmp_path / "IRX.csv", with_open=True)
    assert s.open is not None and s.open[0] == 1.0          # rounded to 4 decimals
    assert load_series(tmp_path / "X.csv", tmp_path / "IRX.csv").open is None
