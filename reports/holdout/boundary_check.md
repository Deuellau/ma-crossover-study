# Holdout window boundary check

Sensitivity check for a one-day error found during verification.

The registered stage-5 run (scripts/run_holdout.py --open) counted holding intervals from index
h0 + 1, where h0 is the last 2020 trading day. Its first interval therefore runs from the open on
2020-12-31 to the open on 2021-01-04, so one 2020 session is included in the holdout figures,
contrary to the code comment. This script re-evaluates with the window starting one interval later
(first interval wholly inside 2021) and compares every criterion. It reads holdout data after the
decision, for verification only, and does not change the recorded result.

Registered run: first counted interval 2020-12-31 open → 2021-01-04 open. Corrected: first interval 2021-01-04 open → 2021-01-05 open.

| Asset | Candidate | C1 | C2 | C3 | C4 | Approved | Sharpe vs B&H | Drawdown reduction | Random-timing pct |
|---|---|---|---|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | fail | fail | fail | fail | fail | +0.009 → +0.007 | 24.8% → 24.8% | 75.65% → 68.20% |
| SPY | Ensemble | fail | fail | fail | pass | fail | -0.003 → -0.008 | 33.1% → 33.1% | 99.45% → 99.15% |
| EEM | Fixed SMA 50/200 | fail | pass | pass | fail | fail | +0.084 → +0.082 | 45.5% → 45.5% | 80.50% → 79.95% |
| EEM | Ensemble | fail | pass | fail | fail | fail | -0.053 → -0.059 | 43.9% → 43.9% | 99.40% → 99.20% |
| TLT | Fixed SMA 50/200 | fail | pass | fail | fail | fail | +0.175 → +0.169 | 64.2% → 64.2% | 87.40% → 89.05% |
| TLT | Ensemble | fail | pass | fail | pass | fail | -0.089 → -0.094 | 60.5% → 60.5% | 37.95% → 39.05% |
| GLD | Fixed SMA 50/200 | fail | pass | fail | fail | fail | -0.046 → -0.049 | 24.4% → 24.4% | 17.45% → 23.40% |
| GLD | Ensemble | fail | pass | pass | fail | fail | +0.183 → +0.184 | 41.4% → 41.4% | 0.35% → 0.55% |
| DBC | Fixed SMA 50/200 | fail | fail | fail | fail | fail | -0.005 → -0.007 | -11.4% → -11.4% | 16.10% → 16.85% |
| DBC | Ensemble | fail | fail | fail | fail | fail | -0.114 → -0.118 | -13.2% → -13.2% | 0.00% → 0.00% |

Criterion outcomes that change: **0**. Approved combinations: registered 0, corrected 0.
