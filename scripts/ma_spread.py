"""Does the distance between the 50- and 200-day SMAs predict forward returns?

Signal: spread = SMA50 / SMA200 - 1 at the close. Forward return measured from the next fill
(next open for the study assets, next close for the pre-1962-open S&P 500 index).
Data: S&P 500 index 1960-2005 and the five study assets 2008-06-25 to 2020-12-31. No holdout data.

Run from the project root:  .venv/bin/python scripts/ma_spread.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

from mastudy.data import load_series
from mastudy.events import benjamini_hochberg, forward_returns, rank_ic
from mastudy.signals import sma
from mastudy.study import load_development_panel

ROOT = Path(__file__).resolve().parents[1]
SEED, HORIZONS, BLOCK = 20261201, (20, 60), 250


def spread(close):
    return sma(close, 50) / sma(close, 200) - 1


def fwd_close(close, h):
    c = np.asarray(close, float)
    f = np.full(len(c), np.nan)
    f[: len(c) - 1 - h] = c[1 + h:] / c[1: len(c) - h] - 1
    return f


def main():
    rng = np.random.default_rng(SEED)
    cases = []
    g = load_series(ROOT / "exploration/data/GSPC.csv", ROOT / "exploration/data/IRX.csv")
    s0 = g.index_of("1960-01-01")
    cases.append(("S&P 500 index 1960–2005", g.close, lambda h, c=g.close: fwd_close(c, h), s0))
    P = load_development_panel(ROOT / "data/raw")
    assert P.dates.max() <= pd.Timestamp("2020-12-31")
    for a, name in enumerate(P.assets):
        cases.append((f"{name} 2008–2020", P.close[a], lambda h, o=P.open[a]: forward_returns(o, h), P.s0))

    rows, quint = [], []
    for name, close, fwd, start in cases:
        sp = spread(close)
        for h in HORIZONS:
            f = fwd(h)
            s_, f_ = sp[start:], f[start:]
            r = rank_ic(s_, f_, rng, mean_block=BLOCK)
            rows.append(dict(data=name, h=h, **r))
            if h == 60:
                ok = ~np.isnan(s_) & ~np.isnan(f_)
                q = pd.qcut(s_[ok], 5, labels=False)
                means = pd.Series(f_[ok]).groupby(q).mean() * 252 / h
                quint.append(dict(data=name, **{f"Q{k + 1}": means[k] for k in range(5)}))
    df = pd.DataFrame(rows)
    df["bh"] = benjamini_hochberg(df.p.to_numpy(), 0.10)

    L = ["# Does the 50/200 SMA spread predict returns?", "",
         "Spread = SMA50 / SMA200 − 1 at the close. Rank correlation (Spearman) with the forward return from the next fill. "
         "90% intervals and p-values from a stationary block bootstrap with mean block 250 days, because the spread is very "
         "persistent and consecutive days are not independent. Benjamini-Hochberg at q = 0.10 across all 12 tests. "
         "No data after 2020-12-31.", "",
         "| Data | Horizon | Rank correlation | 90% interval | p | Significant after correction |", "|---|---|---|---|---|---|"]
    for r in df.itertuples():
        L.append(f"| {r.data} | {r.h} days | {r.ic:+.3f} | {r.lo:+.3f} to {r.hi:+.3f} | {r.p:.2f} | {'yes' if r.bh else 'no'} |")
    L += ["", "**Annualised 60-day forward return by spread quintile** (Q1 = most negative spread, Q5 = most positive):", "",
          "| Data | Q1 | Q2 | Q3 | Q4 | Q5 |", "|---|---|---|---|---|---|"]
    for q in quint:
        L.append(f"| {q['data']} | " + " | ".join(f"{q[f'Q{k}']:+.1%}" for k in range(1, 6)) + " |")
    (ROOT / "reports/ma_spread.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
