import numpy as np

from mastudy.multitest import (bootstrap_sharpe_diffs, deflated_sharpe, expected_max_sharpe,
                               reality_check_and_spa, romano_wolf, sharpe_diffs)
from mastudy.pbo import pbo


def test_expected_max_sharpe_grows_with_trials_and_is_zero_for_one():
    assert expected_max_sharpe(1e-4, 1) == 0.0
    vals = [expected_max_sharpe(1e-4, n) for n in (2, 10, 100, 1000)]
    assert all(a < b for a, b in zip(vals, vals[1:]))
    # roughly sqrt(2 ln N) standard deviations for large N
    assert 0.8 < expected_max_sharpe(1.0, 1000) / np.sqrt(2 * np.log(1000)) < 1.05


def test_deflated_sharpe_falls_as_benchmark_rises():
    rng = np.random.default_rng(0)
    x = rng.normal(0.001, 0.01, 2500)
    lo = deflated_sharpe(x, 0.0)["dsr"]
    hi = deflated_sharpe(x, 0.08)["dsr"]
    assert lo > 0.95 and hi < lo
    assert abs(deflated_sharpe(rng.normal(0, 0.01, 2500), 0.0)["dsr"] - 0.5) < 0.45


def make(K=8, T=2000, edge_row=None, seed=1):
    rng = np.random.default_rng(seed)
    bench = rng.normal(0.0003, 0.01, T)
    strat = 0.6 * bench + 0.8 * rng.normal(0.0003, 0.01, (K, T))
    if edge_row is not None:
        strat[edge_row] += 0.0015
    return strat, np.tile(bench, (K, 1)), np.zeros(T), rng


def test_romano_wolf_finds_only_the_real_edge():
    strat, bench, rf, rng = make(edge_row=3)
    obs = sharpe_diffs(strat, bench, rf)
    boot = bootstrap_sharpe_diffs(strat, bench, rf, rng, n_boot=400)
    p = romano_wolf(obs, boot)
    assert p[3] < 0.05
    assert (np.delete(p, 3) > 0.05).all()


def test_romano_wolf_p_values_are_monotone_in_the_statistic():
    strat, bench, rf, rng = make()
    obs = sharpe_diffs(strat, bench, rf)
    boot = bootstrap_sharpe_diffs(strat, bench, rf, rng, n_boot=300)
    p = romano_wolf(obs, boot)
    t = obs / boot.std(0, ddof=1)
    order = np.argsort(-t)
    assert all(p[order[i]] <= p[order[i + 1]] + 1e-12 for i in range(len(p) - 1))


def test_reality_check_and_spa():
    strat, bench, rf, rng = make()
    noise = reality_check_and_spa(sharpe_diffs(strat, bench, rf),
                                  bootstrap_sharpe_diffs(strat, bench, rf, rng, n_boot=300), strat.shape[1])
    strat2, bench2, rf2, rng2 = make(edge_row=0)
    sig = reality_check_and_spa(sharpe_diffs(strat2, bench2, rf2),
                                bootstrap_sharpe_diffs(strat2, bench2, rf2, rng2, n_boot=300), strat2.shape[1])
    assert noise["rc_p"] > 0.05 and noise["spa_p"] > 0.05
    assert sig["rc_p"] < 0.05 and sig["spa_p"] < 0.05


def test_purged_pbo_matches_unpurged_at_zero_and_stays_near_half_on_noise():
    rng = np.random.default_rng(5)
    T, V = 2520, 30
    bench = rng.normal(0.0003, 0.01, T)
    var = rng.normal(0.0003, 0.01, (V, T))
    a = pbo(var, bench, np.zeros(T))
    assert a["pbo"] == pbo(var, bench, np.zeros(T), embargo=0)["pbo"]
    b = pbo(var, bench, np.zeros(T), embargo=20)
    assert 0.3 < b["pbo"] < 0.7
