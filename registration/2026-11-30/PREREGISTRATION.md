# Pre-registration: Moving Average Crossover Study

| | |
|---|---|
| Protocol | `ma_crossover_study_overview.md`, version 1.0 |
| Registration date | 2026-11-30 20:23 SGT (UTC+8), before any study data was downloaded |
| Registration record | Read-only copies in `registration/2026-11-30/`, with SHA-256 fingerprints in `registration/2026-11-30/SHA256SUMS` |

This document fixes every analytical choice before data is acquired. Where it differs from the protocol, this document governs. Departures after registration are recorded in the deviation log (§13).

---

## 1. Data

| Item | Specification |
|---|---|
| Instruments | SPY, EEM, TLT, GLD, DBC |
| Source | yfinance, daily, `auto_adjust=True`; archived to `data/raw/` with download date |
| Cash rate | ^IRX, daily rate = (1 + y)^(1/252) − 1; BIL total return as cross-check |
| Sample | February 2006 (DBC inception) to download date |
| Scoring start | First date on which all variants have completed warm-up (expected mid-2008) |
| Rounding | Prices to 4 decimals and daily cash rates to 9 decimals on load |

## 2. Signals

| Item | Specification |
|---|---|
| MA types | SMA; EMA with α = 2/(N + 1), `adjust=False` |
| Warm-up | SMA: N days. EMA: 3N days |
| Short windows | 5, 10, 20, 50 |
| Long windows | 20, 50, 100, 200 |
| Pairs | short < long; 13 pairs × 2 types = 26 per asset, 130 total |
| Above | short − long > 10⁻¹⁰ × long |
| Entry | Above at t and not above at t−1 |
| Exit | Not above at t and above at t−1 |
| Initial state | Flat until the first crossover after the scoring start |
| Position | Long or flat (fractional for the ensemble) |
| Flat return | Cash rate on the uninvested fraction |
| Execution | Signal at close t; fill at open t+1 |
| Returns | Open-to-open, adjusted prices; costs per unit of position change |

## 3. Costs

| Item | Specification |
|---|---|
| Base case | 5 bps per side |
| Sensitivity | 0, 5, 10, 20 bps per side |
| Cash sensitivity | Zero vs T-bill |

## 4. Event study

| Item | Specification |
|---|---|
| Horizons | 5, 20, 60 trading days from the t+1 open |
| Comparison | Random entry days, same asset and period |
| Inference | Stationary block bootstrap, 2,000 resamples; mean block length 20 days (5- and 20-day horizons), 60 days (60-day horizon) |
| Multiple testing | Benjamini-Hochberg, q = 0.10; Benjamini-Yekutieli cross-check |

## 5. Strategy metrics

Net-of-cost CAGR; annualised volatility; Sharpe ratio on excess returns; maximum drawdown; Calmar ratio; trade count; average holding period; time in market (average fraction invested for the ensemble); turnover; whipsaws (losing round trips closed within 10 trading days).

Benchmarks: buy and hold; matched random strategy (same trade count and holding-period distribution, random entry dates, cash while flat; for the ensemble, applied to each member and averaged).

## 6. Regimes

| Regime | Definition |
|---|---|
| Trend | Sign of trailing 252-day return |
| Volatility | Trailing 63-day realised volatility vs expanding-window median; minimum 252 days of history |
| Crash | Price > 20% below running peak |
| Simulated | GBM bull; jump-diffusion crash; Ornstein-Uhlenbeck range-bound; three-state Markov switching |

All holdout results are also reported by regime.

## 7. Null distribution (individual-variant claims)

| Item | Specification |
|---|---|
| Calibration | Development period only |
| Model A | GBM, per-asset drift and volatility, joint simulation with development-period correlation matrix |
| Model B | Stationary block bootstrap, mean block length 10 days, identical dates across assets |
| Block-length sensitivity | 5 and 20 days (reported, not used for conclusions) |
| Simulations | 1,000 per model |
| Statistic | Best-of-grid net-of-cost Sharpe difference vs buy and hold across 130 variants; also per asset (26) and best event-level edge |
| Threshold | 95th percentile under both models |

## 8. Power analysis

Completed on simulated data before real data is acquired (`scripts/power_analysis.py`, results in `reports/power_analysis.json`). Simulated markets: 500 stationary block bootstraps (mean block 10 days) of S&P 500 daily returns and T-bill rates, 1960–2005. Holdout length 6 years; 5 bps per side; a constant daily return added to each candidate so that its expected Sharpe difference vs buy and hold equals the injected value. Interval method as registered in §11, with 1,000 resamples.

The single variant simulated is SMA 50/200, matching trading candidate A.

| Injected Sharpe advantage | Ensemble (Bonferroni, 10 tests) | Single variant (Bonferroni, 10 tests) | Ensemble (unadjusted 90%) | Single variant (unadjusted 90%) |
|---|---|---|---|---|
| 0.0 (false-positive rate) | 0.0% | 0.2% | 2.8% | 3.8% |
| 0.2 | 3.6% | 4.4% | 19.6% | 16.8% |
| 0.4 | 21.6% | 14.0% | 52.6% | 44.4% |
| 0.6 | 54.8% | 37.0% | 81.0% | 71.4% |

Average correlation with buy and hold: ensemble 0.82, single variant 0.74. Standard deviation of the 6-year Sharpe-difference estimate with no edge: 0.25 (ensemble), 0.28 (single variant).

