"""Power of holdout criterion 1(a), on simulated data only.

Simulated markets are stationary block bootstraps of pre-2006 S&P 500 daily returns and
T-bill rates (exploration data, outside the study sample). On each path, a candidate's
returns are computed, a known Sharpe-ratio advantage over buy and hold is injected as a
constant daily return, and criterion 1(a) is applied to a holdout-length window.

Run from the project root:  .venv/bin/python scripts/power_analysis.py
"""
import json
from pathlib import Path

import numpy as np

from mastudy.backtest import daily_returns, strategy_returns
from mastudy.data import load_series
from mastudy.grid import Variant, grid_positions, make_grid
from mastudy.metrics import DAYS, sharpe
from mastudy.nulls import bootstrap_paths
from mastudy.power import sharpe_diff_interval
from mastudy.walkforward import ensemble_position

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "exploration" / "data"
OUT = ROOT / "reports"
OUT.mkdir(exist_ok=True)

SEED = 20261130
HOLDOUT_DAYS = 252 * 6          # 2021-01-01 to late 2026
WARMUP = 3 * 200 + 2            # EMA-200 warm-up plus execution delay
N_PATHS = 500
N_BOOT = 1000                   # registered analysis uses 2,000; 1,000 is ample for a power estimate
CI_BLOCK = 20
NULL_BLOCK = 10
COST = 5
EDGES = [0.0, 0.2, 0.4, 0.6]
TESTS = {"Bonferroni, 10 tests (registered)": 0.10 / 2 / 10, "Unadjusted 90% interval": 0.05}

VARIANTS = make_grid()          # the 26 study variants
SINGLE = VARIANTS.index(Variant("SMA", 50, 200))


def candidate_returns(close, rf):
    """Ensemble and a single long/flat variant (what walk-forward holds in any one year)."""
    r = daily_returns(close)
    pos = grid_positions(close, VARIANTS, start=WARMUP - 2)
    ens = strategy_returns(ensemble_position(pos, list(range(len(VARIANTS)))), r, rf, COST)
    single = strategy_returns(pos[SINGLE], r, rf, COST)
    w = slice(WARMUP, None)
    return {"Ensemble": ens[w], "Single variant": single[w]}, r[w], rf[w]


def main():
    rng = np.random.default_rng(SEED)
    ser = load_series(DATA / "GSPC.csv", DATA / "IRX.csv")
    s0 = ser.index_of("1960-01-01")
    r_pool = daily_returns(ser.close)[s0 + 1:]
    rf_pool = ser.rf[s0 + 1:]

    length = WARMUP + HOLDOUT_DAYS
    close, rf = bootstrap_paths(r_pool, rf_pool, length, N_PATHS, NULL_BLOCK, 100.0, rng)
    paths = [candidate_returns(close[i], rf[i]) for i in range(N_PATHS)]

    results = {}
    for cand in ["Ensemble", "Single variant"]:
        S = np.array([p[0][cand] for p in paths])
        B = np.array([p[1] for p in paths])
        RF = np.array([p[2] for p in paths])
        base = sharpe(S, RF) - sharpe(B, RF)                      # Sharpe difference with no injected edge
        vol = (S - RF).std(-1, ddof=1)
        corr = float(np.mean([np.corrcoef(S[i], B[i])[0, 1] for i in range(N_PATHS)]))
        rows = []
        for edge in EDGES:
            # constant daily add-on so each path's expected Sharpe difference equals `edge`
            delta = (edge - base.mean()) * vol / np.sqrt(DAYS)
            hits = {k: 0 for k in TESTS}
            realised = []
            for i in range(N_PATHS):
                s = S[i] + delta[i]
                for name, q in TESTS.items():
                    point, lower = sharpe_diff_interval(s, B[i], RF[i], rng, q, N_BOOT, CI_BLOCK)
                    hits[name] += lower > 0
                realised.append(point)
            rows.append(dict(edge=edge, mean_realised=float(np.mean(realised)),
                             **{name: hits[name] / N_PATHS for name in TESTS}))
            print(f"{cand:15s} edge {edge:.1f}: " + "  ".join(f"{n.split(',')[0]} {hits[n] / N_PATHS:.1%}" for n in TESTS))
        results[cand] = dict(mean_corr_with_bh=corr, baseline_sharpe_diff=float(base.mean()),
                             sd_of_estimate=float(base.std()), rows=rows)
        print(f"{cand}: corr with B&H {corr:.2f}, null Sharpe diff {base.mean():+.3f} (sd {base.std():.3f})")

    meta = dict(seed=SEED, holdout_days=HOLDOUT_DAYS, paths=N_PATHS, boot=N_BOOT, ci_block=CI_BLOCK,
                null_block=NULL_BLOCK, cost_bps=COST, pool="S&P 500 index daily returns 1960-2005 with ^IRX")
    (OUT / "power_analysis.json").write_text(json.dumps(dict(meta=meta, results=results), indent=2))


if __name__ == "__main__":
    main()
