# Stage 5: holdout results

| | |
|---|---|
| Holdout window | 2021-01-04 to 2026-11-27 (1483 trading days) |
| Opened | 2026-12-01T00:09:51+08:00 (recorded in `reports/holdout/ACCESS.json` before loading) |
| Code | commit `ae2e8729dc` |
| Settings | Registered: next-open fills, 5 bps per side, T-bills while flat; positions continue from the development history |
| Multiple testing | Bonferroni for 10 combinations: interval lower bound at the 0.5% quantile; random-timing threshold 99.5% |

## Decision

| Asset | Candidate | 1 Edge or protection | 2 Stability | 3 Regimes | 4 Loss tolerance | **Approved** |
|---|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | fail | fail | fail | fail | **no** |
| SPY | Ensemble | fail | fail | fail | pass | **no** |
| EEM | Fixed SMA 50/200 | fail | pass | pass | fail | **no** |
| EEM | Ensemble | fail | pass | fail | fail | **no** |
| TLT | Fixed SMA 50/200 | fail | pass | fail | fail | **no** |
| TLT | Ensemble | fail | pass | fail | pass | **no** |
| GLD | Fixed SMA 50/200 | fail | pass | fail | fail | **no** |
| GLD | Ensemble | fail | pass | pass | fail | **no** |
| DBC | Fixed SMA 50/200 | fail | fail | fail | fail | **no** |
| DBC | Ensemble | fail | fail | fail | fail | **no** |

**0 of 10** combinations meet all four criteria. The registered decision is **do not trade**.

## Performance in the holdout window

| Asset | Candidate | Sharpe (B&H) | Sharpe vs B&H | Bonferroni lower bound | CAGR (B&H) | Max drawdown (B&H) | Drawdown reduction | Random-timing percentile | Avg invested | Entries |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | 0.66 (0.65) | +0.01 | -0.56 | 12.0% (13.5%) | -19.8% (-26.3%) | 25% | 75.6% | 82% | 2 |
| SPY | Ensemble | 0.64 (0.65) | -0.00 | -0.49 | 9.9% (13.5%) | -17.6% (-26.3%) | 33% | 99.5% | 77% | 224 |
| EEM | Fixed SMA 50/200 | 0.22 (0.13) | +0.08 | -0.47 | 5.6% (4.0%) | -22.0% (-40.3%) | 45% | 80.5% | 71% | 3 |
| EEM | Ensemble | 0.08 (0.13) | -0.05 | -0.66 | 3.5% (4.0%) | -22.6% (-40.3%) | 44% | 99.4% | 61% | 259 |
| TLT | Fixed SMA 50/200 | -0.51 (-0.68) | +0.18 | -0.84 | -0.9% (-7.5%) | -15.7% (-43.8%) | 64% | 87.4% | 37% | 5 |
| TLT | Ensemble | -0.77 (-0.68) | -0.09 | -0.87 | -2.3% (-7.5%) | -17.3% (-43.8%) | 60% | 38.0% | 37% | 289 |
| GLD | Fixed SMA 50/200 | 0.45 (0.50) | -0.05 | -0.67 | 9.5% (11.2%) | -28.4% (-37.6%) | 24% | 17.4% | 68% | 5 |
| GLD | Ensemble | 0.68 (0.50) | +0.18 | -0.31 | 12.6% (11.2%) | -22.0% (-37.6%) | 41% | 0.4% | 64% | 238 |
| DBC | Fixed SMA 50/200 | 0.67 (0.67) | -0.01 | -0.45 | 14.0% (15.4%) | -29.7% (-26.7%) | -11% | 16.1% | 69% | 4 |
| DBC | Ensemble | 0.56 (0.67) | -0.11 | -0.52 | 11.2% (15.4%) | -30.2% (-26.7%) | -13% | 0.0% | 66% | 271 |

Thresholds: Bonferroni lower bound above 0 for 1(a); for 1(b), drawdown reduction ≥ 30%, CAGR shortfall ≤ 2 points, random-timing percentile above 99.5%.

