"""Exploratory test of five additional rules (not pre-registered; run after the holdout decision).

  1. Monthly 200-day SMA: at each month's last close, in if price > SMA200; trade at the next open.
  2. Daily 250-day SMA: in while close > SMA250; trade at the next open.
  3. SMA crossovers 50/200, 20/200, 50/100 (natural state from the start).

Periods: S&P 500 index 1960-2005 (outside the study sample; price only, next-close fills), the
development period 2008-2020 and the holdout 2021-2026 (descriptive only: already opened).
Settings as in the study: 5 bps per trade, T-bill interest while in cash.

Run from the project root:  .venv/bin/python scripts/extra_rules.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.data import load_series
from mastudy.holdout import _spells, holdout_slice, matched_random_paths
from mastudy.metrics import summarize
from mastudy.power import sharpe_diff_interval
from mastudy.rules import crossover_state_natural, monthly_price_vs_ma_state, price_vs_ma_state
from mastudy.signals import positions
from mastudy.study import load_full_panel

ROOT = Path(__file__).resolve().parents[1]
SEED, COST, N_BOOT, BLOCK, N_RANDOM = 20261203, 5, 2000, 20, 1000
RULES = ["Monthly SMA 200", "Daily SMA 250", "SMA 50/200", "SMA 20/200", "SMA 50/100"]
N_TESTS = len(RULES) * 5           # per period, for the Bonferroni note


def states(close, dates, start):
    return {
        "Monthly SMA 200": monthly_price_vs_ma_state(close, dates, 200, start),
        "Daily SMA 250": price_vs_ma_state(close, 250, start),
        "SMA 50/200": crossover_state_natural(close, 50, 200, start),
        "SMA 20/200": crossover_state_natural(close, 20, 200, start),
        "SMA 50/100": crossover_state_natural(close, 50, 100, start),
    }


def max_dd(ret):
    eq = np.cumprod(1 + ret, axis=-1)
    return (eq / np.maximum.accumulate(eq, axis=-1) - 1).min(-1)


def evaluate(r, rf, pos, sl, rng):
    ret = strategy_returns(pos, r, rf, COST)
    s, b = summarize(ret[sl], rf[sl]), summarize(r[sl], rf[sl])
    point, lo90 = sharpe_diff_interval(ret[sl], r[sl], rf[sl], rng, 0.05, N_BOOT, BLOCK)
    _, lo_adj = sharpe_diff_interval(ret[sl], r[sl], rf[sl], rng, 0.10 / 2 / N_TESTS, N_BOOT, BLOCK)
    dd_red = 1 - s["maxdd"] / b["maxdd"]
    p = pos[sl].astype(int)
    paths = matched_random_paths(p, rng, N_RANDOM)
    prev = pos[sl.start - 1]
    dp = np.abs(np.diff(paths, axis=1, prepend=np.full((N_RANDOM, 1), prev)))
    rr = paths * r[sl] + (1 - paths) * rf[sl] - COST / 1e4 * dp
    rand_red = 1 - max_dd(rr) / b["maxdd"]
    return dict(cagr=float(s["cagr"]), bh_cagr=float(b["cagr"]), sharpe_diff=float(point), lower90=float(lo90),
                lower_bonf=float(lo_adj), maxdd=float(s["maxdd"]), bh_maxdd=float(b["maxdd"]), dd_red=float(dd_red),
                random_pct=float((rand_red < dd_red).mean()), invested=float(p.mean()),
                entries=int(((p[1:] == 1) & (p[:-1] == 0)).sum()), spells=len(_spells(p)))


def main():
    rng = np.random.default_rng(SEED)
    out = {}
    # S&P 500 index, 1960-2005: outside the study sample
    g = load_series(ROOT / "exploration/data/GSPC.csv", ROOT / "exploration/data/IRX.csv")
    gs = g.index_of("1960-01-01")
    r = execution_returns(g.close)
    sl = slice(gs + 2, None)
    out["S&P 500 index, 1960-2005"] = {"S&P 500": {k: evaluate(r, g.rf, positions(st).astype(float), sl, rng)
                                                   for k, st in states(g.close, g.dates, gs).items()}}
    # Study ETFs (post-decision read of the full snapshot)
    P = load_full_panel(ROOT / "data/raw", opening_holdout=True)
    hs = holdout_slice(P.dates, "2021-01-01")
    periods = {"Development, 2008-2020": slice(P.s0 + 2, hs.start - 1),
               "Holdout, 2021-2026 (descriptive)": hs}
    for name, sl in periods.items():
        out[name] = {}
        for a, asset in enumerate(P.assets):
            r = execution_returns(P.close[a], P.open[a])
            out[name][asset] = {k: evaluate(r, P.rf, positions(st).astype(float), sl, rng)
                                for k, st in states(P.close[a], P.dates, P.s0).items()}
        print(name, "done")

    (ROOT / "reports" / "extra_rules.json").write_text(json.dumps(out, indent=1))
    L = ["# Additional rules: monthly 200-day, daily 250-day and three SMA crossovers", "",
         "**Exploratory, not pre-registered, and run after the holdout decision.** The 1960–2005 S&P 500 and the "
         "2008–2020 development data are the informative periods; 2021–2026 had already been opened and is shown for "
         "description only. Rules take their natural position from the start (no wait for a fresh crossover). Trades fill "
         "at the next open (next close for the 1960–2005 index, whose early opens are not real), 5 bps per trade, "
         "T-bill interest while in cash.", "",
         f"Columns: Sharpe-ratio difference vs buy and hold with its 90% bootstrap lower bound (block {BLOCK} days, "
         f"{N_BOOT:,} resamples) and the lower bound Bonferroni-adjusted for {N_TESTS} tests; drawdown reduction; the share "
         f"of {N_RANDOM:,} matched random-timing paths (same trades and holding periods, random dates) with a smaller "
         "drawdown reduction; CAGR (buy and hold); share of days invested; number of entries.", ""]
    for period, assets in out.items():
        L += [f"## {period}", "", "| Fund | Rule | Sharpe vs B&H | 90% lower | Adj. lower | DD cut | Random pct | CAGR (B&H) | Invested | Entries |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for asset, rules in assets.items():
            for k, x in rules.items():
                L.append(f"| {asset} | {k} | {x['sharpe_diff']:+.2f} | {x['lower90']:+.2f} | {x['lower_bonf']:+.2f} | "
                         f"{x['dd_red']:.0%} | {x['random_pct']:.1%} | {x['cagr']:.1%} ({x['bh_cagr']:.1%}) | "
                         f"{x['invested']:.0%} | {x['entries']} |")
        allx = [x for rules in assets.values() for x in rules.values()]
        L += ["", f"Summary: Sharpe difference positive in **{sum(x['sharpe_diff'] > 0 for x in allx)} of {len(allx)}**; "
              f"90% lower bound above zero in **{sum(x['lower90'] > 0 for x in allx)}**; Bonferroni-adjusted lower bound "
              f"above zero in **{sum(x['lower_bonf'] > 0 for x in allx)}**; drawdown cut of at least 30% in "
              f"**{sum(x['dd_red'] >= 0.30 for x in allx)}**, of which beating 95% of random timing: "
              f"**{sum(x['dd_red'] >= 0.30 and x['random_pct'] > 0.95 for x in allx)}**.", ""]
    (ROOT / "reports" / "extra_rules.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
