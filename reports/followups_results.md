# Follow-up analyses

Closes the gaps listed in `VERIFICATION.md` §8.1, using the definitions in [followups_plan.md](followups_plan.md), which were written before this code existed. **None of this changes the registered decision** (0 of 10 approved, do not trade).

- **Part A, registered items on development data (2008-06-25 to 2020-12-31).**
- **Part B, post-decision on holdout data (2021-01-04 open to 2026-11-27), descriptive only.** Uses the corrected window (intervals wholly inside the holdout).

---

## Part A. Registered items, development data

### A1. Weekly-frequency robustness

Decisions at each week's last close, windows converted to weeks (50/200 days → 10/40 weeks).

| Asset | Candidate | Sharpe vs B&H: daily → weekly | Drawdown reduction: daily → weekly | CAGR shortfall: daily → weekly | Turnover per year: daily → weekly |
|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | -0.02 → -0.01 | 32.1% → 32.1% | 3.4% → 3.3% | 1.04 → 1.04 |
| SPY | Ensemble | +0.11 → +0.08 | 64.9% → 63.5% | 3.1% → 3.5% | 4.62 → 4.59 |
| EEM | Fixed SMA 50/200 | -0.11 → -0.16 | 14.5% → 12.0% | 2.0% → 2.8% | 1.68 → 1.68 |
| EEM | Ensemble | +0.08 → +0.06 | 44.8% → 44.9% | -0.6% → -0.3% | 5.43 → 5.39 |
| TLT | Fixed SMA 50/200 | -0.14 → -0.13 | 0.4% → 5.7% | 2.6% → 2.6% | 1.76 → 1.44 |
| TLT | Ensemble | -0.03 → -0.03 | 29.0% → 24.7% | 1.8% → 1.9% | 5.54 → 5.41 |
| GLD | Fixed SMA 50/200 | +0.07 → +0.10 | 19.7% → 17.9% | 0.1% → -0.2% | 1.04 → 1.2 |
| GLD | Ensemble | -0.05 → +0.00 | 28.4% → 27.7% | 2.0% → 1.4% | 5.62 → 5.29 |
| DBC | Fixed SMA 50/200 | +0.27 → +0.19 | 43.3% → 41.4% | -7.1% → -6.2% | 1.36 → 1.36 |
| DBC | Ensemble | +0.30 → +0.27 | 61.3% → 60.3% | -7.7% → -7.4% | 5.56 → 5.31 |

Variants beating buy and hold on Sharpe, of 26 per asset (daily → weekly): SPY 16 → 14; EEM 14 → 12; TLT 4 → 6; GLD 9 → 12; DBC 25 → 26. Total: 68 → 70 of 130.

### A2. Best event-level edge under the null

Largest excess forward return after crossovers across 130 variants (each with ≥ 5 events), against 1000 block-bootstrap histories.

| Horizon | Real best edge | Null median | Null 95th percentile | Real percentile |
|---|---|---|---|---|
| 5 days | +1.36% | +1.64% | +2.69% | 27% |
| 20 days | +4.43% | +3.22% | +5.33% | 85% |
| 60 days | +7.64% | +5.28% | +9.93% | 84% |

### A3. Sizing decision

Average Sharpe difference vs buy and hold across the 10 combinations, 2008–2020: fixed fraction **+0.049**, volatility targeting **+0.069**. Decision under the rule fixed in the plan: **Volatility targeting**.