## Regimes in the holdout window

Annualised return of the candidate minus buy and hold, by regime (days in brackets). Criterion 3 applies to regimes with ≥ 250 days.

| Asset | Candidate | up/calm | up/volatile | down/calm | down/volatile |
|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | +0.0% (751) | -6.3% (485) | – | +2.0% (247) |
| SPY | Ensemble | -1.7% (751) | -9.8% (485) | – | +0.1% (247) |
| EEM | Fixed SMA 50/200 | -2.8% (759) | +1.1% (311) | +31.6% (227) | -21.7% (186) |
| EEM | Ensemble | -3.0% (759) | -7.6% (311) | +20.7% (227) | -13.2% (186) |
| TLT | Fixed SMA 50/200 | +6.9% (237) | +21.0% (137) | -10.3% (254) | +8.4% (855) |
| TLT | Ensemble | +1.3% (237) | +15.7% (137) | -9.1% (254) | +7.9% (855) |
| GLD | Fixed SMA 50/200 | -5.4% (466) | +1.8% (679) | -1.8% (263) | -16.5% (75) |
| GLD | Ensemble | -3.8% (466) | +3.9% (679) | -1.0% (263) | +2.3% (75) |
| DBC | Fixed SMA 50/200 | -2.0% (381) | -1.9% (693) | -7.3% (292) | +14.6% (117) |
| DBC | Ensemble | -4.1% (381) | -5.5% (693) | -4.7% (292) | +1.3% (117) |

## Stability comparisons (criterion 2)

Fixed SMA 50/200 needs ≥ 2 of SMA 20/200, SMA 50/100, EMA 50/200; the ensemble needs both its SMA and EMA halves. 'In direction' means Sharpe vs B&H above 0 or drawdown reduction ≥ 30%.

| Asset | Candidate | Comparison rules: Sharpe vs B&H / drawdown reduction |
|---|---|---|
| SPY | Fixed SMA 50/200 | +0.11 / 38% ✓; -0.20 / 14% ✗; -0.06 / 25% ✗ |
| SPY | Ensemble | +0.01 / 38% ✓; -0.02 / 28% ✗ |
| EEM | Fixed SMA 50/200 | +0.17 / 49% ✓; +0.16 / 45% ✓; +0.07 / 40% ✓ |
| EEM | Ensemble | -0.07 / 42% ✓; -0.04 / 44% ✓ |
| TLT | Fixed SMA 50/200 | +0.13 / 54% ✓; +0.07 / 43% ✓; +0.05 / 69% ✓ |
| TLT | Ensemble | -0.03 / 64% ✓; -0.14 / 57% ✓ |
| GLD | Fixed SMA 50/200 | +0.12 / 29% ✓; +0.41 / 43% ✓; -0.24 / 9% ✗ |
| GLD | Ensemble | +0.21 / 44% ✓; +0.15 / 38% ✓ |
| DBC | Fixed SMA 50/200 | -0.10 / -26% ✗; -0.01 / 14% ✗; -0.15 / -32% ✗ |
| DBC | Ensemble | -0.12 / -12% ✗; -0.11 / -15% ✗ |

## Full-sample drawdown (criterion 4)

| Asset | Candidate | Max drawdown, scoring start to end |
|---|---|---|
| SPY | Fixed SMA 50/200 | -32.0% |
| SPY | Ensemble | -17.6% |
| EEM | Fixed SMA 50/200 | -49.0% |
| EEM | Ensemble | -31.6% |
| TLT | Fixed SMA 50/200 | -26.9% |
| TLT | Ensemble | -23.3% |
| GLD | Fixed SMA 50/200 | -36.4% |
| GLD | Ensemble | -32.4% |
| DBC | Fixed SMA 50/200 | -43.3% |
| DBC | Ensemble | -30.2% |

![Growth of $1 in the holdout window](holdout/growth.png)
