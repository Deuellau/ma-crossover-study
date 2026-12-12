import numpy as np
import pandas as pd

from mastudy.events import best_event_edge
from mastudy.grid import Variant, make_grid
from mastudy.holdout import holdout_slice
from mastudy.metrics import calmar, holding_period, turnover
from mastudy.signals import crossover_state, positions, sma
from mastudy.sizing import vol_scale
from mastudy.weekly import DAY_TO_WEEK, week_ends, weekly_states, weekly_variant


# ---------- holdout window edges ----------
def test_holdout_slice_counts_no_interval_starting_before_the_holdout():
    dates = pd.bdate_range("2020-12-28", "2021-01-15")
    sl = holdout_slice(dates, "2021-01-01")
    first = sl.start                      # interval index t covers open[t-1] -> open[t]
    assert dates[first - 1] >= pd.Timestamp("2021-01-01")
    assert dates[first - 2] < pd.Timestamp("2021-01-01")   # the one before it would straddle


def test_registered_convention_included_the_straddling_interval():
    dates = pd.bdate_range("2020-12-28", "2021-01-15")
    h0 = int(np.searchsorted(dates, pd.Timestamp("2021-01-01"))) - 1   # as in run_holdout.py
    assert dates[h0 + 1 - 1] < pd.Timestamp("2021-01-01")               # its first interval began in 2020
    assert holdout_slice(dates, "2021-01-01").start == h0 + 2


def test_holdout_slice_when_start_is_a_trading_day_and_at_series_start():
    dates = pd.bdate_range("2021-01-04", periods=10)
    assert holdout_slice(dates, "2021-01-04").start == 1
    assert holdout_slice(dates, "2021-01-06").start == 3


# ---------- metrics ----------
def test_calmar_turnover_holding_period():
    ret = np.r_[np.full(252, 0.001), -0.2, np.full(251, 0.001)]
    assert np.isclose(calmar(ret), ((np.prod(1 + ret)) ** (252 / 504) - 1) / 0.2)
    pos = np.r_[np.zeros(10), np.ones(30), np.zeros(20), np.ones(30), np.zeros(162)]
    assert np.isclose(turnover(pos), 4 / (252 / 252))
    assert np.isclose(holding_period(pos), 30, rtol=0.02)
    assert np.isinf(holding_period(np.ones(100)))


# ---------- sizing ----------
def test_vol_scale_bounds_and_no_lookahead():
    rng = np.random.default_rng(0)
    c = 100 * np.cumprod(1 + rng.normal(0, 0.01, 1200) * np.r_[np.ones(800), 3 * np.ones(400)])
    w = vol_scale(c)
    assert (w <= 1).all() and (w > 0).all()
    assert (w[:300] == 1).all()                              # before enough history
    assert w[1000:].mean() < 0.7                             # scaled down when volatility triples
    c2 = c.copy()
    c2[900:] *= 1.5
    np.testing.assert_array_equal(w[:900], vol_scale(c2)[:900])


# ---------- weekly ----------
def test_week_ends_and_mapping():
    dates = pd.bdate_range("2021-01-04", "2021-01-22")
    assert [str(dates[i].date()) for i in week_ends(dates)] == ["2021-01-08", "2021-01-15", "2021-01-22"]
    assert weekly_variant(Variant("SMA", 50, 200)) == Variant("SMA", 10, 40)
    assert len({weekly_variant(v) for v in make_grid()}) == 26
    assert DAY_TO_WEEK[5] == 1


def test_weekly_state_changes_only_on_week_ends_and_matches_weekly_signal():
    rng = np.random.default_rng(1)
    dates = pd.bdate_range("2010-01-04", periods=1500)
    c = 100 * np.cumprod(1 + rng.normal(0.0003, 0.012, 1500))
    v = [Variant("SMA", 2, 10)]
    st = weekly_states(c, dates, v, 300)[0]
    we = set(week_ends(dates))
    changes = np.where(np.diff(st) != 0)[0] + 1
    assert len(changes) > 0 and all(t in we for t in changes)
    wi = week_ends(dates)
    wc = c[wi]
    expect = crossover_state(sma(wc, 2), sma(wc, 10), int(np.searchsorted(wi, 300)))
    np.testing.assert_array_equal(st[wi], expect)


def test_weekly_state_has_no_lookahead():
    rng = np.random.default_rng(2)
    dates = pd.bdate_range("2010-01-04", periods=1500)
    c = 100 * np.cumprod(1 + rng.normal(0.0003, 0.012, 1500))
    base = weekly_states(c, dates, make_grid(), 700)
    c2 = c.copy()
    c2[1200:] *= 0.5
    np.testing.assert_array_equal(base[:, :1200], weekly_states(c2, dates, make_grid(), 700)[:, :1200])


# ---------- event edge ----------
def test_best_event_edge_requires_min_events():
    f = np.r_[np.zeros(95), np.full(5, 0.1)]
    e = np.zeros((2, 100), bool)
    e[0, 99] = True                   # one huge event: ignored
    e[1, [10, 20, 30, 40, 96]] = True # five events, one hit
    out = best_event_edge(f, e, 0, 100, min_events=5)
    assert np.isclose(out, 0.1 / 5 - f.mean())