| Asset | Candidate | Sharpe vs B&H: fixed / vol-targeted | Max drawdown: fixed / vol-targeted | CAGR: fixed / vol-targeted |
|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | -0.02 / +0.05 | -32.0% / -20.3% | 7.6% / 7.6% |
| SPY | Ensemble | +0.11 / +0.10 | -16.6% / -14.4% | 7.8% / 7.0% |
| EEM | Fixed SMA 50/200 | -0.11 / -0.09 | -49.0% / -49.0% | 1.2% / 1.6% |
| EEM | Ensemble | +0.08 / +0.04 | -31.6% / -31.9% | 3.8% / 3.2% |
| TLT | Fixed SMA 50/200 | -0.14 / -0.07 | -26.9% / -20.8% | 4.9% / 4.7% |
| TLT | Ensemble | -0.03 / +0.04 | -19.2% / -14.8% | 5.8% / 5.4% |
| GLD | Fixed SMA 50/200 | +0.07 / +0.09 | -36.4% / -34.8% | 5.6% / 5.5% |
| GLD | Ensemble | -0.05 / -0.01 | -32.5% / -28.8% | 3.7% / 4.0% |
| DBC | Fixed SMA 50/200 | +0.27 / +0.25 | -43.3% / -43.4% | -1.1% / -1.3% |
| DBC | Ensemble | +0.30 / +0.28 | -29.6% / -29.9% | -0.6% / -0.7% |

### A4. Missing metrics and 10 bps, development period

| Asset | Plan | CAGR | Max drawdown | Calmar | Sharpe vs B&H (5 bps → 10 bps) | Turnover per year | Average holding (days) |
|---|---|---|---|---|---|---|---|
| SPY | Buy and hold | 11.0% | -47.2% | 0.233 | – | 0 | whole period |
| SPY | Fixed SMA 50/200 | 7.6% | -32.0% | 0.237 | -0.02 → -0.03 | 1.04 | 378.2 |
| SPY | Ensemble | 7.8% | -16.6% | 0.474 | +0.11 → +0.09 | 4.62 | 82.9 |
| EEM | Buy and hold | 3.2% | -57.3% | 0.056 | – | 0 | whole period |
| EEM | Fixed SMA 50/200 | 1.2% | -49.0% | 0.025 | -0.11 → -0.11 | 1.68 | 177.1 |
| EEM | Ensemble | 3.8% | -31.6% | 0.121 | +0.08 → +0.06 | 5.43 | 53.6 |
| TLT | Buy and hold | 7.6% | -27.0% | 0.281 | – | 0 | whole period |
| TLT | Fixed SMA 50/200 | 4.9% | -26.9% | 0.183 | -0.14 → -0.14 | 1.76 | 179.2 |
| TLT | Ensemble | 5.8% | -19.2% | 0.301 | -0.03 → -0.05 | 5.54 | 55.9 |
| GLD | Buy and hold | 5.7% | -45.3% | 0.125 | – | 0 | whole period |
| GLD | Fixed SMA 50/200 | 5.6% | -36.4% | 0.153 | +0.07 → +0.07 | 1.04 | 299.4 |
| GLD | Ensemble | 3.7% | -32.5% | 0.113 | -0.05 → -0.07 | 5.62 | 51.9 |
| DBC | Buy and hold | -8.2% | -76.3% | -0.108 | – | 0 | whole period |
| DBC | Fixed SMA 50/200 | -1.1% | -43.3% | -0.026 | +0.27 → +0.27 | 1.36 | 163.9 |
| DBC | Ensemble | -0.6% | -29.6% | -0.019 | +0.30 → +0.27 | 5.56 | 41.0 |

---

## Part B. Post-decision, holdout data (descriptive only)

### B1. Missing metrics and 10 bps, holdout

