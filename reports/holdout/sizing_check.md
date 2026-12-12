# Holdout with volatility-targeted sizing

Would the decision change if the registered sizing decision had been made before the holdout?

The protocol required a development-period choice between fixed-fraction and volatility-targeted
sizing, applied to all candidates. It was not made before stage 5, so the registered run used
fixed fraction. Under the rule fixed in reports/followups_plan.md, volatility targeting wins on
development data. This script applies all four criteria to the holdout with volatility-targeted
sizing, on the registered window and on the corrected one. Post-decision; descriptive only.

## Registered window

| Asset | Candidate | 1 | 2 | 3 | 4 | Approved | Sharpe vs B&H | Bonferroni lower bound | Drawdown reduction | CAGR shortfall | Random-timing pct | Full-sample max DD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | fail | pass | fail | pass | **no** | +0.03 | -0.56 | 35% | +2.2% | 75.4% | -20.3% |
| SPY | Ensemble | fail | pass | fail | pass | **no** | -0.02 | -0.57 | 48% | +4.2% | 96.6% | -14.4% |
| EEM | Fixed SMA 50/200 | fail | pass | fail | fail | **no** | +0.00 | -0.59 | 45% | -0.3% | 80.5% | -49.0% |
| EEM | Ensemble | fail | pass | fail | fail | **no** | -0.13 | -0.80 | 42% | +1.4% | 96.8% | -31.9% |
| TLT | Fixed SMA 50/200 | fail | pass | fail | pass | **no** | +0.20 | -0.83 | 74% | -7.2% | 89.9% | -20.8% |
| TLT | Ensemble | fail | pass | fail | pass | **no** | -0.09 | -0.89 | 68% | -5.9% | 6.3% | -18.4% |
| GLD | Fixed SMA 50/200 | fail | pass | fail | fail | **no** | +0.07 | -0.58 | 46% | +1.3% | 10.2% | -34.8% |
| GLD | Ensemble | fail | pass | pass | fail | **no** | +0.31 | -0.26 | 64% | -1.3% | 55.1% | -28.8% |
| DBC | Fixed SMA 50/200 | fail | fail | fail | fail | **no** | -0.03 | -0.50 | 11% | +3.5% | 16.4% | -43.4% |
| DBC | Ensemble | fail | fail | fail | fail | **no** | -0.15 | -0.57 | 9% | +5.9% | 0.0% | -29.9% |

Approved: **0 of 10** (registered fixed-fraction run: 0 of 10).

## Corrected window

| Asset | Candidate | 1 | 2 | 3 | 4 | Approved | Sharpe vs B&H | Bonferroni lower bound | Drawdown reduction | CAGR shortfall | Random-timing pct | Full-sample max DD |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | fail | pass | fail | pass | **no** | +0.03 | -0.55 | 35% | +2.1% | 52.1% | -20.3% |
| SPY | Ensemble | fail | pass | fail | pass | **no** | -0.02 | -0.60 | 48% | +4.2% | 96.8% | -14.4% |
| EEM | Fixed SMA 50/200 | fail | pass | fail | fail | **no** | +0.00 | -0.60 | 45% | -0.3% | 80.0% | -49.0% |
| EEM | Ensemble | fail | pass | fail | fail | **no** | -0.14 | -0.73 | 42% | +1.4% | 96.2% | -31.9% |
| TLT | Fixed SMA 50/200 | fail | pass | fail | pass | **no** | +0.19 | -0.83 | 74% | -7.1% | 91.1% | -20.8% |
| TLT | Ensemble | fail | pass | fail | pass | **no** | -0.09 | -1.01 | 68% | -5.8% | 5.5% | -18.4% |
| GLD | Fixed SMA 50/200 | fail | pass | fail | fail | **no** | +0.07 | -0.61 | 46% | +1.3% | 11.3% | -34.8% |
| GLD | Ensemble | fail | pass | pass | fail | **no** | +0.31 | -0.30 | 64% | -1.4% | 55.8% | -28.8% |
| DBC | Fixed SMA 50/200 | fail | fail | fail | fail | **no** | -0.03 | -0.50 | 11% | +3.5% | 16.4% | -43.4% |
| DBC | Ensemble | fail | fail | fail | fail | **no** | -0.16 | -0.65 | 9% | +5.9% | 0.0% | -29.9% |

Approved: **0 of 10** (registered fixed-fraction run: 0 of 10).
