import numpy as np
import pandas as pd
import pytest

from mastudy.backtest import daily_returns, strategy_returns
from mastudy.grid import grid_positions, make_grid
from mastudy.nulls import bootstrap_paths, stationary_bootstrap_indices
from mastudy.pbo import pbo
from mastudy.walkforward import ensemble_position, walk_forward


@pytest.fixture
def market():
    rng = np.random.default_rng(7)
    dates = pd.bdate_range("1990-01-01", periods=252 * 16)
    close = 100 * np.cumprod(1 + rng.normal(0.0003, 0.011, len(dates)))
    rf = np.full(len(dates), 1e-4)
    return dates, close, rf


def test_walk_forward_uses_only_past_data(market):
    """Rewriting every price from 2001 onward must not change the 2001 selection."""
    dates, close, rf = market
    variants = make_grid()
    s0 = 600
    pos = grid_positions(close, variants, s0)
    base = walk_forward(pos, daily_returns(close), rf, dates, s0, train_years=5)

    i = int(np.searchsorted(dates, pd.Timestamp("2001-01-01")))
    alt_close = close.copy()
    alt_close[i:] = alt_close[i - 1] * np.cumprod(1 + np.random.default_rng(99).normal(0, 0.02, len(dates) - i))
    alt_pos = grid_positions(alt_close, variants, s0)
    alt = walk_forward(alt_pos, daily_returns(alt_close), rf, dates, s0, train_years=5)

    pick = {s.test_year: s.variant for s in base.selections}
    alt_pick = {s.test_year: s.variant for s in alt.selections}
    assert pick[2001] == alt_pick[2001]


def test_walk_forward_stitches_selected_positions(market):
    dates, close, rf = market
    variants = make_grid()
    s0 = 600
    pos = grid_positions(close, variants, s0)
    res = walk_forward(pos, daily_returns(close), rf, dates, s0, train_years=5)
    years = dates.year.to_numpy()
    for sel in res.selections:
        days = years == sel.test_year
        np.testing.assert_array_equal(res.pos[days], pos[sel.variant, days])
    assert (res.pos[: res.oos_start] == 0).all()


def test_ensemble_is_average():
    pos = np.array([[0, 1, 1], [0, 0, 1]], np.int8)
    np.testing.assert_allclose(ensemble_position(pos, [0, 1]), [0, 0.5, 1])


def test_pbo_near_half_for_pure_noise():
    rng = np.random.default_rng(3)
    T, V = 252 * 10, 50
    bench = rng.normal(0.0003, 0.01, T)
    variants = rng.normal(0.0003, 0.01, (V, T))
    out = pbo(variants, bench, np.zeros(T), n_blocks=10)
    assert 0.3 < out["pbo"] < 0.7


def test_pbo_low_when_one_variant_has_real_edge():
    rng = np.random.default_rng(4)
    T, V = 252 * 10, 50
    bench = rng.normal(0.0003, 0.01, T)
    variants = rng.normal(0.0003, 0.01, (V, T))
    variants[0] += 0.002  # large persistent edge
    assert pbo(variants, bench, np.zeros(T), n_blocks=10)["pbo"] < 0.05


def test_bootstrap_indices_and_block_length():
    rng = np.random.default_rng(5)
    idx = stationary_bootstrap_indices(rng, 1000, 20000, 4, mean_block=10)
    assert idx.min() >= 0 and idx.max() < 1000
    continues = (np.diff(idx, axis=1) == 1) | ((idx[:, :-1] == 999) & (idx[:, 1:] == 0))
    assert 8 < 1 / (1 - continues.mean()) < 12


def test_bootstrap_paths_shape_and_start():
    rng = np.random.default_rng(6)
    close, rf = bootstrap_paths(np.full(100, 0.01), np.full(100, 1e-4), 50, 3, 10, 42.0, rng)
    assert close.shape == rf.shape == (3, 50)
    assert np.allclose(close[:, 0], 42.0) and np.allclose(close[:, 1], 42.42)
