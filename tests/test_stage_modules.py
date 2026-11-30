import numpy as np
import pandas as pd
import pytest

from mastudy.events import benjamini_hochberg, benjamini_yekutieli, entry_days, event_test, forward_returns
from mastudy.metrics import round_trips, whipsaws
from mastudy.nulls import bootstrap_panel
from mastudy.pbo import pbo
from mastudy.regimes import crash_episodes, exit_lag, regime_labels, trend_up, vol_high
from mastudy.simulate import gbm_joint, jump_diffusion, markov_switching, ou_price
from mastudy.study import load_development_panel


# ---------- events ----------
def test_forward_returns_start_at_next_open():
    o = np.array([10, 11, 12, 13, 14.0])
    f = forward_returns(o, 2)
    assert np.isclose(f[0], 13 / 11 - 1) and np.isclose(f[1], 14 / 12 - 1)
    assert np.isnan(f[2:]).all()


def test_entry_days():
    assert entry_days(np.array([0, 1, 1, 0, 1])).tolist() == [False, True, False, False, True]


def test_event_test_detects_real_signal_and_not_noise():
    rng = np.random.default_rng(0)
    T = 3000
    f = rng.normal(0, 0.02, T)
    ev = np.zeros(T, bool)
    ev[rng.choice(T, 60, replace=False)] = True
    noise = event_test(f, ev, 0, T, rng, n_boot=500)
    f2 = f.copy()
    f2[ev] += 0.03
    signal = event_test(f2, ev, 0, T, rng, n_boot=500)
    assert signal["p_excess"] < 0.01 and signal["excess"] > 0.02
    assert noise["p_excess"] > 0.01


def test_bh_and_by():
    p = np.array([0.001, 0.009, 0.04, 0.2, np.nan])
    assert benjamini_hochberg(p, 0.05).tolist() == [True, True, False, False, False]
    assert benjamini_yekutieli(p, 0.05).sum() <= benjamini_hochberg(p, 0.05).sum()


# ---------- round trips ----------
def test_round_trips_and_whipsaws():
    pos = np.array([0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1])
    r = np.array([0, -0.01, -0.01, 0, 0, 0.02, 0.01, 0.0, 0, 0.05, 0.05])
    trips = round_trips(pos, r)
    assert [(a, n) for a, n, _ in trips] == [(1, 2), (5, 3)]  # last trip still open, not counted
    assert np.isclose(trips[0][2], 0.99 * 0.99 - 1)
    assert whipsaws(pos, r) == 1


# ---------- regimes ----------
def test_trend_and_vol_labels_use_past_data_only():
    rng = np.random.default_rng(1)
    c = 100 * np.cumprod(1 + rng.normal(0.0003, 0.01, 1200))
    base = regime_labels(c)
    c2 = c.copy()
    c2[900:] *= 3
    np.testing.assert_array_equal(base[:900], regime_labels(c2)[:900])
    assert (base[:252 + 62] == -1).all()  # undefined until trend and vol history exist
    assert np.isnan(trend_up(c)[:252]).all() and np.isnan(vol_high(c)[:300]).all()


def test_crash_episodes_and_exit_lag():
    c = np.array([100, 110, 100, 85, 80, 95, 111, 112.0])
    assert crash_episodes(c, 0.2) == [(1, 4)]
    state = np.array([1, 1, 1, 0, 0, 0, 1, 1])
    assert np.isclose(exit_lag(state, c, 1, 4), 85 / 110 - 1)
    assert exit_lag(np.zeros(8, int), c, 1, 4) is None
    assert np.isclose(exit_lag(np.ones(8, int), c, 1, 4), 80 / 110 - 1)


# ---------- nulls / pbo ----------
def test_bootstrap_panel_uses_same_dates_across_assets():
    rng = np.random.default_rng(2)
    N = 50
    r = np.vstack([np.arange(N) / 1e4, -np.arange(N) / 1e4])
    g = np.zeros((2, N))
    close, opens, rf = bootstrap_panel(r, g, np.zeros(N), 100, 3, 5, np.array([10.0, 20.0]), rng)
    rr = close[:, :, 1:] / close[:, :, :-1] - 1
    np.testing.assert_allclose(rr[:, 0], -rr[:, 1], atol=1e-12)   # asset 2's pool is the negative of asset 1's
    np.testing.assert_allclose(opens[:, :, 1:], close[:, :, :-1])  # zero gaps -> open equals previous close


def test_pbo_with_per_variant_benchmarks_matches_shared_benchmark():
    rng = np.random.default_rng(3)
    T, V = 252 * 8, 20
    bench = rng.normal(0.0003, 0.01, T)
    var = rng.normal(0.0003, 0.01, (V, T))
    a = pbo(var, bench, np.zeros(T))
    b = pbo(var, np.tile(bench, (V, 1)), np.zeros(T))
    assert a["pbo"] == b["pbo"]


# ---------- simulators ----------
def test_simulators_shapes_and_properties():
    rng = np.random.default_rng(4)
    j = gbm_joint(np.zeros(2), np.array([0.01, 0.01]), np.array([[1, 0.9], [0.9, 1]]), 2000, 4, rng)
    assert j.shape == (4, 2, 2000)
    lr = np.diff(np.log(j), axis=2)
    assert np.corrcoef(lr[0, 0], lr[0, 1])[0, 1] > 0.85
    assert jump_diffusion(0, 0.01, 0.01, -0.1, 0.02, 500, 3, rng).shape == (3, 500)
    ou = ou_price(0.05, 0.01, 3000, 2, rng)
    assert np.abs(np.log(ou[:, -500:] / 100)).mean() < 0.1     # stays near its mean level
    c, s = markov_switching([0.001, -0.002], [0.01, 0.02], np.array([[0.99, 0.01], [0.02, 0.98]]), 1000, 2, rng)
    assert c.shape == s.shape == (2, 1000) and set(np.unique(s)) <= {0, 1}


# ---------- holdout guard ----------
def test_development_panel_rejects_nothing_after_2020(tmp_path):
    idx = pd.bdate_range("2019-06-01", "2021-03-01")
    for a in ["AAA", "BBB"]:
        pd.DataFrame({"Open": 1.0, "Close": 1.0}, index=idx).to_csv(tmp_path / f"{a}.csv")
    pd.DataFrame({"Close": 1.0}, index=idx).to_csv(tmp_path / "IRX.csv")
    p = load_development_panel(tmp_path, assets=("AAA", "BBB"))
    assert p.dates.max() <= pd.Timestamp("2020-12-31")
    assert p.close.shape == (2, len(p.dates))


def test_rank_ic_detects_relationship_and_not_noise():
    from mastudy.events import rank_ic
    rng = np.random.default_rng(9)
    s = np.cumsum(rng.normal(0, 1, 3000)) / 30        # persistent signal
    noise = rng.normal(0, 1, 3000)
    out_noise = rank_ic(s, noise, rng, n_boot=300, mean_block=100)
    out_sig = rank_ic(s, s * 0.5 + noise, rng, n_boot=300, mean_block=100)
    assert out_sig["ic"] > 0.15 and out_sig["lo"] > 0
    assert out_noise["lo"] < 0 < out_noise["hi"]


def test_full_panel_requires_explicit_flag(tmp_path):
    from mastudy.study import load_full_panel
    with pytest.raises(RuntimeError):
        load_full_panel(tmp_path, opening_holdout=False)
