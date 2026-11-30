"""Growth-trend timing: exit to T-bills only when price < 200-day SMA AND unemployment is above
its 12-month average. Compared with buy and hold, the plain 200-day rule and random timing.

Rule fixed before running. Unemployment for month m usable from the 10th of month m+1
(robustness: one extra month). Data: S&P 500 index 1960-2005 (next-close fills) and SPY
1994-2020 with dividends (next-open fills). No data after 2020-12-31. 5 bps per side.

Run from the project root:  .venv/bin/python scripts/growth_trend.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.data import daily_cash_rate
from mastudy.macro import available_daily, circular_shifts, growth_trend_state, unemployment_rising
from mastudy.metrics import summarize
from mastudy.signals import positions, sma

ROOT = Path(__file__).resolve().parents[1]
CUTOFF = pd.Timestamp("2020-12-31")
COST, N_RANDOM, SEED = 5, 1000, 20261201
RECESSIONS = [("1960-04", "1961-02"), ("1969-12", "1970-11"), ("1973-11", "1975-03"), ("1980-01", "1980-07"),
              ("1981-07", "1982-11"), ("1990-07", "1991-03"), ("2001-03", "2001-11"), ("2007-12", "2009-06"),
              ("2020-02", "2020-04")]  # NBER, used only to label results


def read(path, col="Close"):
    return pd.read_csv(path, index_col=0, parse_dates=True)[col]


def irx():
    s = pd.concat([read(ROOT / "exploration/data/IRX.csv"), read(ROOT / "data/raw/IRX.csv")])
    return s[~s.index.duplicated()]


def load_gspc():
    c = read(ROOT / "exploration/data/GSPC.csv")
    return c.index, c.to_numpy(float).round(4), None, daily_cash_rate(irx(), c.index).to_numpy(), "1960-01-01"


def load_spy():
    a = pd.read_csv(ROOT / "exploration/data/SPY.csv", index_col=0, parse_dates=True)
    b = pd.read_csv(ROOT / "data/raw/SPY.csv", index_col=0, parse_dates=True)
    df = pd.concat([a, b[b.index <= CUTOFF]])
    assert df.index.max() <= CUTOFF and df.index.is_monotonic_increasing
    return (df.index, df.Close.to_numpy(float).round(4), df.Open.to_numpy(float).round(4),
            daily_cash_rate(irx(), df.index).to_numpy(), "1994-01-01")


def recession_overlap(dates, out):
    rec = np.zeros(len(dates), bool)
    for a, b in RECESSIONS:
        rec |= (dates >= pd.Timestamp(a)) & (dates <= pd.Timestamp(b) + pd.offsets.MonthEnd(0))
    return float(rec[out].mean()) if out.any() else float("nan")


def out_periods(pos, r, dates, lo):
    """Each spell out of the market: start, end, days, the asset's return while out."""
    rows, t, T = [], lo + 1, len(pos)
    while t < T:
        if pos[t] == 0 and pos[t - 1] == 1:
            b = t
            while b < T and pos[b] == 0:
                b += 1
            rows.append(dict(start=dates[t].date(), end=dates[min(b, T - 1)].date(), days=b - t,
                             missed=float(np.prod(1 + r[t:b]) - 1)))
            t = b
        t += 1
    return rows


