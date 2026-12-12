# How typical was the holdout?

**Exploratory, run after the holdout decision.** Rules take their natural position from the start; 5 bps per trade; T-bill interest while in cash. The S&P 500 series is a price index without dividends, which favours the rules.

## 1. Holdout result among 481 rolling 1,482-day windows of the S&P 500, 1960–2005

Percentile = share of historical windows with a smaller value than SPY in the holdout.

| Rule | Holdout Sharpe diff. | Percentile | Windows: median (10th–90th) | Windows positive | Holdout DD cut | Percentile |
|---|---|---|---|---|---|---|
| Monthly SMA 200 | -0.25 | 12% | +0.12 (-0.26 to +0.56) | 60% | 3% | 32% |
| Daily SMA 250 | -0.07 | 36% | +0.06 (-0.22 to +0.35) | 56% | 34% | 39% |
| SMA 50/200 | +0.01 | 43% | +0.09 (-0.26 to +0.49) | 58% | 25% | 38% |
| SMA 20/200 | +0.10 | 60% | -0.06 (-0.36 to +0.40) | 47% | 38% | 46% |
| SMA 50/100 | -0.20 | 37% | -0.10 (-0.33 to +0.43) | 42% | 14% | 32% |

## 2. Sharpe-ratio difference with 90% interval, by period

Stationary block bootstrap, mean block 20 days, 2,000 resamples.

| Rule | S&P 500, 1960–2005 | SPY, 2008–2020 | SPY, 2021–2026 |
|---|---|---|---|
| Monthly SMA 200 | +0.16 (-0.03 to +0.34) | +0.13 (-0.25 to +0.53) | -0.25 (-0.64 to +0.13) |
| Daily SMA 250 | +0.09 (-0.10 to +0.28) | -0.03 (-0.45 to +0.39) | -0.07 (-0.45 to +0.32) |
| SMA 50/200 | +0.12 (-0.05 to +0.30) | -0.02 (-0.39 to +0.39) | +0.01 (-0.37 to +0.43) |
| SMA 20/200 | +0.05 (-0.12 to +0.25) | +0.04 (-0.35 to +0.44) | +0.10 (-0.30 to +0.51) |
| SMA 50/100 | -0.00 (-0.18 to +0.20) | -0.02 (-0.45 to +0.45) | -0.20 (-0.67 to +0.23) |

Largest advantage consistent with 1960–2005 (upper end of the 90% interval): +0.20 to +0.34 across the five rules.