| Asset | Plan | CAGR | Max drawdown | Calmar | Sharpe vs B&H (5 bps → 10 bps) | Turnover per year | Average holding (days) |
|---|---|---|---|---|---|---|---|
| SPY | Buy and hold | 13.3% | -26.3% | 0.507 | – | 0 | whole period |
| SPY | Fixed SMA 50/200 | 11.9% | -19.8% | 0.601 | +0.01 → +0.01 | 0.68 | 607.6 |
| SPY | Ensemble | 9.8% | -17.6% | 0.554 | -0.01 → -0.03 | 4.52 | 86.1 |
| EEM | Buy and hold | 3.7% | -40.3% | 0.093 | – | 0 | whole period |
| EEM | Fixed SMA 50/200 | 5.4% | -22.0% | 0.245 | +0.08 → +0.08 | 1.19 | 299.5 |
| EEM | Ensemble | 3.2% | -22.6% | 0.144 | -0.06 → -0.08 | 5.49 | 56.2 |
| TLT | Buy and hold | -7.4% | -43.8% | -0.17 | – | 0 | whole period |
| TLT | Fixed SMA 50/200 | -0.9% | -15.7% | -0.058 | +0.17 → +0.16 | 1.7 | 108.7 |
| TLT | Ensemble | -2.3% | -17.3% | -0.132 | -0.09 → -0.14 | 6.27 | 29.7 |
| GLD | Buy and hold | 10.8% | -37.6% | 0.288 | – | 0 | whole period |
| GLD | Fixed SMA 50/200 | 9.1% | -28.4% | 0.32 | -0.05 → -0.06 | 1.87 | 182.4 |
| GLD | Ensemble | 12.3% | -22.0% | 0.558 | +0.18 → +0.17 | 4.93 | 65.9 |
| DBC | Buy and hold | 15.1% | -26.7% | 0.566 | – | 0 | whole period |
| DBC | Fixed SMA 50/200 | 13.7% | -29.8% | 0.46 | -0.01 → -0.01 | 1.36 | 255.6 |
| DBC | Ensemble | 10.9% | -30.2% | 0.36 | -0.12 → -0.14 | 5.49 | 60.9 |

### B2. Sizing in the holdout

Sizing chosen in A3: **Volatility targeting**. The registered holdout results already use fixed fraction. Volatility-targeted figures for comparison:

| Asset | Candidate | Sharpe vs B&H | Max drawdown | Drawdown reduction | CAGR |
|---|---|---|---|---|---|
| SPY | Fixed SMA 50/200 | +0.03 | -17.2% | 34.6% | 11.2% |
| SPY | Ensemble | -0.02 | -13.8% | 47.7% | 9.1% |
| EEM | Fixed SMA 50/200 | +0.00 | -22.3% | 44.8% | 4.0% |
| EEM | Ensemble | -0.14 | -23.3% | 42.3% | 2.3% |
| TLT | Fixed SMA 50/200 | +0.19 | -11.6% | 73.5% | -0.3% |
| TLT | Ensemble | -0.09 | -13.9% | 68.3% | -1.6% |
| GLD | Fixed SMA 50/200 | +0.07 | -20.2% | 46.2% | 9.6% |
| GLD | Ensemble | +0.31 | -13.4% | 64.4% | 12.3% |
| DBC | Fixed SMA 50/200 | -0.03 | -23.8% | 10.8% | 11.7% |
| DBC | Ensemble | -0.16 | -24.4% | 8.5% | 9.2% |

### B3. Walk-forward selection through the holdout (research, RQ5)

| Asset | Picks 2021–2026 | Sharpe vs B&H | CAGR (B&H) | Max drawdown | Drawdown reduction |
|---|---|---|---|---|---|
| SPY | 2021: SMA 20/50, 2022: SMA 10/100, 2023: SMA 5/20, 2024: SMA 5/20, 2025: SMA 5/20, 2026: SMA 20/200 | -0.24 | 7.2% (13.3%) | -19.6% | 25.3% |
| EEM | 2021: SMA 10/50, 2022: SMA 20/50, 2023: SMA 20/50, 2024: EMA 10/20, 2025: SMA 20/50, 2026: SMA 20/200 | -0.30 | -0.6% (3.7%) | -36.0% | 10.6% |
| TLT | 2021: SMA 20/100, 2022: SMA 20/100, 2023: SMA 5/50, 2024: SMA 5/50, 2025: SMA 10/50, 2026: SMA 10/50 | +0.32 | -0.2% (-7.4%) | -15.4% | 64.9% |
| GLD | 2021: SMA 10/100, 2022: SMA 50/200, 2023: SMA 5/50, 2024: EMA 50/100, 2025: SMA 50/100, 2026: SMA 50/100 | +0.16 | 12.5% (10.8%) | -21.4% | 42.9% |
| DBC | 2021: EMA 5/20, 2022: SMA 20/50, 2023: SMA 10/50, 2024: EMA 20/100, 2025: SMA 10/50, 2026: SMA 50/100 | -0.35 | 7.2% (15.1%) | -30.5% | -14.2% |
