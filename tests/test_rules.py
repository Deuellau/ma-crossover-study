import numpy as np
import pandas as pd

from mastudy.rules import crossover_state_natural, month_ends, monthly_price_vs_ma_state, price_vs_ma_state
from mastudy.signals import positions, sma


def series(n=900, seed=0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2010-01-04", periods=n)
    return dates, 100 * np.cumprod(1 + rng.normal(0.0003, 0.012, n))


def test_month_ends():
    dates = pd.bdate_range("2021-01-25", "2021-03-03")
    assert [str(dates[i].date()) for i in month_ends(dates)] == ["2021-01-29", "2021-02-26", "2021-03-03"]


def test_price_vs_ma_matches_definition():
    dates, c = series()
    st = price_vs_ma_state(c, 250, 300)
    expect = (c > sma(c, 250)).astype(int)
    np.testing.assert_array_equal(st[300:], expect[300:])
    assert (st[:300] == 0).all()


def test_monthly_state_changes_only_at_month_ends_and_uses_that_close():
    dates, c = series()
    st = monthly_price_vs_ma_state(c, dates, 200, 300)
    me = set(month_ends(dates))
    changes = np.where(np.diff(st) != 0)[0] + 1
    assert len(changes) > 0 and all(t in me for t in changes)
    daily = (c > sma(c, 200)).astype(int)
    for t in month_ends(dates):
        if t >= 300:
            assert st[t] == daily[t]


def test_monthly_trade_fills_on_first_open_of_next_month():
    dates, c = series()
    st = monthly_price_vs_ma_state(c, dates, 200, 300)
    pos = positions(st)                       # position over interval open t-1 -> open t
    first_change = np.where(np.diff(pos) != 0)[0][0] + 1
    # the position is first held over the interval that starts at the open of the month's first day
    starts_at = dates[first_change - 1]
    assert starts_at.to_period("M") != dates[first_change - 2].to_period("M")


def test_no_lookahead():
    dates, c = series()
    c2 = c.copy()
    c2[600:] *= 0.5
    for f in (lambda x: price_vs_ma_state(x, 250, 300),
              lambda x: monthly_price_vs_ma_state(x, dates, 200, 300),
              lambda x: crossover_state_natural(x, 50, 200, 300)):
        np.testing.assert_array_equal(f(c)[:600], f(c2)[:600])


def test_natural_crossover_starts_in_its_current_state():
    dates, c = series()
    st = crossover_state_natural(c, 50, 200, 300)
    assert st[300] == int(sma(c, 50)[300] > sma(c, 200)[300])
