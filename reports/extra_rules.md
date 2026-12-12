# Additional rules: monthly 200-day, daily 250-day and three SMA crossovers

**Exploratory, not pre-registered, and run after the holdout decision.** The 1960–2005 S&P 500 and the 2008–2020 development data are the informative periods; 2021–2026 had already been opened and is shown for description only. Rules take their natural position from the start (no wait for a fresh crossover). Trades fill at the next open (next close for the 1960–2005 index, whose early opens are not real), 5 bps per trade, T-bill interest while in cash.

Columns: Sharpe-ratio difference vs buy and hold with its 90% bootstrap lower bound (block 20 days, 2,000 resamples) and the lower bound Bonferroni-adjusted for 25 tests; drawdown reduction; the share of 1,000 matched random-timing paths (same trades and holding periods, random dates) with a smaller drawdown reduction; CAGR (buy and hold); share of days invested; number of entries.

## S&P 500 index, 1960-2005

| Fund | Rule | Sharpe vs B&H | 90% lower | Adj. lower | DD cut | Random pct | CAGR (B&H) | Invested | Entries |
|---|---|---|---|---|---|---|---|---|---|
| S&P 500 | Monthly SMA 200 | +0.16 | -0.02 | -0.17 | 32% | 97.9% | 8.5% (6.8%) | 67% | 36 |
| S&P 500 | Daily SMA 250 | +0.09 | -0.10 | -0.21 | 29% | 95.4% | 7.7% (6.8%) | 70% | 112 |
| S&P 500 | SMA 50/200 | +0.12 | -0.06 | -0.18 | 32% | 98.2% | 8.2% (6.8%) | 68% | 24 |
| S&P 500 | SMA 20/200 | +0.05 | -0.13 | -0.22 | 32% | 98.1% | 7.3% (6.8%) | 68% | 40 |
| S&P 500 | SMA 50/100 | -0.00 | -0.17 | -0.29 | 31% | 90.9% | 6.7% (6.8%) | 65% | 59 |

Summary: Sharpe difference positive in **4 of 5**; 90% lower bound above zero in **0**; Bonferroni-adjusted lower bound above zero in **0**; drawdown cut of at least 30% in **4**, of which beating 95% of random timing: **3**.

## Development, 2008-2020

| Fund | Rule | Sharpe vs B&H | 90% lower | Adj. lower | DD cut | Random pct | CAGR (B&H) | Invested | Entries |
|---|---|---|---|---|---|---|---|---|---|
| SPY | Monthly SMA 200 | +0.13 | -0.28 | -0.52 | 53% | 97.7% | 9.4% (11.0%) | 79% | 9 |
| SPY | Daily SMA 250 | -0.03 | -0.44 | -0.68 | 45% | 98.6% | 7.0% (11.0%) | 81% | 34 |
| SPY | SMA 50/200 | -0.02 | -0.40 | -0.64 | 32% | 77.0% | 7.6% (11.0%) | 78% | 7 |
| SPY | SMA 20/200 | +0.04 | -0.34 | -0.63 | 31% | 69.0% | 8.3% (11.0%) | 79% | 7 |
| SPY | SMA 50/100 | -0.02 | -0.44 | -0.70 | 29% | 90.9% | 7.4% (11.0%) | 76% | 11 |
| EEM | Monthly SMA 200 | -0.04 | -0.45 | -0.78 | 22% | 44.3% | 2.3% (3.2%) | 59% | 14 |
| EEM | Daily SMA 250 | -0.11 | -0.61 | -0.97 | 23% | 61.0% | 1.3% (3.2%) | 59% | 60 |
| EEM | SMA 50/200 | -0.13 | -0.50 | -0.84 | 15% | 74.3% | 0.9% (3.2%) | 59% | 11 |
| EEM | SMA 20/200 | -0.14 | -0.56 | -0.87 | 23% | 52.2% | 0.7% (3.2%) | 60% | 14 |
| EEM | SMA 50/100 | +0.03 | -0.35 | -0.62 | 40% | 92.8% | 3.6% (3.2%) | 57% | 18 |
| TLT | Monthly SMA 200 | -0.06 | -0.26 | -0.44 | 8% | 47.2% | 5.9% (7.6%) | 64% | 11 |
| TLT | Daily SMA 250 | -0.20 | -0.42 | -0.60 | -2% | 18.7% | 4.1% (7.6%) | 65% | 44 |
| TLT | SMA 50/200 | -0.14 | -0.33 | -0.49 | 0% | 43.8% | 4.9% (7.6%) | 63% | 11 |
| TLT | SMA 20/200 | -0.09 | -0.30 | -0.43 | 15% | 60.1% | 5.6% (7.6%) | 64% | 14 |
| TLT | SMA 50/100 | -0.02 | -0.24 | -0.42 | 15% | 59.8% | 6.4% (7.6%) | 63% | 18 |
| GLD | Monthly SMA 200 | -0.05 | -0.35 | -0.64 | 11% | 41.4% | 4.0% (5.7%) | 63% | 11 |
| GLD | Daily SMA 250 | -0.08 | -0.37 | -0.59 | 25% | 68.1% | 3.6% (5.7%) | 61% | 40 |
| GLD | SMA 50/200 | -0.01 | -0.32 | -0.52 | 20% | 52.8% | 4.5% (5.7%) | 63% | 7 |
| GLD | SMA 20/200 | -0.03 | -0.34 | -0.50 | 15% | 42.7% | 4.3% (5.7%) | 62% | 12 |
| GLD | SMA 50/100 | -0.09 | -0.42 | -0.65 | 11% | 30.9% | 3.3% (5.7%) | 57% | 21 |
| DBC | Monthly SMA 200 | -0.04 | -0.49 | -0.80 | 31% | 48.7% | -4.9% (-8.2%) | 45% | 13 |
| DBC | Daily SMA 250 | +0.20 | -0.25 | -0.52 | 55% | 93.7% | -1.8% (-8.2%) | 41% | 40 |
| DBC | SMA 50/200 | +0.10 | -0.33 | -0.65 | 39% | 87.7% | -3.3% (-8.2%) | 46% | 9 |
| DBC | SMA 20/200 | +0.19 | -0.23 | -0.58 | 50% | 92.8% | -2.3% (-8.2%) | 46% | 11 |
| DBC | SMA 50/100 | +0.23 | -0.18 | -0.44 | 53% | 96.0% | -1.8% (-8.2%) | 47% | 16 |

