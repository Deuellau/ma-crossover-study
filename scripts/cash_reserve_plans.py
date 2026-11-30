"""Monthly $1,000 contributions: invest everything (DCA) vs keep $200 in T-bills and deploy the
reserve in downtrends. Rolling windows; no holdout data (SPY is cut at 2020-12-31).

Run from the project root:  .venv/bin/python scripts/cash_reserve_plans.py
Writes reports/cash_reserve_plans.md and reports/figures/cash_reserve_plans.png.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from mastudy.contrib import downtrend_signals, growth_index, month_starts, simulate_plan
from mastudy.data import daily_cash_rate

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"
(OUT / "figures").mkdir(parents=True, exist_ok=True)
CUTOFF = pd.Timestamp("2020-12-31")
MONTHLY, RESERVE, N_RANDOM, SEED = 1000.0, 0.2, 200, 20261130


def load_spy():
    a = pd.read_csv(ROOT / "exploration/data/SPY.csv", index_col=0, parse_dates=True)["Close"]
    b = pd.read_csv(ROOT / "data/raw/SPY.csv", index_col=0, parse_dates=True)["Close"]
    b = b[b.index <= CUTOFF]
    px = pd.concat([a, b])
    assert px.index.max() <= CUTOFF and px.index.is_monotonic_increasing and not px.index.duplicated().any()
    irx = pd.concat([pd.read_csv(ROOT / "exploration/data/IRX.csv", index_col=0, parse_dates=True)["Close"],
                     pd.read_csv(ROOT / "data/raw/IRX.csv", index_col=0, parse_dates=True)["Close"]])
    irx = irx[~irx.index.duplicated()]
    return px, daily_cash_rate(irx, px.index)


def load_gspc():
    px = pd.read_csv(ROOT / "exploration/data/GSPC.csv", index_col=0, parse_dates=True)["Close"]
    irx = pd.read_csv(ROOT / "exploration/data/IRX.csv", index_col=0, parse_dates=True)["Close"]
    return px, daily_cash_rate(irx, px.index)


DATASETS = {
    "SPY with dividends, 10-year windows starting 1994–2011": dict(load=load_spy, first="1994-01-01", years=10),
    "S&P 500 price index, 20-year windows starting 1961–1986": dict(load=load_gspc, first="1961-01-01", years=20),
}


def run(name, meta, rng):
    px, rf = meta["load"]()
    close, dates = px.to_numpy(float), px.index
    G = growth_index(rf.to_numpy(float))
    signals = downtrend_signals(close)
    ms = month_starts(dates)
    ms = ms[dates[ms] >= pd.Timestamp(meta["first"])]
    n = 12 * meta["years"]
    rows = []
    for w in range(len(ms) - n):
        days, end = ms[w:w + n], ms[w + n]
        dca = simulate_plan(close, G, days, end, MONTHLY, 0.0, np.zeros(n, bool))["wealth"][0]
        static = simulate_plan(close, G, days, end, MONTHLY, RESERVE, np.zeros(n, bool))["wealth"][0]
        row = dict(start=dates[days[0]], dca=dca, static=static / dca)
        for sname, flag in signals.items():
            dep = flag[days - 1]  # previous day's close
            for spread, label in ((1, "all at once"), (6, "over 6 months")):
                row[(sname, label)] = simulate_plan(close, G, days, end, MONTHLY, RESERVE, dep, spread)["wealth"][0] / dca
            # random control: same number of deployment months, random timing
            k = int(dep.sum())
            draws = np.zeros((N_RANDOM, n), bool)
            for i in range(N_RANDOM):
                draws[i, rng.choice(n, k, replace=False)] = True
            row[(sname, "random")] = float(np.mean(
                simulate_plan(close, G, days, end, MONTHLY, RESERVE, draws, 1)["wealth"]) / dca)
            row[(sname, "share")] = float(dep.mean())
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    rng = np.random.default_rng(SEED)
    L = ["# Monthly contributions with a cash reserve", "",
         "Each month $1,000 is contributed on the first trading day and bought at that day's close. "
         "**DCA** invests all of it. **Reserve plans** invest $800 and put $200 in T-bills, except in months when a "
         "downtrend signal (read from the previous close) is on: then the full $1,000 is invested and the reserve is "
         "deployed, either all at once or in six equal monthly tranches. **Random timing** deploys the reserve in the "
         "same number of months as the signal, at random (average of 200 draws). **Static 80/20** never deploys. "
         "Results are ending wealth relative to DCA over rolling windows, one starting each month. No costs or taxes. "
         "No data after 2020-12-31 is used.", ""]
    figs = []
    for name, meta in DATASETS.items():
        df = run(name, meta, rng)
        sigs = list(downtrend_signals(np.ones(300)).keys())
        L += [f"## {name}", "", f"{len(df)} windows. DCA median ending wealth: ${df.dca.median():,.0f} "
              f"from ${MONTHLY * 12 * meta['years']:,.0f} contributed.", "",
              "| Plan | Median vs DCA | Worst | Best | Windows beating DCA | Months signal on |",
              "|---|---|---|---|---|---|",
              f"| Static 80/20, never deployed | {df.static.median() - 1:+.1%} | {df.static.min() - 1:+.1%} | "
              f"{df.static.max() - 1:+.1%} | {(df.static > 1).mean():.0%} | – |"]
        for s in sigs:
            for label in ("all at once", "over 6 months", "random"):
                col = df[(s, label)]
                lab = f"{s}, {label}" if label != "random" else f"{s}, random timing"
                share = f"{df[(s, 'share')].mean():.0%}" if label == "all at once" else ""
                L.append(f"| {lab} | {col.median() - 1:+.1%} | {col.min() - 1:+.1%} | {col.max() - 1:+.1%} | "
                         f"{(col > 1).mean():.0%} | {share} |")
        L.append("")
        figs.append((name, df, sigs))
        print(name, len(df), "windows")

    fig, axes = plt.subplots(1, 2, figsize=(13, 4), sharey=True)
    cols = {"Static 80/20": "#8b94a3", "Price below 200-day SMA": "#257de0", "10% below peak": "#f47230", "20% below peak": "#00b894"}
    for ax, (name, df, sigs) in zip(axes, figs):
        ax.axhline(0, color="black", lw=0.8)
        ax.plot(df.start, (df.static - 1) * 100, color=cols["Static 80/20"], lw=1.4, ls="--", label="Static 80/20")
        for s in ("Price below 200-day SMA", "10% below peak", "20% below peak"):
            ax.plot(df.start, (df[(s, "all at once")] - 1) * 100, color=cols[s], lw=1.4, label=f"Reserve, {s.lower()}")
        ax.set_title(name, fontsize=9); ax.set_xlabel("Window start")
    axes[0].set_ylabel("Ending wealth vs investing everything (%)")
    axes[0].legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "figures/cash_reserve_plans.png", dpi=120)
    L += ["![Ending wealth relative to DCA by window start](figures/cash_reserve_plans.png)", ""]
    (OUT / "cash_reserve_plans.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
