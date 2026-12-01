"""Data-quality checks on the archived study snapshot (data/raw). Integrity only: no strategy results.

Run from the project root:  .venv/bin/python scripts/data_quality.py
Writes reports/data_quality.md.
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
ASSETS = ["SPY", "EEM", "TLT", "GLD", "DBC"]
EXTRA = ["BIL"]
REL_TOL = 1e-6
MOVE = 0.10          # flag daily moves larger than 10%
STALE_RUN = 3        # flag closes unchanged for this many consecutive days
EMA_WARMUP = 600     # 3 x 200 trading days


def load(t):
    return pd.read_csv(RAW / f"{t}.csv", index_col=0, parse_dates=True)


def runs_of_equal(s: pd.Series, n: int) -> list:
    same = s.eq(s.shift()).to_numpy()
    out, k = [], 0
    for i, v in enumerate(same):
        k = k + 1 if v else 0
        if k == n - 1:
            out.append(s.index[i].date())
    return out


def check_asset(t, cal):
    df = load(t)
    o, h, l, c, v = (df[x] for x in ["Open", "High", "Low", "Close", "Volume"])
    tol = REL_TOL * c.abs()
    cc = c.pct_change()
    gap = o / c.shift() - 1
    span = cal[(cal >= df.index.min()) & (cal <= df.index.max())]
    res = dict(
        first=df.index.min().date(), last=df.index.max().date(), rows=len(df),
        missing_vs_spy=len(span.difference(df.index)), extra_vs_spy=len(df.index.difference(cal)),
        nans=int(df[["Open", "High", "Low", "Close"]].isna().sum().sum()),
        nonpositive=int((df[["Open", "High", "Low", "Close"]] <= 0).sum().sum()),
        ohlc_violations=int(((l > np.minimum(o, c) + tol) | (h < np.maximum(o, c) - tol) | (l > h + tol)).sum()),
        zero_volume=int((v == 0).sum()),
        flat_bars=int(((o == h) & (h == l) & (l == c)).sum()),
        stale_runs=runs_of_equal(c, STALE_RUN),
        big_moves=[(d.date(), round(float(x), 4)) for d, x in cc[cc.abs() > MOVE].items()],
        big_gaps=[(d.date(), round(float(x), 4)) for d, x in gap[gap.abs() > MOVE].items()],
        calendar_gaps=[(a.date(), b.date()) for a, b in zip(df.index[:-1], df.index[1:]) if (b - a).days > 5],
    )
    return res


def main():
    spy = load("SPY")
    cal = spy.index
    rows = {t: check_asset(t, cal) for t in ASSETS + EXTRA}

    irx = load("IRX")["Close"]
    irx_on_cal = irx.reindex(cal)
    irx_info = dict(first=irx.index.min().date(), last=irx.index.max().date(), rows=len(irx),
                    missing_vs_spy=int(irx_on_cal.isna().sum()), nans=int(irx.isna().sum()),
                    negative=int((irx < 0).sum()), min=float(irx.min()), max=float(irx.max()),
                    stale_runs=len(runs_of_equal(irx, 10)))

    common_first = max(pd.Timestamp(rows[t]["first"]) for t in ASSETS)
    i0 = cal.searchsorted(common_first)
    scoring_start = cal[i0 + EMA_WARMUP] if i0 + EMA_WARMUP < len(cal) else None

    L = ["# Data quality report", "",
         f"Snapshot: `data/raw/` (see `DOWNLOAD.json` and `SHA256SUMS`). Calendar reference: SPY trading days.", "",
         "## Summary", "",
         "| Ticker | First | Last | Rows | Missing vs SPY | Extra vs SPY | NaN | ≤ 0 | OHLC violations | Zero volume | Flat bars | Stale runs (≥3) | Moves > 10% | Open gaps > 10% |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for t, r in rows.items():
        L.append(f"| {t} | {r['first']} | {r['last']} | {r['rows']} | {r['missing_vs_spy']} | {r['extra_vs_spy']} | {r['nans']} | "
                 f"{r['nonpositive']} | {r['ohlc_violations']} | {r['zero_volume']} | {r['flat_bars']} | {len(r['stale_runs'])} | "
                 f"{len(r['big_moves'])} | {len(r['big_gaps'])} |")
    L += ["", "## Cash rate (^IRX)", "",
          f"{irx_info['first']} to {irx_info['last']}, {irx_info['rows']} rows. Missing on SPY trading days: {irx_info['missing_vs_spy']} "
          f"(forward-filled on load). NaN: {irx_info['nans']}. Negative values: {irx_info['negative']}. "
          f"Range {irx_info['min']:.3f}% to {irx_info['max']:.3f}%. Runs of 10+ unchanged days: {irx_info['stale_runs']}.", "",
          "## Scoring start", "",
          f"Latest first date across the five assets: {common_first.date()}. Adding {EMA_WARMUP} trading days of EMA-200 warm-up "
          f"gives a common scoring start of **{scoring_start.date() if scoring_start is not None else 'n/a'}**.", "",
          "## Details", ""]
    for t, r in rows.items():
        items = []
        if r["big_moves"]:
            items.append("Daily close moves > 10%: " + ", ".join(f"{d} ({x:+.1%})" for d, x in r["big_moves"]))
        if r["big_gaps"]:
            items.append("Open gaps > 10%: " + ", ".join(f"{d} ({x:+.1%})" for d, x in r["big_gaps"]))
        if r["stale_runs"]:
            items.append("Closes unchanged 3+ days, ending: " + ", ".join(str(d) for d in r["stale_runs"][:20]))
        if r["calendar_gaps"]:
            items.append("Gaps over 5 calendar days: " + ", ".join(f"{a}→{b}" for a, b in r["calendar_gaps"]))
        L.append(f"**{t}:** " + ("; ".join(items) if items else "nothing flagged."))
        L.append("")
    out = ROOT / "reports" / "data_quality.md"
    # keep the hand-written "Findings and decisions" section, if present, below the regenerated checks
    marker = "\n## Findings and decisions"
    notes = out.read_text().split(marker, 1)[1] if out.exists() and marker in out.read_text() else None
    out.write_text("\n".join(L) + (marker + notes if notes is not None else ""))
    print("\n".join(L))


if __name__ == "__main__":
    main()
