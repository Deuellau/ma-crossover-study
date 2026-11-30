import numpy as np
import pandas as pd

from mastudy.macro import available_daily, circular_shifts, growth_trend_state, unemployment_rising


def test_value_is_unavailable_before_release():
    monthly = pd.Series([5.0, 6.0], index=pd.to_datetime(["2000-03-01", "2000-04-01"]))
    dates = pd.bdate_range("2000-04-03", "2000-05-15")
    v = pd.Series(available_daily(monthly, dates), index=dates)
    assert np.isnan(v["2000-04-07"])              # March figure not yet published
    assert v["2000-04-10"] == 5.0                 # usable from the 10th of April
    assert v["2000-05-09"] == 5.0 and v["2000-05-10"] == 6.0


def test_extra_month_delay():
    monthly = pd.Series([5.0], index=pd.to_datetime(["2000-03-01"]))
    dates = pd.bdate_range("2000-04-03", "2000-05-15")
    v = pd.Series(available_daily(monthly, dates, extra_months=1), index=dates)
    assert np.isnan(v["2000-04-28"]) and v["2000-05-10"] == 5.0


def test_unemployment_rising():
    ur = pd.Series([5.0] * 12 + [6.0], index=pd.date_range("2000-01-01", periods=13, freq="MS"))
    r = unemployment_rising(ur)
    assert not r.iloc[11] and r.iloc[12]


def test_growth_trend_exits_only_when_both_conditions_hold():
    T = 400
    close = np.r_[np.full(300, 100.0), np.full(100, 90.0)]      # falls below its 200-day SMA at t=300
    rising = np.r_[np.zeros(350), np.ones(50)]                   # unemployment rising from t=350
    st = growth_trend_state(close, rising, start=210)
    assert st[299] == 1 and st[320] == 1                         # below trend, but economy fine: stay in
    assert st[360] == 0                                          # both: out


def test_circular_shift_preserves_time_out():
    rng = np.random.default_rng(0)
    pos = np.r_[np.zeros(100), np.ones(500), np.zeros(80), np.ones(820)]
    sh = circular_shifts(pos, 100, rng, 20)
    np.testing.assert_allclose(sh[:, 100:].mean(1), pos[100:].mean())
    assert (sh[:, :100] == 0).all()
