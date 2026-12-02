# Holdout diagnostics (post-decision, descriptive)

The registered decision (0 of 10 approved) is unchanged; these numbers use the registered candidates and window and do not re-evaluate the holdout.

**Rotation benchmark.** Each candidate's own weight series over the holdout, rotated circularly by every offset from 63 days to the window length minus 63 days (1,358 rotations). It keeps the correlation between the ensemble's member rules, which the registered benchmark (independent shuffles of each member) does not. Percentile = share of rotations with a smaller drawdown reduction.

**No cash interest** (registered expectation (e)): the same candidate with cash earning nothing.

| Fund | Candidate | DD cut | Registered random pct | Rotation pct | Rotation median DD cut | Sharpe diff. | Sharpe diff., no cash | CAGR shortfall | CAGR shortfall, no cash |
|---|---|---|---|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | 25% | 75.6% | 94.7% | 0% | +0.01 | -0.03 | +1.5 pp | +2.0 pp |
| SPY | Ensemble | 33% | 99.5% | 99.8% | 13% | -0.00 | -0.07 | +3.6 pp | +4.3 pp |
| EEM | Fixed SMA 50/200 | 45% | 80.5% | 97.6% | 11% | +0.08 | +0.05 | -1.7 pp | -1.0 pp |
| EEM | Ensemble | 44% | 99.4% | 79.2% | 26% | -0.05 | -0.13 | +0.5 pp | +1.5 pp |
| TLT | Fixed SMA 50/200 | 64% | 87.4% | 83.2% | 41% | +0.18 | -0.09 | -6.6 pp | -4.7 pp |
| TLT | Ensemble | 60% | 38.0% | 79.7% | 48% | -0.09 | -0.38 | -5.2 pp | -3.3 pp |
| GLD | Fixed SMA 50/200 | 24% | 17.4% | 57.8% | 23% | -0.05 | -0.09 | +1.7 pp | +2.6 pp |
| GLD | Ensemble | 41% | 0.4% | 73.1% | 27% | +0.18 | +0.12 | -1.3 pp | -0.4 pp |
| DBC | Fixed SMA 50/200 | -11% | 16.1% | 5.7% | 4% | -0.01 | -0.09 | +1.4 pp | +3.0 pp |
| DBC | Ensemble | -13% | 0.0% | 0.4% | 17% | -0.11 | -0.21 | +4.2 pp | +5.8 pp |

Rotation percentile above the registered 99.5% threshold: **1 of 10**; above 95%: **2**.