Summary: Sharpe difference positive in **7 of 25**; 90% lower bound above zero in **0**; Bonferroni-adjusted lower bound above zero in **0**; drawdown cut of at least 30% in **10**, of which beating 95% of random timing: **3**.

## Holdout, 2021-2026 (descriptive)

| Fund | Rule | Sharpe vs B&H | 90% lower | Adj. lower | DD cut | Random pct | CAGR (B&H) | Invested | Entries |
|---|---|---|---|---|---|---|---|---|---|
| SPY | Monthly SMA 200 | -0.25 | -0.67 | -0.99 | 3% | 39.3% | 7.6% (13.3%) | 81% | 6 |
| SPY | Daily SMA 250 | -0.07 | -0.44 | -0.74 | 34% | 99.2% | 9.9% (13.3%) | 83% | 18 |
| SPY | SMA 50/200 | +0.01 | -0.36 | -0.66 | 25% | 67.5% | 11.9% (13.3%) | 82% | 2 |
| SPY | SMA 20/200 | +0.10 | -0.30 | -0.56 | 38% | 99.2% | 12.3% (13.3%) | 82% | 5 |
| SPY | SMA 50/100 | -0.20 | -0.66 | -1.00 | 14% | 63.7% | 8.2% (13.3%) | 78% | 5 |
| EEM | Monthly SMA 200 | +0.21 | -0.18 | -0.54 | 53% | 84.9% | 7.5% (3.7%) | 63% | 6 |
| EEM | Daily SMA 250 | -0.03 | -0.44 | -0.71 | 35% | 74.2% | 3.5% (3.7%) | 70% | 19 |
| EEM | SMA 50/200 | +0.08 | -0.28 | -0.55 | 45% | 79.6% | 5.4% (3.7%) | 71% | 3 |
| EEM | SMA 20/200 | +0.17 | -0.21 | -0.56 | 49% | 86.3% | 6.8% (3.7%) | 68% | 4 |
| EEM | SMA 50/100 | +0.16 | -0.24 | -0.50 | 45% | 72.4% | 6.6% (3.7%) | 60% | 6 |
| TLT | Monthly SMA 200 | +0.04 | -0.60 | -1.16 | 57% | 72.4% | -1.9% (-7.4%) | 35% | 8 |
| TLT | Daily SMA 250 | -0.66 | -1.39 | -1.96 | 28% | 8.9% | -6.0% (-7.4%) | 28% | 42 |
| TLT | SMA 50/200 | +0.17 | -0.44 | -0.97 | 64% | 88.1% | -0.9% (-7.4%) | 37% | 5 |
| TLT | SMA 20/200 | +0.13 | -0.56 | -1.14 | 54% | 65.9% | -1.2% (-7.4%) | 35% | 7 |
| TLT | SMA 50/100 | +0.07 | -0.56 | -0.98 | 43% | 45.2% | -2.2% (-7.4%) | 37% | 9 |
| GLD | Monthly SMA 200 | -0.01 | -0.43 | -0.79 | 24% | 26.9% | 9.7% (10.8%) | 67% | 6 |
| GLD | Daily SMA 250 | -0.04 | -0.39 | -0.66 | 22% | 31.6% | 9.4% (10.8%) | 71% | 20 |
| GLD | SMA 50/200 | -0.05 | -0.43 | -0.75 | 24% | 24.5% | 9.1% (10.8%) | 68% | 5 |
| GLD | SMA 20/200 | +0.12 | -0.29 | -0.52 | 29% | 30.0% | 11.9% (10.8%) | 68% | 7 |
| GLD | SMA 50/100 | +0.43 | -0.01 | -0.32 | 43% | 54.5% | 17.1% (10.8%) | 65% | 5 |
| DBC | Monthly SMA 200 | +0.00 | -0.26 | -0.48 | -3% | 20.2% | 13.8% (15.1%) | 71% | 4 |
| DBC | Daily SMA 250 | -0.10 | -0.35 | -0.51 | -21% | 4.8% | 12.1% (15.1%) | 73% | 22 |
| DBC | SMA 50/200 | -0.01 | -0.26 | -0.43 | -11% | 17.6% | 13.7% (15.1%) | 69% | 4 |
| DBC | SMA 20/200 | -0.11 | -0.41 | -0.58 | -26% | 2.3% | 11.9% (15.1%) | 71% | 5 |
| DBC | SMA 50/100 | -0.01 | -0.33 | -0.61 | 14% | 46.4% | 13.2% (15.1%) | 66% | 5 |

Summary: Sharpe difference positive in **13 of 25**; 90% lower bound above zero in **0**; Bonferroni-adjusted lower bound above zero in **0**; drawdown cut of at least 30% in **12**, of which beating 95% of random timing: **2**.
