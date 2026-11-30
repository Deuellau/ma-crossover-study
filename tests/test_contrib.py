import numpy as np
import pandas as pd

from mastudy.contrib import downtrend_signals, growth_index, month_starts, simulate_plan


def setup(T=400, price=None, rf=0.0):
    dates = pd.bdate_range("2000-01-03", periods=T)
    close = np.full(T, 10.0) if price is None else price
    return dates, close, growth_index(np.full(T, rf))


def test_month_starts():
    dates = pd.bdate_range("2000-01-03", "2000-04-10")
    assert [str(dates[i].date()) for i in month_starts(dates)] == ["2000-01-03", "2000-02-01", "2000-03-01", "2000-04-03"]


def test_flat_price_zero_rate_keeps_contributions():
    dates, close, G = setup()
    days = month_starts(dates)[:12]
    for reserve, dep in [(0.0, False), (0.2, False), (0.2, True)]:
        out = simulate_plan(close, G, days, len(close) - 1, 1000, reserve, np.full(12, dep))
        assert np.isclose(out["wealth"][0], 12000)


def test_reserve_never_deployed_is_static_split():
    T = 300
    price = np.linspace(10, 20, T)
    dates, close, G = setup(T, price, rf=1e-4)
    days = month_starts(dates)[:10]
    out = simulate_plan(close, G, days, T - 1, 1000, 0.2, np.zeros(10, bool))
    stock = sum(800 / close[d] for d in days) * close[-1]
    cash = sum(200 * G[-1] / G[d] for d in days)
    assert np.isclose(out["wealth"][0], stock + cash)


def test_deploy_all_invests_the_whole_reserve():
    dates, close, G = setup()
    days = month_starts(dates)[:4]
    dep = np.array([False, False, False, True])
    out = simulate_plan(close, G, days, len(close) - 1, 1000, 0.2, dep)
    assert np.isclose(out["final_cash"][0], 0.0)


def test_spread_deploys_in_equal_tranches():
    dates, close, G = setup()
    days = month_starts(dates)[:6]
    dep = np.array([False, False, False, True, True, False])   # reserve 600 at the start of the run
    out = simulate_plan(close, G, days, len(close) - 1, 1000, 0.2, dep, spread=3)
    assert np.isclose(out["final_cash"][0], 600 - 2 * 200 + 200)  # two tranches of 200, then 200 saved


def test_vectorised_draws_match_single_runs():
    rng = np.random.default_rng(0)
    T = 500
    price = 10 * np.cumprod(1 + rng.normal(0.0003, 0.01, T))
    dates, close, G = setup(T, price, rf=5e-5)
    days = month_starts(dates)[:20]
    draws = rng.random((5, 20)) < 0.3
    batch = simulate_plan(close, G, days, T - 1, 1000, 0.2, draws, spread=6)["wealth"]
    single = [simulate_plan(close, G, days, T - 1, 1000, 0.2, d, spread=6)["wealth"][0] for d in draws]
    np.testing.assert_allclose(batch, single)


def test_signals_use_only_past_prices():
    rng = np.random.default_rng(1)
    c = 100 * np.cumprod(1 + rng.normal(0, 0.01, 600))
    base = downtrend_signals(c)
    c2 = c.copy()
    c2[400:] *= 0.5
    for k, v in downtrend_signals(c2).items():
        np.testing.assert_array_equal(v[:400], base[k][:400])
