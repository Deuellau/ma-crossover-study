import numpy as np
import pandas as pd
import pytest

from mastudy.signals import crossover_state, ema, positions, sma


@pytest.fixture
def prices():
    rng = np.random.default_rng(0)
    return 100 * np.cumprod(1 + rng.normal(0.0003, 0.01, 600))


@pytest.mark.parametrize("w", [2, 5, 20, 200])
def test_sma_matches_pandas(prices, w):
    expected = pd.Series(prices).rolling(w).mean().to_numpy()
    np.testing.assert_allclose(sma(prices, w), expected, rtol=1e-12, equal_nan=True)


@pytest.mark.parametrize("w", [2, 5, 20, 200])
def test_ema_matches_pandas(prices, w):
    expected = pd.Series(prices).ewm(span=w, adjust=False).mean().to_numpy()
    np.testing.assert_allclose(ema(prices, w), expected, rtol=1e-12)


def test_batched_sma_matches_single(prices):
    batch = np.vstack([prices, prices * 2])
    np.testing.assert_allclose(sma(batch, 20)[1], sma(prices * 2, 20), rtol=1e-9, equal_nan=True)


def test_state_flat_until_first_crossover():
    short = np.array([5, 5, 5, 3, 3, 6, 6, 6], float)
    long_ = np.full(8, 4.0)
    # short is above at the start, but the rule waits: down-cross at 3, up-cross at 5
    st = crossover_state(short, long_, start=0)
    assert st.tolist() == [0, 0, 0, 0, 0, 1, 1, 1]


def test_state_ignores_crossovers_before_start():
    short = np.array([3, 6, 6, 6, 6, 6], float)
    long_ = np.full(6, 4.0)
    assert crossover_state(short, long_, start=2).tolist() == [0] * 6


def test_tie_is_not_above():
    short = np.array([3, 4, 5, 4, 3], float)
    long_ = np.full(5, 4.0)
    # equal at t=1 is "not above"; the up-cross happens at t=2; equal at t=3 is a down-cross
    assert crossover_state(short, long_, start=0).tolist() == [0, 0, 1, 0, 0]


def test_tie_tolerance_absorbs_rounding():
    long_ = np.full(4, 0.3)
    short = np.array([0.1, 0.1 + 0.2, 0.3, 0.5])  # 0.1 + 0.2 = 0.30000000000000004
    assert crossover_state(short, long_, start=0).tolist() == [0, 0, 0, 1]


def test_positions_lag_two_days():
    st = np.array([0, 1, 1, 0, 0], np.int8)
    assert positions(st).tolist() == [0, 0, 0, 1, 1]


def test_no_lookahead(prices):
    """Changing the close on day k must not change any position on days <= k + 1."""
    s0, k = 250, 400
    base = positions(crossover_state(sma(prices, 10), sma(prices, 50), s0))
    bumped = prices.copy()
    bumped[k] *= 1.5
    alt = positions(crossover_state(sma(bumped, 10), sma(bumped, 50), s0))
    np.testing.assert_array_equal(base[: k + 2], alt[: k + 2])
