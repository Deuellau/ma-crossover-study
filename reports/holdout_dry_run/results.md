# Stage 5 DRY RUN (not the holdout)

Rehearsal of the stage-5 pipeline on development data, treating 2018-2020 as a stand-in holdout. These numbers are not study results.

## Decision

| Asset | Candidate | 1 Edge or protection | 2 Stability | 3 Regimes | 4 Loss tolerance | **Approved** |
|---|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | fail | fail | fail | fail | **no** |
| SPY | Ensemble | fail | pass | pass | pass | **no** |
| EEM | Fixed SMA 50/200 | fail | fail | pass | fail | **no** |
| EEM | Ensemble | fail | pass | pass | fail | **no** |
| TLT | Fixed SMA 50/200 | fail | fail | pass | fail | **no** |
| TLT | Ensemble | fail | fail | pass | pass | **no** |
| GLD | Fixed SMA 50/200 | fail | pass | pass | fail | **no** |
| GLD | Ensemble | fail | fail | pass | fail | **no** |
| DBC | Fixed SMA 50/200 | fail | pass | pass | fail | **no** |
| DBC | Ensemble | fail | pass | pass | fail | **no** |

**0 of 10** combinations meet all four criteria. The registered decision is **do not trade**.

## Performance in the holdout window

| Asset | Candidate | Sharpe (B&H) | Sharpe vs B&H | Bonferroni lower bound | CAGR (B&H) | Max drawdown (B&H) | Drawdown reduction | Random-timing percentile | Avg invested | Entries |
|---|---|---|---|---|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | 0.16 (0.65) | -0.49 | -1.23 | 2.6% (13.6%) | -32.0% (-32.0%) | 0% | 64.8% | 82% | 2 |
| SPY | Ensemble | 0.46 (0.65) | -0.19 | -0.94 | 6.9% (13.6%) | -16.5% (-32.0%) | 48% | 100.0% | 78% | 118 |
| EEM | Fixed SMA 50/200 | -0.18 (0.29) | -0.46 | -1.25 | -3.8% (5.5%) | -36.4% (-37.4%) | 3% | 21.0% | 57% | 3 |
| EEM | Ensemble | 0.26 (0.29) | -0.02 | -0.95 | 4.1% (5.5%) | -22.3% (-37.4%) | 40% | 41.9% | 57% | 150 |
| TLT | Fixed SMA 50/200 | 0.52 (0.62) | -0.10 | -0.67 | 8.0% (9.9%) | -18.0% (-18.0%) | -0% | 10.1% | 69% | 2 |
| TLT | Ensemble | 0.58 (0.62) | -0.04 | -0.51 | 8.3% (9.9%) | -18.0% (-18.0%) | -0% | 0.0% | 64% | 134 |
| GLD | Fixed SMA 50/200 | 0.85 (0.81) | +0.03 | -0.37 | 13.0% (12.9%) | -14.0% (-14.0%) | -0% | 0.0% | 81% | 1 |
| GLD | Ensemble | 0.70 (0.81) | -0.11 | -0.52 | 9.7% (12.9%) | -13.3% (-14.0%) | 5% | 0.0% | 70% | 123 |
| DBC | Fixed SMA 50/200 | -0.36 (-0.18) | -0.18 | -1.75 | -2.4% (-3.3%) | -28.6% (-41.5%) | 31% | 50.4% | 46% | 2 |
| DBC | Ensemble | -0.06 (-0.18) | +0.12 | -1.09 | 0.6% (-3.3%) | -16.6% (-41.5%) | 60% | 99.3% | 52% | 142 |

Thresholds: Bonferroni lower bound above 0 for 1(a); for 1(b), drawdown reduction ≥ 30%, CAGR shortfall ≤ 2 points, random-timing percentile above 99.5%.

## Regimes in the holdout window

Annualised return of the candidate minus buy and hold, by regime (days in brackets). Criterion 3 applies to regimes with ≥ 250 days.

| Asset | Candidate | up/calm | up/volatile | down/calm | down/volatile |
|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | +0.0% (266) | -5.5% (421) | – | -83.0% (69) |
| SPY | Ensemble | -1.3% (266) | -0.9% (421) | – | -69.5% (69) |
| EEM | Fixed SMA 50/200 | +2.9% (313) | -3.3% (103) | +8.4% (193) | -68.0% (147) |
| EEM | Ensemble | -0.4% (313) | +1.3% (103) | -0.9% (193) | -16.8% (147) |
| TLT | Fixed SMA 50/200 | -2.9% (294) | +0.5% (291) | -4.1% (171) | – |
| TLT | Ensemble | +1.1% (294) | -3.3% (291) | -4.0% (171) | – |
| GLD | Fixed SMA 50/200 | +2.0% (338) | +0.0% (194) | -2.9% (224) | – |
| GLD | Ensemble | +1.0% (338) | -9.8% (194) | -3.7% (224) | – |
| DBC | Fixed SMA 50/200 | -3.3% (261) | – | +7.8% (332) | -11.5% (163) |
| DBC | Ensemble | +0.5% (261) | – | +7.5% (332) | -3.3% (163) |

## Stability comparisons (criterion 2)

Fixed SMA 50/200 needs ≥ 2 of SMA 20/200, SMA 50/100, EMA 50/200; the ensemble needs both its SMA and EMA halves. 'In direction' means Sharpe vs B&H above 0 or drawdown reduction ≥ 30%.

| Asset | Candidate | Comparison rules: Sharpe vs B&H / drawdown reduction |
|---|---|---|
| SPY | Fixed SMA 50/200 | -0.48 / -2% ✗; -0.57 / -5% ✗; -0.60 / -3% ✗ |
| SPY | Ensemble | -0.20 / 46% ✓; -0.18 / 48% ✓ |
| EEM | Fixed SMA 50/200 | -0.47 / 2% ✗; -0.36 / 7% ✗; -0.84 / -24% ✗ |
| EEM | Ensemble | -0.01 / 42% ✓; -0.04 / 39% ✓ |
| TLT | Fixed SMA 50/200 | -0.14 / -0% ✗; -0.04 / -0% ✗; -0.23 / 0% ✗ |
| TLT | Ensemble | -0.01 / -0% ✗; -0.06 / -0% ✗ |
| GLD | Fixed SMA 50/200 | +0.05 / -0% ✓; -0.26 / 5% ✗; +0.01 / 0% ✓ |
| GLD | Ensemble | -0.10 / 5% ✗; -0.12 / 5% ✗ |
| DBC | Fixed SMA 50/200 | +0.16 / 49% ✓; -0.28 / 26% ✗; -0.16 / 50% ✓ |
| DBC | Ensemble | +0.15 / 57% ✓; +0.09 / 61% ✓ |

## Full-sample drawdown (criterion 4)

| Asset | Candidate | Max drawdown, scoring start to end |
|---|---|---|
| SPY | Fixed SMA 50/200 | -32.0% |
| SPY | Ensemble | -16.5% |
| EEM | Fixed SMA 50/200 | -49.0% |
| EEM | Ensemble | -31.6% |
| TLT | Fixed SMA 50/200 | -26.9% |
| TLT | Ensemble | -19.2% |
| GLD | Fixed SMA 50/200 | -36.4% |
| GLD | Ensemble | -32.4% |
| DBC | Fixed SMA 50/200 | -43.3% |
| DBC | Ensemble | -29.6% |

![Growth of $1 in the holdout window](growth.png)
