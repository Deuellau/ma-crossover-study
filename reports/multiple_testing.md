# Breadth, Deflated Sharpe, Romano–Wolf, Reality Check / SPA and purged PBO

**Exploratory, not pre-registered, run after the holdout decision.** Strategies: all 13 SMA and 13 EMA crossover pairs, a monthly 200-day SMA rule and a daily 250-day SMA rule (28 per fund), each taking its natural position from the start. Next-open fills (next close for the 1960–2005 index), 5 bps per trade, T-bill interest while in cash. Bootstraps: stationary, mean block 20 days, 1,000 resamples (2,000 for intervals); random-timing benchmarks as described in section 2. Deflated Sharpe is computed on each rule's return minus buy and hold (its information ratio), deflated for the number of rules in the family. Romano–Wolf and SPA use the Sharpe-ratio difference against buy and hold, studentised. All tests are one-sided (rule better than buy and hold).

## 1. Every rule on every fund, 2008–2020 (140 strategies)

- **Reality Check** p = 0.37; **Hansen SPA** p = 0.52 (H0: no strategy beats buy and hold).
- Best strategy: **DBC EMA 5/20**, Sharpe difference +0.48, Romano–Wolf p = 0.56, Deflated Sharpe 0.33.
- Romano–Wolf adjusted p below 0.05: **0 of 140**. Deflated Sharpe above 0.95: **0 of 140** (expected maximum information ratio from 140 trials: 0.68 a year).
- **PBO** across the 140: 0.60 unpurged; 0.54 with a 20-day purge and embargo; 0.47 with 63 days.

Named rules:

| Strategy | Sharpe vs B&H | Information ratio | Romano–Wolf p | Deflated Sharpe |
|---|---|---|---|---|
| SPY SMA 20/200 | +0.04 | -0.24 | 1.00 | 0.00 |
| SPY SMA 50/100 | -0.02 | -0.29 | 1.00 | 0.00 |
| SPY SMA 50/200 | -0.02 | -0.28 | 1.00 | 0.00 |
| SPY Monthly SMA 200 | +0.13 | -0.17 | 0.99 | 0.00 |
| SPY Daily SMA 250 | -0.03 | -0.31 | 1.00 | 0.00 |
| EEM SMA 20/200 | -0.14 | -0.22 | 1.00 | 0.00 |
| EEM SMA 50/100 | +0.03 | -0.09 | 1.00 | 0.00 |
| EEM SMA 50/200 | -0.13 | -0.21 | 1.00 | 0.00 |
| EEM Monthly SMA 200 | -0.04 | -0.15 | 1.00 | 0.00 |
| EEM Daily SMA 250 | -0.11 | -0.20 | 1.00 | 0.00 |
| TLT SMA 20/200 | -0.09 | -0.29 | 1.00 | 0.00 |
| TLT SMA 50/100 | -0.02 | -0.18 | 1.00 | 0.00 |
| TLT SMA 50/200 | -0.14 | -0.39 | 1.00 | 0.00 |
| TLT Monthly SMA 200 | -0.06 | -0.25 | 1.00 | 0.00 |
| TLT Daily SMA 250 | -0.20 | -0.51 | 1.00 | 0.00 |
| GLD SMA 20/200 | -0.03 | -0.17 | 1.00 | 0.00 |
| GLD SMA 50/100 | -0.09 | -0.24 | 1.00 | 0.00 |
| GLD SMA 50/200 | -0.01 | -0.15 | 1.00 | 0.00 |
| GLD Monthly SMA 200 | -0.05 | -0.19 | 1.00 | 0.00 |
| GLD Daily SMA 250 | -0.08 | -0.23 | 1.00 | 0.00 |
| DBC SMA 20/200 | +0.19 | +0.33 | 0.98 | 0.11 |
| DBC SMA 50/100 | +0.23 | +0.36 | 0.95 | 0.13 |
| DBC SMA 50/200 | +0.10 | +0.26 | 0.99 | 0.07 |
| DBC Monthly SMA 200 | -0.04 | +0.15 | 1.00 | 0.03 |
| DBC Daily SMA 250 | +0.20 | +0.33 | 0.97 | 0.11 |

## 2. Breadth: each rule as one equal-weight strategy across all five funds

Development, 2008–2020: **Reality Check** p = 0.36; **SPA** p = 0.35; **PBO** 0.64 / 0.64 / 0.58 (embargo 0 / 20 / 63 days).