def main():
    ur_m = read(ROOT / "exploration/data/fred/UNRATE.csv", "UNRATE")
    ur_m = ur_m[ur_m.index <= CUTOFF]
    rising_m = unemployment_rising(ur_m).astype(float)
    rng = np.random.default_rng(SEED)
    L = ["# Growth-trend timing", "",
         "**Rule (fixed before running):** be in T-bills when the price is below its 200-day SMA **and** the US unemployment "
         "rate is above its 12-month average; otherwise hold the index. Unemployment for a month is used from the 10th of the "
         "next month (after publication). Robustness: one extra month of delay. Signals at the close; fills at the next open "
         "(SPY) or next close (index, whose early opens are not real). 5 bps per side; T-bill interest while out. "
         "Unemployment is FRED's current (revised) series. No data after 2020-12-31.", "",
         "**Random timing** rotates the growth-trend position path by a random offset (1,000 draws), keeping the same time out "
         "and the same exit lengths but moving them to random dates.", ""]
    fig, axes = plt.subplots(2, 1, figsize=(11, 7))
    for ax, (name, loader) in zip(axes, (("S&P 500 price index, 1960–2005", load_gspc),
                                         ("SPY with dividends, 1994–2020", load_spy))):
        dates, close, opens, rf, start = loader()
        lo = int(np.searchsorted(dates, pd.Timestamp(start)))
        r = execution_returns(close, opens)
        sl = slice(lo + 2, None)
        below = (close >= sma(close, 200)).astype(np.int8)
        below[:lo] = 0
        plans = {"Buy and hold": np.ones(len(close))}
        plans["200-day rule"] = positions(below).astype(float)
        for extra, lab in ((0, "Growth-trend"), (1, "Growth-trend, extra month delay")):
            rising_d = available_daily(rising_m, dates, extra_months=extra)
            plans[lab] = positions(growth_trend_state(close, rising_d, lo)).astype(float)
        bh = summarize(r[sl], rf[sl])
        rows = []
        for lab, p in plans.items():
            ret = r if lab == "Buy and hold" else strategy_returns(p, r, rf, COST)
            s = summarize(ret[sl], rf[sl])
            spells = out_periods(p, r, dates, lo) if lab != "Buy and hold" else []
            out = p[sl] == 0
            rows.append(dict(plan=lab, cagr=s["cagr"], sharpe=s["sharpe"], diff=s["sharpe"] - bh["sharpe"], maxdd=s["maxdd"],
                             out=out.mean(), exits=len(spells), costly=sum(x["missed"] > 0 for x in spells),
                             rec=recession_overlap(dates[sl], out)))
            if lab == "Growth-trend":
                gt_spells = spells
                ax.plot(dates[sl], np.cumprod(1 + ret[sl]), lw=1.5, color="#257de0", label=lab)
            elif lab == "Buy and hold":
                ax.plot(dates[sl], np.cumprod(1 + ret[sl]), lw=1.3, color="#8b94a3", ls="--", label=lab)
            elif lab == "200-day rule":
                ax.plot(dates[sl], np.cumprod(1 + ret[sl]), lw=1.3, color="#f47230", label=lab)
        # random-timing control for the growth-trend rule
        sh = circular_shifts(plans["Growth-trend"], lo + 2, rng, N_RANDOM)
        rr = strategy_returns(sh, r, rf, COST)[:, sl]
        rs = summarize(rr, np.tile(rf[sl], (N_RANDOM, 1)))
        gt = rows[2]
        pct_sh = float((rs["sharpe"] - bh["sharpe"] < gt["diff"]).mean())
        pct_dd = float((rs["maxdd"] < gt["maxdd"]).mean())
        for a, b in RECESSIONS:
            if pd.Timestamp(a) >= dates[lo]:
                ax.axvspan(pd.Timestamp(a), pd.Timestamp(b) + pd.offsets.MonthEnd(0), color="#c9302f", alpha=0.08)
        ax.set_yscale("log"); ax.set_title(name + " (shaded: recessions)", fontsize=10); ax.legend(frameon=False, fontsize=8)

        L += [f"## {name}", "",
              "| Plan | CAGR | Sharpe | Sharpe vs B&H | Max drawdown | Time out | Exits | Exits that missed a rise | Time out spent in recessions |",
              "|---|---|---|---|---|---|---|---|---|"]
        for x in rows:
            L.append(f"| {x['plan']} | {x['cagr']:.2%} | {x['sharpe']:.2f} | {x['diff']:+.2f} | {x['maxdd']:.1%} | {x['out']:.0%} | "
                     f"{x['exits']} | {x['costly']} | {'' if np.isnan(x['rec']) else f'{x['rec']:.0%}'} |")
        L += ["", f"Random timing (same time out, random dates): growth-trend's Sharpe vs buy and hold beats **{pct_sh:.0%}** of "
              f"random draws, and its maximum drawdown is smaller than **{pct_dd:.0%}** of them. "
              f"Random-draw medians: Sharpe vs B&H {np.median(rs['sharpe'] - bh['sharpe']):+.2f}, max drawdown {np.median(rs['maxdd']):.1%}.", "",
              "Growth-trend exits:", "", "| Out from | Back in | Trading days | Index return while out |", "|---|---|---|---|"]
        for x in gt_spells:
            L.append(f"| {x['start']} | {x['end']} | {x['days']} | {x['missed']:+.1%} |")
        L.append("")
    fig.tight_layout(); fig.savefig(ROOT / "reports/figures/growth_trend.png", dpi=120)
    L += ["![Growth of $1](figures/growth_trend.png)", ""]
    (ROOT / "reports/growth_trend.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
