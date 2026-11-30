"""Loading archived price and cash-rate data.

Prices are rounded to 4 decimals and daily cash rates to 9 decimals on load, so every
consumer (Python, notebooks, the browser explorer) sees identical inputs.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

PRICE_DECIMALS = 4
RF_DECIMALS = 9


@dataclass(frozen=True)
class Series:
    """One instrument's aligned daily data."""
    dates: pd.DatetimeIndex
    close: np.ndarray  # (T,)
    rf: np.ndarray     # (T,) daily cash rate
    open: np.ndarray | None = None  # (T,) when the file has real open prices

    def index_of(self, date: str) -> int:
        """First index on or after `date`."""
        return int(np.searchsorted(self.dates, pd.Timestamp(date)))


def daily_cash_rate(annual_pct: pd.Series, index: pd.DatetimeIndex) -> pd.Series:
    """Convert an annualised yield in percent (e.g. ^IRX) to a daily rate aligned to `index`.

    Missing days are forward-filled; days before the series starts get 0.
    """
    y = annual_pct.reindex(index).ffill().fillna(0.0)
    return (1 + y / 100) ** (1 / 252) - 1


def load_series(price_csv: str | Path, cash_csv: str | Path, column: str = "Close",
                with_open: bool = False) -> Series:
    """Load one instrument and align the cash rate to its trading days.

    `with_open=True` also loads open prices, for next-open execution. Leave it False for
    series without genuine opens (e.g. the S&P 500 index before 1962).
    """
    df = pd.read_csv(price_csv, index_col=0, parse_dates=True).dropna(subset=[column])
    irx = pd.read_csv(cash_csv, index_col=0, parse_dates=True)["Close"]
    rf = daily_cash_rate(irx, df.index)
    opens = None
    if with_open:
        if df["Open"].isna().any():
            raise ValueError(f"{price_csv}: missing open prices")
        opens = df["Open"].to_numpy(float).round(PRICE_DECIMALS)
    return Series(
        dates=df.index,
        close=df[column].to_numpy(float).round(PRICE_DECIMALS),
        rf=rf.to_numpy(float).round(RF_DECIMALS),
        open=opens,
    )


def download(tickers: list[str], start: str, end: str, out_dir: str | Path) -> None:
    """Download fully adjusted daily OHLC with yfinance and archive one CSV per ticker.

    `end` is exclusive. Pass it explicitly: it is the guard that keeps a data pull
    inside the period it is meant to cover.
    """
    import yfinance as yf

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for t in tickers:
        df = yf.download(t, start=start, end=end, auto_adjust=True, progress=False)
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
        if df.empty:
            raise ValueError(f"No data returned for {t}")
        if df.index.max() >= pd.Timestamp(end):
            raise ValueError(f"{t}: data on or after end date {end}")
        df.to_csv(out / f"{t.lstrip('^')}.csv")