Two random-timing benchmarks for the drawdown cut: **independent** shuffles each fund's in- and out-of-market spells separately (exits scattered across time; 500 random draws), and **common shift** rotates every fund's actual position path by the same offset (keeping each fund's trades and the coordination of exits across funds). The common shift uses every offset from 63 days to the period length minus 63 days, an exact test with 3,026 shifts in development and 1,357 in the holdout; its p-value is (1 + shifts with at least the same drawdown cut) / (shifts + 1). The common shift is the fairer benchmark for a multi-fund portfolio. The Bonferroni level for 28 rules is p ≤ 0.0018.

| Rule | Dev: Sharpe vs B&H (90% lower) | Dev: RW p | Dev: DSR | Dev: DD cut | Dev: CAGR short. | Dev: indep. / shift pct | Holdout: Sharpe vs B&H (90% lower) | Holdout: DD cut | Holdout: CAGR short. | Holdout: indep. pct / shift p |
|---|---|---|---|---|---|---|---|---|---|---|
| **Monthly SMA 200** | +0.06 (-0.33) | 0.71 | 0.13 | 70% | +1.1 pp | 100% / 0.0102 | +0.16 (-0.23) | 61% | -0.1 pp | 99% / 0.0007 |
| **Daily SMA 250** | +0.03 (-0.37) | 0.75 | 0.10 | 68% | +1.6 pp | 100% / 0.0040 | -0.05 (-0.46) | 57% | +1.6 pp | 99% / 0.0007 |
| **SMA 50/200** | -0.01 (-0.39) | 0.77 | 0.10 | 55% | +1.5 pp | 99% / 0.0928 | +0.18 (-0.19) | 55% | -0.6 pp | 96% / 0.0199 |
| **SMA 20/200** | +0.06 (-0.31) | 0.71 | 0.13 | 64% | +1.1 pp | 100% / 0.0069 | +0.28 (-0.09) | 69% | -1.1 pp | 100% / 0.0007 |
| **SMA 50/100** | +0.11 (-0.27) | 0.66 | 0.17 | 55% | +0.6 pp | 96% / 0.0548 | +0.32 (-0.08) | 64% | -1.2 pp | 100% / 0.0007 |
| SMA 5/20 | -0.11 (-0.49) | 0.84 | 0.06 | 53% | +2.5 pp | 96% / 0.0215 | -0.13 (-0.57) | 53% | +2.6 pp | 88% / 0.0611 |
| SMA 5/50 | -0.01 (-0.43) | 0.77 | 0.09 | 63% | +1.8 pp | 100% / 0.0020 | +0.05 (-0.39) | 65% | +1.1 pp | 99% / 0.0015 |
| SMA 5/100 | +0.18 (-0.21) | 0.52 | 0.20 | 71% | +0.3 pp | 100% / 0.0003 | -0.01 (-0.46) | 59% | +1.5 pp | 95% / 0.0059 |
| SMA 5/200 | +0.17 (-0.22) | 0.54 | 0.19 | 74% | +0.4 pp | 100% / 0.0003 | +0.05 (-0.34) | 60% | +0.9 pp | 99% / 0.0007 |
| SMA 10/20 | -0.13 (-0.51) | 0.84 | 0.05 | 46% | +2.6 pp | 89% / 0.0905 | -0.01 (-0.42) | 53% | +1.6 pp | 89% / 0.0604 |
| SMA 10/50 | +0.11 (-0.30) | 0.66 | 0.15 | 64% | +0.8 pp | 99% / 0.0007 | -0.01 (-0.48) | 61% | +1.5 pp | 97% / 0.0052 |
| SMA 10/100 | +0.28 (-0.15) | 0.39 | 0.27 | 75% | -0.4 pp | 100% / 0.0003 | -0.02 (-0.50) | 58% | +1.5 pp | 97% / 0.0052 |
| SMA 10/200 | +0.17 (-0.24) | 0.56 | 0.19 | 66% | +0.4 pp | 99% / 0.0063 | +0.08 (-0.31) | 65% | +0.6 pp | 99% / 0.0007 |
| SMA 20/50 | +0.19 (-0.20) | 0.51 | 0.22 | 61% | +0.1 pp | 98% / 0.0059 | -0.06 (-0.50) | 46% | +1.8 pp | 78% / 0.1664 |
| SMA 20/100 | +0.19 (-0.21) | 0.52 | 0.21 | 66% | +0.2 pp | 100% / 0.0050 | +0.25 (-0.16) | 60% | -0.8 pp | 97% / 0.0044 |
| EMA 5/20 | +0.02 (-0.39) | 0.75 | 0.11 | 66% | +1.5 pp | 100% / 0.0003 | +0.02 (-0.39) | 59% | +1.4 pp | 97% / 0.0081 |
| EMA 5/50 | +0.13 (-0.30) | 0.63 | 0.17 | 64% | +0.6 pp | 100% / 0.0023 | +0.14 (-0.30) | 68% | +0.4 pp | 100% / 0.0007 |
| EMA 5/100 | +0.24 (-0.16) | 0.41 | 0.23 | 75% | -0.1 pp | 100% / 0.0003 | +0.07 (-0.37) | 61% | +0.8 pp | 99% / 0.0007 |
| EMA 5/200 | +0.07 (-0.31) | 0.69 | 0.12 | 70% | +1.2 pp | 100% / 0.0003 | -0.03 (-0.44) | 55% | +1.5 pp | 96% / 0.0096 |
| EMA 10/20 | +0.06 (-0.36) | 0.71 | 0.13 | 64% | +1.2 pp | 99% / 0.0007 | +0.20 (-0.23) | 62% | -0.0 pp | 98% / 0.0022 |
| EMA 10/50 | +0.20 (-0.21) | 0.51 | 0.21 | 71% | +0.2 pp | 100% / 0.0003 | +0.08 (-0.37) | 68% | +0.8 pp | 100% / 0.0007 |
| EMA 10/100 | +0.19 (-0.20) | 0.51 | 0.20 | 73% | +0.3 pp | 100% / 0.0003 | +0.10 (-0.32) | 58% | +0.5 pp | 96% / 0.0029 |
| EMA 10/200 | +0.06 (-0.33) | 0.71 | 0.11 | 70% | +1.3 pp | 100% / 0.0003 | -0.10 (-0.48) | 53% | +2.0 pp | 91% / 0.0368 |
| EMA 20/50 | +0.28 (-0.11) | 0.35 | 0.27 | 69% | -0.4 pp | 100% / 0.0013 | +0.05 (-0.38) | 56% | +0.9 pp | 94% / 0.0103 |
| EMA 20/100 | +0.20 (-0.19) | 0.51 | 0.21 | 71% | +0.1 pp | 100% / 0.0003 | +0.10 (-0.30) | 62% | +0.5 pp | 99% / 0.0015 |
| EMA 20/200 | +0.01 (-0.38) | 0.76 | 0.09 | 68% | +1.7 pp | 100% / 0.0026 | +0.01 (-0.39) | 51% | +1.1 pp | 87% / 0.0729 |
| EMA 50/100 | +0.13 (-0.26) | 0.62 | 0.17 | 69% | +0.6 pp | 100% / 0.0043 | +0.24 (-0.18) | 62% | -0.6 pp | 98% / 0.0007 |
| EMA 50/200 | -0.09 (-0.46) | 0.84 | 0.06 | 60% | +2.3 pp | 100% / 0.0367 | +0.04 (-0.32) | 54% | +0.7 pp | 90% / 0.0228 |

Development: 90% lower bound above zero in **0 of 28**; Romano–Wolf p below 0.05 in **0**; Deflated Sharpe above 0.95 in **0**; drawdown cut beating 95% of random timing in **27** (independent) and **25** (common shift), of which significant at the Bonferroni level (p ≤ 0.0018): **13**. Holdout: drawdown cut beating 95% of the common shift in **24**, of which also within a 2-point CAGR shortfall: **23**; significant at the Bonferroni level: **12**.

## 3. S&P 500 index, 1960–2005 (28 strategies, outside the study sample)

- **Reality Check** p = 0.39; **SPA** p = 0.35.
- **PBO** 0.16 / 0.21 / 0.11 (embargo 0 / 20 / 63 days).

| Rule | Sharpe vs B&H | Romano–Wolf p | Deflated Sharpe |
|---|---|---|---|
| **Monthly SMA 200** | +0.16 | 0.36 | 0.18 |
| **Daily SMA 250** | +0.09 | 0.64 | 0.07 |
| **SMA 50/200** | +0.12 | 0.51 | 0.13 |
| **SMA 20/200** | +0.05 | 0.73 | 0.05 |
| **SMA 50/100** | -0.00 | 0.89 | 0.02 |
| SMA 5/20 | -0.27 | 1.00 | 0.00 |
| SMA 5/50 | -0.08 | 0.97 | 0.00 |
| SMA 5/100 | -0.03 | 0.91 | 0.01 |
| SMA 5/200 | +0.10 | 0.59 | 0.08 |
| SMA 10/20 | -0.16 | 1.00 | 0.00 |
| SMA 10/50 | -0.06 | 0.96 | 0.01 |
| SMA 10/100 | -0.09 | 0.98 | 0.00 |
| SMA 10/200 | +0.12 | 0.50 | 0.11 |
| SMA 20/50 | -0.24 | 1.00 | 0.00 |
| SMA 20/100 | -0.15 | 1.00 | 0.00 |
| EMA 5/20 | -0.21 | 1.00 | 0.00 |
| EMA 5/50 | -0.04 | 0.93 | 0.01 |
| EMA 5/100 | +0.04 | 0.76 | 0.03 |
| EMA 5/200 | +0.08 | 0.64 | 0.07 |
| EMA 10/20 | -0.19 | 1.00 | 0.00 |
| EMA 10/50 | +0.04 | 0.76 | 0.03 |
| EMA 10/100 | +0.02 | 0.82 | 0.02 |
| EMA 10/200 | +0.12 | 0.51 | 0.11 |
| EMA 20/50 | -0.06 | 0.95 | 0.01 |
| EMA 20/100 | -0.01 | 0.89 | 0.02 |
| EMA 20/200 | +0.09 | 0.59 | 0.08 |
| EMA 50/100 | +0.04 | 0.76 | 0.04 |
| EMA 50/200 | +0.11 | 0.54 | 0.12 |

The S&P 500 index excludes dividends, which flatters rules that spend time in cash.
