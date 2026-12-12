"""Post-decision diagnostics on the holdout (descriptive; the holdout is not re-evaluated and the decision
stands). Uses the registered candidates, positions and window exactly as scripts/run_holdout.py.

  1. Rotation benchmark. The registered random-timing benchmark shuffles each member rule's spells
     independently, so the ensemble's random counterpart averages 26 unrelated paths and is smoother than
     the real ensemble, and the fixed rule on SPY admits few distinct arrangements. Here the candidate's
     own aggregate weight series w_t over the holdout is rotated circularly by every offset from 63 days to
     the window length minus 63 days. This keeps the correlation between member rules, the distribution
     of the weight and the number of trades (up to the wrap-around point), and moves only the timing.
  2. Registered expectation (e): the share of any advantage due to interest earned while in cash,
     assessed on the holdout by re-running each candidate with cash earning nothing.

Run from the project root:  .venv/bin/python scripts/holdout_diagnostics.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_holdout as rh  # noqa: E402
from mastudy.backtest import execution_returns, strategy_returns  # noqa: E402
from mastudy.grid import grid_positions  # noqa: E402
from mastudy.study import load_full_panel  # noqa: E402
from mastudy.walkforward import ensemble_position  # noqa: E402

MARGIN = 63


def main():
    P = load_full_panel(ROOT / "data/raw", opening_holdout=True)      # post-decision read
    h0 = int(np.searchsorted(P.dates, pd.Timestamp("2021-01-01"))) - 1
    H = slice(h0 + 1, None)                                            # registered window
    HOLD = json.loads((ROOT / "reports/holdout/results.json").read_text())
    out = {}
    for a, name in enumerate(P.assets):
        r = execution_returns(P.close[a], P.open[a])
        pos = grid_positions(P.close[a], rh.V, P.s0).astype(float)
        cands = {"Fixed SMA 50/200": pos[rh.FIXED], "Ensemble": ensemble_position(pos, rh.ALL_IDX)}
        out[name] = {}
        for cname, p in cands.items():
            ret = strategy_returns(p, r, P.rf, rh.COST)
            st = rh.window_stats(ret[H], r[H], P.rf[H])
            w = p[H]
            L = len(w)
            offs = np.arange(MARGIN, L - MARGIN + 1)
            roll = (np.arange(L)[None, :] - offs[:, None]) % L
            rr = rh.random_returns(w[roll], p[h0], r[H], P.rf[H])
            rot_red = 1 - rh.max_dd(rr) / st["bh_maxdd"]
            nocash = rh.window_stats(strategy_returns(p, r, P.rf, rh.COST, cash=False)[H], r[H], P.rf[H])
            out[name][cname] = dict(
                dd_reduction=st["dd_reduction"], sharpe_diff=st["sharpe_diff"], cagr_shortfall=st["cagr_shortfall"],
                registered_random_pct=HOLD[name][cname]["random_pct"],
                rotation_pct=float((rot_red < st["dd_reduction"]).mean()),
                rotation_p=float((1 + (rot_red >= st["dd_reduction"]).sum()) / (len(offs) + 1)),
                rotation_median=float(np.median(rot_red)), n_rotations=int(len(offs)),
                nocash_sharpe_diff=nocash["sharpe_diff"], nocash_cagr_shortfall=nocash["cagr_shortfall"],
                invested=float(w.mean()))
    (ROOT / "reports" / "holdout" / "diagnostics.json").write_text(json.dumps(out, indent=1))

    n = next(iter(next(iter(out.values())).values()))["n_rotations"]
    L = ["# Holdout diagnostics (post-decision, descriptive)", "",
         "The registered decision (0 of 10 approved) is unchanged; these numbers use the registered candidates and "
         "window and do not re-evaluate the holdout.", "",
         f"**Rotation benchmark.** Each candidate's own weight series over the holdout, rotated circularly by every offset "
         f"from {MARGIN} days to the window length minus {MARGIN} days ({n:,} rotations). It keeps the correlation between "
         "the ensemble's member rules, which the registered benchmark (independent shuffles of each member) does not. "
         "Percentile = share of rotations with a smaller drawdown reduction.", "",
         "**No cash interest** (registered expectation (e)): the same candidate with cash earning nothing.", "",
         "| Fund | Candidate | DD cut | Registered random pct | Rotation pct | Rotation median DD cut | Sharpe diff. | "
         "Sharpe diff., no cash | CAGR shortfall | CAGR shortfall, no cash |", "|---|---|---|---|---|---|---|---|---|---|"]
    for f, d in out.items():
        for c, x in d.items():
            L.append(f"| {f} | {c} | {x['dd_reduction']:.0%} | {x['registered_random_pct']:.1%} | {x['rotation_pct']:.1%} | "
                     f"{x['rotation_median']:.0%} | {x['sharpe_diff']:+.2f} | {x['nocash_sharpe_diff']:+.2f} | "
                     f"{100 * x['cagr_shortfall']:+.1f} pp | {100 * x['nocash_cagr_shortfall']:+.1f} pp |")
    allx = [x for d in out.values() for x in d.values()]
    L += ["", f"Rotation percentile above the registered {100 * rh.RANDOM_THRESHOLD:.1f}% threshold: "
          f"**{sum(x['rotation_pct'] > rh.RANDOM_THRESHOLD for x in allx)} of {len(allx)}**; above 95%: "
          f"**{sum(x['rotation_pct'] > 0.95 for x in allx)}**.", ""]
    (ROOT / "reports" / "holdout" / "diagnostics.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
