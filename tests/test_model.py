import numpy as np
import pandas as pd

from mastudy.model import monthly_rows, training_mask, walk_forward_loco


def toy_panel(seed=0, countries=("A", "B", "C"), years=range(1980, 2000)):
    rng = np.random.default_rng(seed)
    rows = []
    for c in countries:
        for y in years:
            for m in range(1, 13):
                x = rng.normal(size=4)
                rows.append(dict(country=c, month=pd.Timestamp(year=y, month=m, day=1), year=y,
                                 spread_50_200=x[0], price_vs_200=x[1], unemployment_gap=x[2], yield_curve=x[3],
                                 beat_cash=int(x[0] + 0.3 * rng.normal() > 0), ret=0.0, cash=0.0))
    return pd.DataFrame(rows)


def test_training_mask_excludes_own_country_future_and_last_december():
    df = toy_panel()
    m = training_mask(df, "A", 1990)
    used = df[m]
    assert (used.country != "A").all()
    assert used.month.max() == pd.Timestamp("1989-11-01")


def test_model_learns_a_real_relationship():
    df = walk_forward_loco(toy_panel(), 1990, 1999)
    test = df[df.year >= 1990]
    acc = ((test.p >= 0.5).astype(int) == test.beat_cash).mean()
    assert acc > 0.8
    assert (df.attrs["coefs"].spread_50_200 > 0).all()


def test_predictions_do_not_change_when_future_or_own_data_change():
    df = toy_panel()
    base = walk_forward_loco(df, 1990, 1990)
    alt = df.copy()
    alt.loc[(alt.year >= 1990) | (alt.country == "A"), "beat_cash"] = 1 - alt.loc[(alt.year >= 1990) | (alt.country == "A"), "beat_cash"]
    a = walk_forward_loco(alt, 1990, 1990)
    sel = (df.country == "A") & (df.year == 1990)
    np.testing.assert_allclose(base.loc[sel, "p"], a.loc[sel, "p"])


def test_monthly_rows_use_previous_close_and_next_month_return():
    dates = pd.bdate_range("2000-01-03", periods=400)
    close = np.linspace(100, 140, 400)
    rows = monthly_rows("X", dates, close, np.zeros(400), np.zeros(400), np.zeros(400))
    d = int(np.searchsorted(dates, pd.Timestamp("2000-11-01")))
    nxt = int(np.searchsorted(dates, pd.Timestamp("2000-12-01")))
    r = rows[rows.month == pd.Timestamp("2000-11-01")].iloc[0]
    assert np.isclose(r.ret, close[nxt] / close[d] - 1)
    s200 = close[d - 200:d].mean()
    assert np.isclose(r.price_vs_200, close[d - 1] / s200 - 1)