Criterion 1(a) is expected to detect a true advantage of 0.4 in fewer than one in four cases. A failure of 1(a) is therefore reported as inconclusive, not as evidence of no edge. The decision criteria (§11) are not altered in response to these results.

## 9. Sample partition

| Period | Dates | Use |
|---|---|---|
| Development | Scoring start – 2020-12-31 | Null calibration, PBO, walk-forward (out of sample 2014–2020), screening |
| Holdout | 2021-01-01 – download date | Single access |

## 10. Candidates and screening

| Item | Specification |
|---|---|
| Trading candidate A | Fixed SMA 50/200: fully invested when SMA 50 > SMA 200, otherwise cash |
| Trading candidate B | Ensemble: equal-weight average of the positions of all 26 study variants, per asset |
| Candidate–asset combinations | 2 × 5 = 10 |
| Walk-forward (research only) | Each calendar year, hold the variant with the best net-of-cost Sharpe difference vs buy and hold over the previous 5 complete calendar years (from the first complete scored year); continues through the holdout on the same schedule. Reported, not traded |
| PBO (research only) | CSCV, 10 equal blocks, 252 splits, ranking by Sharpe difference vs buy and hold; per asset (26 variants) and full grid (130). ≤ 0.25 reported as evidence that selection carries information |
| Screening (development period) | Maximum drawdown below buy and hold's |
| Other development-period decision | Fixed-fraction or volatility-targeted sizing, applied to all candidates |
| Holdout correction | Bonferroni across combinations carried forward (at most 10) |

## 11. Decision criteria

All must hold on the holdout, at 5 bps per side, with cash earned while flat.

| # | Criterion | Threshold |
|---|---|---|
| 1 | Edge or protection | (a) Bonferroni-adjusted 90% block-bootstrap confidence interval for the Sharpe difference vs buy and hold entirely above zero; **or** (b) maximum drawdown reduced ≥ 30% relative to buy and hold, CAGR shortfall ≤ 2 percentage points a year, and drawdown reduction above the Bonferroni-adjusted percentile of the matched random strategy (99.5th for 10 combinations) |
| 2 | Stability | Fixed SMA 50/200: ≥ 2 of its 3 grid neighbours (SMA 20/200, SMA 50/100, EMA 50/200) meet criterion 1 in direction on the holdout. Ensemble: SMA-only and EMA-only halves each meet criterion 1 in direction on the holdout |
| 3 | Regime robustness | In no regime with ≥ 250 observations does the candidate trail buy and hold by more than 5 percentage points a year |
| 4 | Loss tolerance | Maximum full-sample drawdown ≤ 25% |

No selection control is needed: neither candidate is chosen using study data.

Interval method for 1(a): paired stationary block bootstrap of daily (candidate, buy and hold, cash rate) observations, mean block length 20 days, 2,000 resamples, percentile interval. With 10 combinations the lower bound is the 0.5th percentile (90% two-sided, Bonferroni-adjusted).

If no combination meets all criteria: **do not trade**.

Passing permits trading but does not require it. A passing candidate may be declined for practical reasons (e.g. too few trades, holding periods too long). Declining needs no deviation entry; the report still states that it passed.

## 12. Trading specification

| Item | Specification |
|---|---|
| Instrument | US-listed ETF or Irish-domiciled UCITS equivalent (USD line), at the investor's choice: SPY → CSPX, EEM → EIMI, TLT → IDTL, GLD → IGLN, DBC → CMOD |
| Signal source | Always the US-listed ETF |
| UCITS eligibility | Weekly-return correlation with the US ETF ≥ 0.95 over common history; annual tracking difference reported |
| Execution | Market orders at the chosen instrument's next opening auction; market-on-close not permitted |
| Currency | Returns measured in USD; SGD conversion costs and currency risk not modelled |
| Sizing | 10% of portfolio × fraction invested, unless volatility targeting is chosen under §10; identical to backtest |
| Ensemble granularity | Steps of 1/26; the quarter-rounded ensemble is traded instead only if minimum commissions make 1/26 steps uneconomic and it also met all criteria |
| Maximum allocation | 25%, after 12 months of live performance consistent with the backtest |
| Suspension triggers | Live drawdown > 1.5 × backtest maximum; annualised tracking error vs backtest > 2%; any missed or incorrectly executed signal; average slippage over the first 10 trades > 2 × assumed cost |
| Paper-trading phase | Interactive Brokers paper account; all signals and fills logged to `paper_trading/log.csv` and reconciled against the backtest |

## 13. Prior exploration

Before registration, the method was trialled on S&P 500 data ending 2005-12-31, outside the study sample (`exploration/`, `notebooks/01_walk_forward_exploration.ipynb`). The best of 162 variants ranked at the 84th percentile of its best-of-grid null. Walk-forward re-selection trailed buy and hold out of sample (Sharpe difference −0.07 to −0.11, 1970–2005). The 26-variant ensemble roughly halved the maximum drawdown (−22% vs −49%) for a CAGR shortfall of 0.45 percentage points a year. Fixed SMA 50/200 had a Sharpe difference of +0.14 and a maximum drawdown of −33%, with about one entry every two years. These results led to the choice of fixed SMA 50/200 and the ensemble as trading candidates. No study data was accessed.

## 14. Deviation log

| Date | Section | Change | Reason | Results observed beforehand (Y/N) |
|---|---|---|---|---|
| | | | | |
