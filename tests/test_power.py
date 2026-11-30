import numpy as np

from mastudy.power import sharpe_diff_interval


def test_large_edge_has_lower_bound_above_zero():
    rng = np.random.default_rng(0)
    T = 252 * 6
    bench = rng.normal(0.0003, 0.01, T)
    strat = 0.7 * bench + rng.normal(0.0012, 0.005, T)  # correlated, much higher Sharpe
    point, lower = sharpe_diff_interval(strat, bench, np.zeros(T), rng, 0.005, n_boot=500)
    assert point > 0.5 and lower > 0


def test_identical_series_give_zero_difference():
    rng = np.random.default_rng(1)
    T = 252 * 6
    bench = rng.normal(0.0003, 0.01, T)
    point, lower = sharpe_diff_interval(bench.copy(), bench, np.zeros(T), rng, 0.05, n_boot=200)
    assert abs(point) < 1e-12 and abs(lower) < 1e-12


def test_no_edge_rarely_rejects():
    """With no true difference, the 5% lower bound should exceed zero only rarely."""
    rng = np.random.default_rng(2)
    T, hits = 252 * 6, 0
    cov = 1e-4 * np.array([[1, 0.7], [0.7, 1]])  # same mean and vol, correlation 0.7: true difference 0
    for _ in range(60):
        strat, bench = rng.multivariate_normal([0.0003, 0.0003], cov, T).T
        _, lower = sharpe_diff_interval(strat, bench, np.zeros(T), rng, 0.05, n_boot=300)
        hits += lower > 0
    assert hits / 60 < 0.15
