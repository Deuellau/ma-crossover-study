import numpy as np

from mastudy.backtest import daily_returns, strategy_returns
from mastudy.grid import evaluate_grid, grid_positions, make_grid
from mastudy.metrics import cagr, max_drawdown, sharpe


def test_daily_returns():
    np.testing.assert_allclose(daily_returns(np.array([100, 110, 99.0])), [0, 0.1, -0.1])


def test_round_trip_costs_twice():
    pos = np.array([0, 1, 1, 0, 0], float)
    r = np.zeros(5)
    rf = np.zeros(5)
    ret = strategy_returns(pos, r, rf, cost_bps=10)
    assert np.isclose(ret.sum(), -2 * 10 / 1e4)


def test_flat_earns_cash_only_when_enabled():
    pos = np.zeros(4)
    r = np.array([0, 0.05, -0.05, 0.02])
    rf = np.full(4, 1e-4)
    np.testing.assert_allclose(strategy_returns(pos, r, rf, 5, cash=True), rf)
    np.testing.assert_allclose(strategy_returns(pos, r, rf, 5, cash=False), 0)


def test_fractional_position():
    ret = strategy_returns(np.array([0.5, 0.5]), np.array([0.02, 0.02]), np.array([0.001, 0.001]), 0)
    np.testing.assert_allclose(ret, 0.5 * 0.02 + 0.5 * 0.001)


def test_cagr_and_drawdown():
    ret = np.full(252 * 2, (1.1) ** (1 / 252) - 1)
    assert np.isclose(cagr(ret), 0.10)
    assert np.isclose(max_drawdown(np.array([0.0, 0.5, -0.5, 0.2])), -0.5)


def test_sharpe_zero_when_no_excess_volatility():
    rf = np.full(100, 1e-4)
    assert sharpe(rf.copy(), rf) == 0.0


def test_evaluate_grid_matches_manual_backtest():
    rng = np.random.default_rng(1)
    close = 100 * np.cumprod(1 + rng.normal(0.0004, 0.01, 1500))
    rf = np.full(1500, 1e-4)
    variants = make_grid((10, 20), (50, 100))
    s0 = 300
    res, bh = evaluate_grid(close[None], rf[None], variants, s0, cost_bps=5)
    pos = grid_positions(close, variants, s0)
    r = daily_returns(close)
    for j in range(len(variants)):
        ret = strategy_returns(pos[j], r, rf, 5)
        assert np.isclose(res["cagr"][0, j], cagr(ret[s0 + 2:]))
        assert np.isclose(res["sharpe_diff"][0, j], sharpe(ret[s0 + 2:], rf[s0 + 2:]) - bh["sharpe"][0])
