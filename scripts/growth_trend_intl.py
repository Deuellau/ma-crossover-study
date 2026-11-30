"""Growth-trend timing out of sample: six other countries, each with its own unemployment rate.

Rule unchanged from the US test: out (local 3-month rate) when price < 200-day SMA AND local
unemployment > its 12-month average. Unemployment for month m usable from the 10th of month
m+2 (international releases are slower). Next-close fills, 5 bps per side. Data to 2020-12-31.

Run from the project root:  .venv/bin/python scripts/growth_trend_intl.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from mastudy.backtest import execution_returns, strategy_returns
from mastudy.data import daily_cash_rate
from mastudy.macro import available_daily, circular_shifts, growth_trend_state, unemployment_rising
from mastudy.metrics import summarize
from mastudy.signals import positions, sma

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "exploration/data/intl"
CUTOFF = pd.Timestamp("2020-12-31")
COST, N_RANDOM, SEED, EXTRA = 5, 1000, 20261202, 1

COUNTRIES = {
    "UK (FTSE 100)": ("FTSE", "GB", "IR3TIB01GBM156N", "1985-01-01"),
    "Germany (DAX, incl. dividends)": ("GDAXI", "DE", "IR3TIB01DEM156N", "1992-03-01"),
    "Japan (Nikkei 225)": ("N225", "JP", "IRSTCI01JPM156N", "1986-01-01"),
    "Canada (TSX)": ("GSPTSE", "CA", "IR3TIB01CAM156N", "1980-04-01"),
    "Australia (All Ords)": ("AORD", "AU", "IR3TIB01AUM156N", "1985-06-01"),
    "France (CAC 40)": ("FCHI", "FR", "IR3TIB01FRM156N", "1991-01-01"),
}


def fred(sid):
    s = pd.read_csv(D / f"{sid}.csv", index_col=0, parse_dates=True).iloc[:, 0]
    return pd.to_numeric(s, errors="coerce").dropna()


def out_spells(pos, lo):
    p = pos[lo:]
    return int(((p[1:] == 0) & (p[:-1] == 1)).sum())


def main():
    rng = np.random.default_rng(SEED)
    rows = []
    for name, (tick, cc, rate_id, start) in COUNTRIES.items():
        px = pd.read_csv(D / f"{tick}.csv", index_col=0, parse_dates=True)["Close"].dropna()
        px = px[px.index <= CUTOFF]
        dates, close = px.index, px.to_numpy(float).round(4)
        rf = daily_cash_rate(fred(rate_id), dates).to_numpy()
        ur = fred(f"LRHUTTTT{cc}M156S")
        ur = ur[ur.index <= CUTOFF]
        rising = available_daily(unemployment_rising(ur).astype(float), dates, extra_months=EXTRA)
        lo = int(np.searchsorted(dates, pd.Timestamp(start)))
        assert not np.isnan(rising[lo]), name
        r = execution_returns(close)
        sl = slice(lo + 2, None)
        above = (close >= sma(close, 200)).astype(np.int8)
        above[:lo] = 0
        gt = positions(growth_trend_state(close, rising, lo)).astype(float)
        plans = {"Buy and hold": None, "200-day rule": positions(above).astype(float), "Growth-trend": gt}
        bh = summarize(r[sl], rf[sl])
        res = {}
        for lab, p in plans.items():
            ret = r if p is None else strategy_returns(p, r, rf, COST)
            s = summarize(ret[sl], rf[sl])
            res[lab] = dict(cagr=s["cagr"], diff=s["sharpe"] - bh["sharpe"], maxdd=s["maxdd"],
                            out=0.0 if p is None else 1 - p[sl].mean(), exits=0 if p is None else out_spells(p, lo + 2))
        sh = circular_shifts(gt, lo + 2, rng, N_RANDOM)
        rs = summarize(strategy_returns(sh, r, rf, COST)[:, sl], np.tile(rf[sl], (N_RANDOM, 1)))
        res["random_pct_sharpe"] = float((rs["sharpe"] - bh["sharpe"] < res["Growth-trend"]["diff"]).mean())
        res["random_pct_dd"] = float((rs["maxdd"] < res["Growth-trend"]["maxdd"]).mean())
        res["period"] = f"{dates[lo + 2].year}–2020"
        rows.append((name, res))
        print(name, res["period"], {k: round(v["diff"], 3) for k, v in res.items() if isinstance(v, dict)})

    L = ["# Growth-trend timing in six other countries", "",
         "Same rule as the US test, applied unchanged to each country's own index, unemployment rate (OECD harmonised, "
         "FRED) and 3-month rate (call rate for Japan). Unemployment for month m used from the 10th of month m+2. "
         "Next-close fills, 5 bps per side, local cash rate while out. No data after 2020-12-31. All indices except the DAX "
         "exclude dividends, which flatters any rule that spends time in cash; compare the rules with each other and with "
         "random timing rather than with buy and hold alone.", "",
         "| Country | Period | Sharpe vs B&H: 200-day | Sharpe vs B&H: growth-trend | Max DD: B&H | Max DD: 200-day | Max DD: growth-trend | Time out: 200-day / growth-trend | Exits: 200-day / growth-trend | Growth-trend beats random timing (Sharpe / drawdown) |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for name, x in rows:
        b, t, g = x["Buy and hold"], x["200-day rule"], x["Growth-trend"]
        L.append(f"| {name} | {x['period']} | {t['diff']:+.2f} | {g['diff']:+.2f} | {b['maxdd']:.0%} | {t['maxdd']:.0%} | "
                 f"{g['maxdd']:.0%} | {t['out']:.0%} / {g['out']:.0%} | {t['exits']} / {g['exits']} | "
                 f"{x['random_pct_sharpe']:.0%} / {x['random_pct_dd']:.0%} |")
    gd = np.array([x["Growth-trend"]["diff"] for _, x in rows])
    td = np.array([x["200-day rule"]["diff"] for _, x in rows])
    gdd = np.array([x["Growth-trend"]["maxdd"] for _, x in rows])
    tdd = np.array([x["200-day rule"]["maxdd"] for _, x in rows])
    L += ["", f"Growth-trend's Sharpe vs buy and hold was above +0.05 in **{(gd > 0.05).sum()} of {len(gd)}** countries "
          f"and between −0.05 and +0.05 in {((gd >= -0.05) & (gd <= 0.05)).sum()} (average {gd.mean():+.2f}). "
          f"It beat the plain 200-day rule on Sharpe in **{(gd > td).sum()} of {len(gd)}** (average difference "
          f"{np.mean(gd - td):+.2f}) and had a smaller maximum drawdown than it in **{(gdd > tdd).sum()} of {len(gd)}**.", ""]
    (ROOT / "reports/growth_trend_intl.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
