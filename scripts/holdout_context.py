"""How typical was the holdout? Exploratory, run after the holdout decision.

The holdout is a single window of about six years, so its result carries sampling noise. This script
places it in context in two ways, for the five named rules (monthly 200-day SMA, daily 250-day SMA,
SMA 50/200, 20/200 and 50/100, each taking its natural position from the start):

  1. Rolling windows. Every window of the holdout's length in the S&P 500 index from 1960 to 2005
     (outside the study sample; step of 21 trading days) gives a Sharpe-ratio difference and a drawdown
     reduction against buy and hold. The holdout result on SPY is placed within that distribution.
  2. Intervals by period. Sharpe-ratio difference with a 90% bootstrap interval on the S&P 500
     1960-2005, SPY 2008-2020 and SPY 2021-2026. The upper end of the 1960-2005 interval is the largest
     advantage still consistent with 46 years of data.

The S&P 500 series is a price index without dividends, which favours rules that hold cash earning
interest; the 1960-2005 upper bounds are therefore generous to the rules.

Run from the project root:  .venv/bin/python scripts/holdout_context.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.data import load_series
from mastudy.holdout import holdout_slice
from mastudy.metrics import DAYS, max_drawdown
from mastudy.nulls import stationary_bootstrap_indices
from mastudy.rules import crossover_state_natural, monthly_price_vs_ma_state, price_vs_ma_state
from mastudy.signals import positions
from mastudy.study import load_full_panel

ROOT = Path(__file__).resolve().parents[1]
SEED, COST, N_BOOT, BLOCK, STEP = 20261205, 5, 2000, 20, 21
NAMED = ["Monthly SMA 200", "Daily SMA 250", "SMA 50/200", "SMA 20/200", "SMA 50/100"]


def rule_positions(close, dates, start):
    sts = [monthly_price_vs_ma_state(close, dates, 200, start), price_vs_ma_state(close, 250, start),
           crossover_state_natural(close, 50, 200, start), crossover_state_natural(close, 20, 200, start),
           crossover_state_natural(close, 50, 100, start)]
    return np.array([positions(s) for s in sts]).astype(float)          # (5, T)


def sharpe(ex):
    sd = ex.std(-1, ddof=1)
    return np.where(sd > 1e-12, ex.mean(-1) / np.where(sd > 1e-12, sd, 1) * np.sqrt(DAYS), 0.0)


def interval(ret, bench, rf, rng):
    """Point estimate and 5th / 95th bootstrap percentiles of Sharpe(ret) - Sharpe(bench)."""
    ex_s, ex_b = ret - rf, bench - rf
    idx = stationary_bootstrap_indices(rng, len(ret), len(ret), N_BOOT, BLOCK)
    d = sharpe(ex_s[idx]) - sharpe(ex_b[idx])
    return dict(point=float(sharpe(ex_s) - sharpe(ex_b)), lo=float(np.quantile(d, 0.05)),
                hi=float(np.quantile(d, 0.95)))


def main():
    rng = np.random.default_rng(SEED)
    P = load_full_panel(ROOT / "data/raw", opening_holdout=True)        # post-decision read
    hs = holdout_slice(P.dates, "2021-01-01")
    hold = slice(hs.start, len(P.dates))
    dev = slice(P.s0 + 2, hs.start - 1)
    W = hold.stop - hold.start
    a = P.assets.index("SPY")
    r_spy = execution_returns(P.close[a], P.open[a])
    R_spy = strategy_returns(rule_positions(P.close[a], P.dates, P.s0), r_spy, P.rf, COST)

    g = load_series(ROOT / "exploration/data/GSPC.csv", ROOT / "exploration/data/IRX.csv")
    gs = g.index_of("1960-01-01")
    r_g = execution_returns(g.close)
    R_g = strategy_returns(rule_positions(g.close, g.dates, gs), r_g, g.rf, COST)
    spx = slice(gs + 2, len(r_g))
    starts = np.arange(spx.start, spx.stop - W + 1, STEP)

    out = dict(meta=dict(window_days=W, n_windows=int(len(starts)), step=STEP, n_boot=N_BOOT, block=BLOCK,
                         spx_first=str(g.dates[spx.start].date()), spx_last=str(g.dates[spx.stop - 1].date()),
                         hold_first=str(P.dates[hold.start].date()), hold_last=str(P.dates[-1].date())),
               rules={})
    for k, name in enumerate(NAMED):
        win_sr = np.array([float(sharpe(R_g[k, s:s + W] - g.rf[s:s + W]) - sharpe(r_g[s:s + W] - g.rf[s:s + W]))
                           for s in starts])
        win_dd = np.array([float(1 - max_drawdown(R_g[k, s:s + W]) / max_drawdown(r_g[s:s + W])) for s in starts])
        h_sr = float(sharpe(R_spy[k, hold] - P.rf[hold]) - sharpe(r_spy[hold] - P.rf[hold]))
        h_dd = float(1 - max_drawdown(R_spy[k, hold]) / max_drawdown(r_spy[hold]))
        out["rules"][name] = dict(
            windows=dict(sharpe_diff=win_sr.round(4).tolist(), dd_red=win_dd.round(4).tolist(),
                         sharpe_median=float(np.median(win_sr)), sharpe_p10=float(np.quantile(win_sr, 0.10)),
                         sharpe_p90=float(np.quantile(win_sr, 0.90)), share_positive=float((win_sr > 0).mean())),
            holdout=dict(sharpe_diff=h_sr, dd_red=h_dd, sharpe_pct=float((win_sr < h_sr).mean()),
                         dd_pct=float((win_dd < h_dd).mean())),
            intervals={"S&P 500, 1960-2005": interval(R_g[k, spx], r_g[spx], g.rf[spx], rng),
                       "SPY, 2008-2020": interval(R_spy[k, dev], r_spy[dev], P.rf[dev], rng),
                       "SPY, 2021-2026": interval(R_spy[k, hold], r_spy[hold], P.rf[hold], rng)})
        print(name, "done")
    (ROOT / "reports" / "holdout_context.json").write_text(json.dumps(out, indent=1))

    m = out["meta"]
    L = ["# How typical was the holdout?", "",
         "**Exploratory, run after the holdout decision.** Rules take their natural position from the start; 5 bps per "
         "trade; T-bill interest while in cash. The S&P 500 series is a price index without dividends, which favours "
         "the rules.", "",
         f"## 1. Holdout result among {m['n_windows']} rolling {m['window_days']:,}-day windows of the S&P 500, "
         f"{m['spx_first'][:4]}–{m['spx_last'][:4]}", "",
         "Percentile = share of historical windows with a smaller value than SPY in the holdout.", "",
         "| Rule | Holdout Sharpe diff. | Percentile | Windows: median (10th–90th) | Windows positive | "
         "Holdout DD cut | Percentile |", "|---|---|---|---|---|---|---|"]
    for n, x in out["rules"].items():
        w, h = x["windows"], x["holdout"]
        L.append(f"| {n} | {h['sharpe_diff']:+.2f} | {h['sharpe_pct']:.0%} | {w['sharpe_median']:+.2f} "
                 f"({w['sharpe_p10']:+.2f} to {w['sharpe_p90']:+.2f}) | {w['share_positive']:.0%} | "
                 f"{h['dd_red']:.0%} | {h['dd_pct']:.0%} |")
    L += ["", "## 2. Sharpe-ratio difference with 90% interval, by period", "",
          f"Stationary block bootstrap, mean block {BLOCK} days, {N_BOOT:,} resamples.", "",
          "| Rule | S&P 500, 1960–2005 | SPY, 2008–2020 | SPY, 2021–2026 |", "|---|---|---|---|"]
    for n, x in out["rules"].items():
        L.append(f"| {n} | " + " | ".join(f"{v['point']:+.2f} ({v['lo']:+.2f} to {v['hi']:+.2f})"
                                          for v in x["intervals"].values()) + " |")
    his = [x["intervals"]["S&P 500, 1960-2005"]["hi"] for x in out["rules"].values()]
    L += ["", f"Largest advantage consistent with 1960–2005 (upper end of the 90% interval): "
          f"{min(his):+.2f} to {max(his):+.2f} across the five rules.", ""]
    (ROOT / "reports" / "holdout_context.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
