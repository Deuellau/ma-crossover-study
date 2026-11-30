import json

import numpy as np
import pytest

from mastudy.holdout import (HoldoutAlreadyOpened, _spells, criterion_1, criterion_3, criterion_4,
                             direction_ok, matched_random_paths, record_access)


def test_access_is_recorded_once_and_refused_afterwards(tmp_path):
    log = tmp_path / "holdout" / "ACCESS.json"
    rec = record_access(log, "test")
    assert json.loads(log.read_text())["opened_at"] == rec["opened_at"]
    with pytest.raises(HoldoutAlreadyOpened):
        record_access(log, "second attempt")


def test_matched_random_keeps_time_in_market_trades_and_spell_lengths():
    rng = np.random.default_rng(0)
    pos = np.r_[np.ones(30), np.zeros(10), np.ones(5), np.zeros(40), np.ones(15)].astype(int)
    paths = matched_random_paths(pos, rng, 200)
    assert paths.shape == (200, len(pos))
    np.testing.assert_allclose(paths.mean(1), pos.mean())
    real = sorted(_spells(pos))
    for p in paths[:20]:
        assert sorted(_spells(p.astype(int))) == real   # same runs, possibly reordered
    assert len({tuple(p) for p in paths}) > 1            # timing actually varies


def test_matched_random_handles_never_and_always_invested():
    rng = np.random.default_rng(1)
    assert (matched_random_paths(np.ones(50, int), rng, 3) == 1).all()
    assert (matched_random_paths(np.zeros(50, int), rng, 3) == 0).all()


def test_criterion_1_routes():
    assert criterion_1(0.01, 0.0, 0.05, 0.0, 0.995)["a"]
    ok_b = criterion_1(-0.2, 0.35, 0.015, 0.999, 0.995)
    assert ok_b["b"] and ok_b["passed"]
    assert not criterion_1(-0.2, 0.35, 0.025, 0.999, 0.995)["passed"]   # gave up too much CAGR
    assert not criterion_1(-0.2, 0.35, 0.015, 0.99, 0.995)["passed"]    # not better than random enough
    assert not criterion_1(-0.2, 0.29, 0.0, 1.0, 0.995)["passed"]       # drawdown cut too small


def test_direction_and_other_criteria():
    assert direction_ok(0.01, 0.0) and direction_ok(-0.5, 0.30) and not direction_ok(-0.01, 0.29)
    r = criterion_3({"up/calm": 600, "down/volatile": 100}, {"up/calm": -0.04, "down/volatile": -0.30})
    assert r["passed"]                                    # big shortfall only in a short regime
    assert not criterion_3({"up/calm": 600}, {"up/calm": -0.06})["passed"]
    assert criterion_4(-0.25) and not criterion_4(-0.2501)
