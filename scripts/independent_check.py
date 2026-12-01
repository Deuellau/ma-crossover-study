"""Independent re-implementation of the fixed SMA 50/200 holdout numbers, using only pandas and
numpy (nothing from the mastudy package), compared with reports/holdout/results.json.

Reads holdout data after the decision, for verification only.
Run from the project root:  .venv/bin/python scripts/independent_check.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
ASSETS = ["SPY", "EEM", "TLT", "GLD", "DBC"]

frames = {a: pd.read_csv(RAW / f"{a}.csv", index_col=0, parse_dates=True)[["Open", "Close"]].round(4) for a in ASSETS}
cal = frames["DBC"].index
for a in ASSETS:
    cal = cal.intersection(frames[a].index)
irx = pd.read_csv(RAW / "IRX.csv", index_col=0, parse_dates=True)["Close"].reindex(cal).ffill().fillna(0.0)
rf = ((1 + irx / 100) ** (1 / 252) - 1).round(9)

scoring_start = cal[600]                           # 600 trading days of warm-up from the common start
first_hold = cal[cal >= "2021-01-01"][0]           # same window start as the registered run (see boundary_check)
stored = json.loads((ROOT / "reports/holdout/results.json").read_text())

print(f"{'asset':5s} {'metric':14s} {'independent':>12s} {'study code':>12s}")
worst = 0.0
for a in ASSETS:
    px = frames[a].reindex(cal)
    s50, s200 = px.Close.rolling(50).mean(), px.Close.rolling(200).mean()
    above = (s50 > s200).astype(int)
    above[cal < scoring_start] = 0
    crossed = (above.diff() != 0) & (cal > scoring_start)
    state = above.where(crossed.cumsum() > 0, 0)       # flat until the first crossover after the start
    pos = state.shift(2).fillna(0)                     # signal at close t, fill at open t+1
    r = px.Open.pct_change().fillna(0)                 # open-to-open interval returns
    ret = pos * r + (1 - pos) * rf - 0.0005 * pos.diff().abs().fillna(pos)
    w = cal >= first_hold
    ex, exb = (ret - rf)[w], (r - rf)[w]
    yrs = w.sum() / 252
    eq, eqb = (1 + ret[w]).cumprod(), (1 + r[w]).cumprod()
    mine = dict(sharpe_diff=ex.mean() / ex.std() * np.sqrt(252) - exb.mean() / exb.std() * np.sqrt(252),
                cagr=eq.iloc[-1] ** (1 / yrs) - 1, maxdd=(eq / eq.cummax() - 1).min(),
                bh_maxdd=(eqb / eqb.cummax() - 1).min())
    theirs = stored[a]["Fixed SMA 50/200"]
    for k, v in mine.items():
        worst = max(worst, abs(v - theirs[k]))
        print(f"{a:5s} {k:14s} {v:12.6f} {theirs[k]:12.6f}")
print(f"\nLargest absolute difference: {worst:.2e}  ->  {'MATCH' if worst < 1e-9 else 'MISMATCH'}")
