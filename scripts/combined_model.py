"""Combined-feature model, tested leave-one-country-out and walk-forward.

Fixed before running:
- Features at the previous close: SMA50/SMA200 - 1; close/SMA200 - 1; unemployment minus its
  12-month average (month m used from the 10th of month m+2); 10-year minus 3-month yield
  (month m used from the 10th of month m+1).
- Logistic regression, features standardised on training data, L2 with C = 1.
- Monthly decisions on the first trading day; in if predicted P(beat cash) >= 0.5.
  Secondary: position = predicted probability.
- For each country and year 1990-2020: train on the other six countries' months that ended
  before that year. Retrain yearly.
- Benchmarks checked monthly: buy and hold, 200-day rule, growth-trend. 5 bps per unit of
  position change; local cash rate while out. Data to 2020-12-31.

Run from the project root:  .venv/bin/python scripts/combined_model.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from mastudy.data import daily_cash_rate
from mastudy.macro import available_daily
from mastudy.model import FEATURES, monthly_rows, walk_forward_loco

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "exploration/data/intl"
CUTOFF = pd.Timestamp("2020-12-31")
FIRST, LAST, COST = 1990, 2020, 5e-4

COUNTRIES = {  # index, unemployment, short rate, long rate
    "US": ("GSPC", "US", "IR3TIB01USM156N", "IRLTLT01USM156N"),
    "UK": ("FTSE", "GB", "IR3TIB01GBM156N", "IRLTLT01GBM156N"),
    "Germany": ("GDAXI", "DE", "IR3TIB01DEM156N", "IRLTLT01DEM156N"),
    "Japan": ("N225", "JP", "IRSTCI01JPM156N", "IRLTLT01JPM156N"),
    "Canada": ("GSPTSE", "CA", "IR3TIB01CAM156N", "IRLTLT01CAM156N"),
    "Australia": ("AORD", "AU", "IR3TIB01AUM156N", "IRLTLT01AUM156N"),
    "France": ("FCHI", "FR", "IR3TIB01FRM156N", "IRLTLT01FRM156N"),
}


def fred(path):
    s = pd.read_csv(path, index_col=0, parse_dates=True).iloc[:, 0]
    s = pd.to_numeric(s, errors="coerce").dropna()
    return s[s.index <= CUTOFF]


def build():
    frames = []
    for name, (tick, cc, short_id, long_id) in COUNTRIES.items():
        px = pd.read_csv(D / f"{tick}.csv", index_col=0, parse_dates=True)["Close"].dropna()
        px = px[px.index <= CUTOFF]
        dates = px.index
        short = fred(D / f"{short_id}.csv")
        if name == "US":
            ur = fred(ROOT / "exploration/data/fred/UNRATE.csv")
            irx = pd.concat([pd.read_csv(ROOT / "exploration/data/IRX.csv", index_col=0, parse_dates=True)["Close"],
                             pd.read_csv(ROOT / "data/raw/IRX.csv", index_col=0, parse_dates=True)["Close"]])
            irx = irx[~irx.index.duplicated() & (irx.index <= CUTOFF)]
            rf = daily_cash_rate(irx, dates).to_numpy()
        else:
            ur = fred(D / f"LRHUTTTT{cc}M156S.csv")
            rf = daily_cash_rate(short, dates).to_numpy()
        gap = ur - ur.rolling(12).mean()
        curve = (fred(D / f"{long_id}.csv") - short).dropna()
        frames.append(monthly_rows(name, dates, px.to_numpy(float).round(4), rf,
                                   available_daily(gap, dates, extra_months=1),
                                   available_daily(curve, dates, extra_months=0)))
    return pd.concat(frames, ignore_index=True)


def evaluate(g: pd.DataFrame, pos: np.ndarray) -> dict:
    pos = np.asarray(pos, float)
    dpos = np.abs(np.diff(np.r_[1.0, pos]))
    ret = pos * g.ret.to_numpy() + (1 - pos) * g.cash.to_numpy() - COST * dpos
    ex = ret - g.cash.to_numpy()
    eq = np.cumprod(1 + ret)
    return dict(sharpe=ex.mean() / ex.std(ddof=1) * np.sqrt(12), cagr=eq[-1] ** (12 / len(ret)) - 1,
                maxdd=(eq / np.maximum.accumulate(eq) - 1).min(), out=1 - pos.mean(), switches=int((dpos > 0).sum()))


def main():
    df = build()
    pred = walk_forward_loco(df, FIRST, LAST)
    test = pred[(pred.year >= FIRST) & (pred.year <= LAST)].copy()
    coverage = test.groupby("country").p.apply(lambda s: s.notna().mean())
    rows = []
    for name, g in test.groupby("country", sort=False):
        g = g.sort_values("month")
        p = g.p.fillna(1.0).to_numpy()          # missing features: stay invested
        pv = g.price_vs_200.to_numpy()
        ug = g.unemployment_gap.to_numpy()
        plans = {
            "Buy and hold": np.ones(len(g)),
            "200-day rule": np.where(np.isnan(pv), 1, (pv >= 0)).astype(float),
            "Growth-trend": np.where((pv < 0) & (np.nan_to_num(ug) > 0), 0, 1).astype(float),
            "Model (in if p ≥ 0.5)": (p >= 0.5).astype(float),
            "Model (position = p)": p,
        }
        res = {k: evaluate(g, v) for k, v in plans.items()}
        bh = res["Buy and hold"]["sharpe"]
        acc = float(((g.p >= 0.5).astype(int) == g.beat_cash)[g.p.notna()].mean())
        rows.append((name, f"{g.year.min()}–{g.year.max()}", res, bh, acc, float(g.beat_cash.mean()), coverage[name]))

    coefs = pred.attrs["coefs"]
    L = ["# Combined-feature model, leave one country out", "", __doc__.split("Run from")[0].strip().replace("\n", "  \n"), "",
         "## Results by country (monthly, out of sample)", "",
         "| Country | Period | Plan | Sharpe vs B&H | CAGR | Max drawdown | Time out | Switches |", "|---|---|---|---|---|---|---|---|"]
    for name, period, res, bh, acc, base, cov in rows:
        for k, v in res.items():
            L.append(f"| {name} | {period} | {k} | {v['sharpe'] - bh:+.2f} | {v['cagr']:.1%} | {v['maxdd']:.0%} | {v['out']:.0%} | {v['switches']} |")
    L += ["", "## Summary across the seven countries", "", "| Plan | Average Sharpe vs B&H | Countries above B&H | Average max drawdown | Average time out |",
          "|---|---|---|---|---|"]
    for k in rows[0][2]:
        d = np.array([r[2][k]["sharpe"] - r[3] for r in rows])
        dd = np.array([r[2][k]["maxdd"] for r in rows])
        out = np.array([r[2][k]["out"] for r in rows])
        L.append(f"| {k} | {d.mean():+.3f} | {(d > 0.005).sum()} of {len(d)} | {dd.mean():.0%} | {out.mean():.0%} |")
    L += ["", "## Prediction quality", "", "| Country | Model accuracy | Months beating cash (base rate) | Months with all features |", "|---|---|---|---|"]
    for name, period, res, bh, acc, base, cov in rows:
        L.append(f"| {name} | {acc:.1%} | {base:.1%} | {cov:.0%} |")
    L += ["", "Always predicting 'beats cash' would score the base rate; accuracy above it is the only evidence of skill.", "",
          "## What the model learned (standardised coefficients, averaged over all yearly refits)", "",
          "| Feature | Mean | Share of refits positive |", "|---|---|---|"]
    for f in FEATURES:
        L.append(f"| {f} | {coefs[f].mean():+.3f} | {(coefs[f] > 0).mean():.0%} |")
    (ROOT / "reports/combined_model.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
