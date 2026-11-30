# Development-period results (stages 1–4)

| | |
|---|---|
| Period | Scoring start 2008-06-25 to 2020-12-31 (data from 2006-02-06 used for warm-up only) |
| Holdout | Not loaded. Every analysis reads data through `load_development_panel`, which cuts at 2020-12-31 and fails if any later date remains |
| Settings | As registered: next-open execution, 5 bps per side, T-bill interest while flat |
| Code | `scripts/run_development.py`; full numbers in `reports/development/results.json` and `event_study.csv`; figures in `reports/development/figures/` |
| Registration check | Fingerprints in `registration/2026-11-30/SHA256SUMS` match the frozen copies |

---

## Summary

1. **No evidence that crossovers predict returns.** None of 390 event-level tests survives the false discovery rate correction. The 22 raw p-values below 0.05 are close to the 19.5 expected by chance.
2. **No single variant beats the luck test.** The best of 130 (DBC EMA 5/20, Sharpe +0.52 vs buy and hold) sits at the 86th percentile of the block-bootstrap null. The registered test requires the 95th under both nulls.
3. **Picking the best pair does not work.** Walk-forward re-selection trailed buy and hold on four of five assets. PBO across all 130 variants is 0.54, no better than a coin flip.
4. **Both trading candidates pass the development screen on all five assets**, so all 10 combinations go to the holdout. The margin is overstated by a start-date artifact (next section).
5. **The ensemble is the stronger candidate in development.** It reduced drawdowns on every asset (29–65%). Fixed SMA 50/200 reduced them strongly only on DBC and SPY, and on SPY only because of the start-date artifact.

---

## Start-date artifact

Scoring begins on 2008-06-25, during the 2008 crash. The registered rule starts flat and waits for a fresh crossover, and the first upward crossover for SPY, EEM and DBC came in 2009. Every rule therefore sat in T-bills through the worst of 2008 while buy and hold fell 47% (SPY), 57% (EEM) and 76% (DBC). That is a mechanical effect of the start date, not timing skill.

Shifting the start forward one year removes it:

| SPY | From 2008-06 | From 2009-06 |
|---|---|---|
| Fixed SMA 50/200: drawdown reduction | 32% | 0% |
| Fixed SMA 50/200: Sharpe vs buy and hold | −0.02 | −0.31 |
| Ensemble: drawdown reduction | 65% | 48% |
| Ensemble: Sharpe vs buy and hold | +0.11 | −0.18 |

**Effect on the study.** This affects the development figures, including the screen, which every combination would still pass on the shifted start except fixed 50/200 on SPY (0%), EEM (−30%) and TLT (−7%). **It does not affect the holdout.** Holdout positions continue from the development history, so no rule starts flat in 2021.

---

## Stage 1: event study (RQ1)

Forward returns from the open after each upward crossover, compared with all days in the same period. Stationary block bootstrap (mean block 20 days for 5- and 20-day horizons, 60 for 60-day), 2,000 resamples.

| | Result |
|---|---|
| Tests | 390 (5 assets × 26 variants × 3 horizons) |
| Raw p < 0.05 | 22 (19.5 expected by chance) |
| Benjamini-Hochberg rejections, q = 0.10 | **0** (mean excess) and 0 (hit rate) |
| Benjamini-Yekutieli rejections | 0 |
| Share of tests with positive excess return | 60% |

| Horizon | Mean excess after a crossover | Share positive | Events per variant |
|---|---|---|---|
| 5 days | +0.05% | 55% | 35 |
| 20 days | +0.24% | 62% | 35 |
| 60 days | +0.41% | 63% | 35 |

By asset (20-day excess): DBC +0.79%, EEM +0.77%, SPY −0.02%, TLT −0.08%, GLD −0.26%. The positive tilt is concentrated in DBC and EEM, but no individual result survives correction. The smallest p-values are negative effects (GLD SMA 50/200 at 60 days, −4.1%, p = 0.010, from 7 events).

## Stage 2: best-of-grid null (RQ1, RQ3)

1,000 joint histories per null, the full 130-variant grid run on each with the registered costs and execution.

| Null | 95th percentile of best Sharpe vs buy and hold | Real best (+0.52) percentile |
|---|---|---|
| **Block bootstrap, mean block 10 (registered)** | **0.64** | **86th** |
| GBM (registered) | 0.43 | 99th |
| Block bootstrap, mean block 5 (sensitivity) | 0.61 | 89th |
| Block bootstrap, mean block 20 (sensitivity) | 0.71 | 78th |

Variants exceeding the 95th percentile under both registered nulls: **0**.

The GBM null is much easier to beat because it has no volatility clustering. Trend rules exit during volatile sell-offs, and GBM never produces those. The bootstrap null keeps them and is the binding test.

| Asset | Best variant | Sharpe vs B&H | Bootstrap 95th pct | Percentile | GBM percentile |
|---|---|---|---|---|---|
| SPY | EMA 20/50 | +0.25 | 0.35 | 86th | 95th |
| EEM | SMA 5/100 | +0.31 | 0.39 | 89th | 95th |
| TLT | SMA 20/100 | +0.09 | 0.28 | 68th | 66th |
| GLD | EMA 50/200 | +0.15 | 0.34 | 73rd | 84th |
| DBC | EMA 5/20 | +0.52 | 0.64 | 87th | 99.5th |

Heatmaps: `figures/1_heatmaps.png`. Null distributions: `figures/2_null.png`.

## Stage 3: regimes (RQ2, RQ4)

Regime labels use only information available at each close. Annualised return of each rule minus buy and hold, by regime, in the development period:

| Asset | Regime (days) | Fixed 50/200 | Ensemble |
|---|---|---|---|
| SPY | up/calm (1,873) | −0.4% | −3.3% |
| SPY | up/volatile (791) | **−13.3%** | **−8.0%** |
| SPY | down/volatile (453) | −4.3% | −2.9% |
| EEM | up/calm (1,616) | −0.4% | −3.4% |
| EEM | down/calm (741) | +6.5% | +7.9% |
| EEM | down/volatile (623) | **−25.2%** | **−6.9%** |
| TLT | up/volatile (1,439) | −2.8% | −2.7% |
| TLT | down/calm (617) | −5.6% | −4.4% |
| GLD | up/calm (1,296) | +1.6% | −1.7% |
| GLD | down/calm (955) | −5.7% | −1.4% |
| GLD | down/volatile (308) | −5.2% | **−7.6%** |
| DBC | down/calm (1,294) | +12.5% | +13.2% |
| DBC | down/volatile (623) | −3.9% | −5.6% |
| DBC | up/calm (991) | −4.7% | −1.8% |

Regimes with fewer than 250 days are omitted. Bold marks a shortfall above the registered 5-point limit (criterion 3, which is judged on the holdout).

- **Rules lose most in volatile regimes,** where whipsaws cluster, and gain in calm downtrends (EEM, DBC). The 5-point regime limit is likely to be the hardest criterion to meet in the holdout.
- **EMA whipsaws more than SMA on every asset** (losing round trips within 10 days: SPY 106 vs 81, EEM 161 vs 138, TLT 154 vs 114, GLD 169 vs 113, DBC 146 vs 109), as expected.
- **EMA does not exit crashes earlier.** At matched windows, EMA exited first in SPY's 2020 crash (10 of 13 pairs) but later in most other episodes (EEM 2011–16 and 2018–20, TLT 2012–13, GLD 2011–15). The expected trade-off holds for whipsaws only.
- **Fixed 50/200 gave no protection in the 2020 crash:** it was still invested at SPY's trough (−33.7%, the full drawdown). The crash was too fast for a 200-day average.

**Simulated regimes** (200 paths each, 6 years, close execution, averaged over 13 pairs):

| Model | Sharpe vs B&H (SMA / EMA) | Drawdown reduction (SMA / EMA) | Whipsaws per year (SMA / EMA) |
|---|---|---|---|
| Steady bull | −0.27 / −0.27 | 0% / 0% | 0.59 / 0.74 |
| Sudden crash (jumps) | −0.05 / −0.06 | 21% / 21% | 0.71 / 0.93 |
| Range-bound | −0.56 / −0.66 | −64% / −77% | 0.97 / 1.36 |
| Regime switching | −0.12 / −0.12 | 17% / 16% | 0.63 / 0.80 |

The mechanism behaves as expected: no risk-adjusted gain in any model, drawdown protection only where crashes or bear regimes exist, heavy losses in range-bound markets, and more whipsaws for EMA everywhere.

## Stage 4: walk-forward, PBO, screening (RQ5)

**Walk-forward** (each year, hold the variant with the best Sharpe vs buy and hold over the previous 5 years; out of sample 2014–2020):

| Asset | Sharpe vs B&H | CAGR (B&H) | Max drawdown (B&H) | Different picks in 7 years |
|---|---|---|---|---|
| SPY | −0.19 | 7.4% (12.8%) | −22% (−32%) | 6 |
| EEM | −0.01 | 4.1% (5.5%) | −31% (−37%) | 5 |
| TLT | −0.29 | 4.4% (9.0%) | −22% (−18%) | 4 |
| GLD | −0.27 | 2.3% (6.5%) | −16% (−25%) | 3 |
| DBC | +0.40 | −0.1% (−7.3%) | −25% (−60%) | 4 |

With 3- and 7-year windows the sign is unchanged except TLT (+0.08 at 7 years) and EEM (+0.07 at 3 years). DBC is the only asset where it helped, during the 2014–2016 commodity collapse.

**PBO** (10 blocks, 252 splits):

| | SPY | EEM | TLT | GLD | DBC | All 130 |
|---|---|---|---|---|---|---|
| PBO | 0.41 | 0.35 | 0.67 | 0.45 | 0.56 | **0.54** |
| Winner's Sharpe vs B&H, in sample | +0.29 | +0.36 | +0.14 | +0.22 | +0.61 | +0.66 |
| Same, out of sample | −0.03 | +0.05 | −0.14 | −0.14 | +0.24 | −0.02 |

No asset reaches the 0.25 level registered as evidence that selection carries information. The in-sample winner's edge largely disappears out of sample.

**Candidate screening** (registered screen: maximum drawdown below buy and hold's):

| Asset | Candidate | Sharpe vs B&H | Drawdown reduction | CAGR shortfall | Avg invested | Position changes per year | Screen |
|---|---|---|---|---|---|---|---|
| SPY | Fixed 50/200 | −0.02 | 32% | 3.4 pts | 78% | 0.6 | Pass |
| SPY | Ensemble | +0.11 | 65% | 3.1 pts | 76% | 42 | Pass |
| EEM | Fixed 50/200 | −0.11 | 15% | 2.0 pts | 59% | 0.9 | Pass |
| EEM | Ensemble | +0.08 | 45% | −0.6 pts | 58% | 48 | Pass |
| TLT | Fixed 50/200 | −0.14 | 0.4% | 2.7 pts | 63% | 0.9 | Pass (barely) |
| TLT | Ensemble | −0.03 | 29% | 1.8 pts | 62% | 47 | Pass |
| GLD | Fixed 50/200 | +0.07 | 20% | 0.1 pts | 62% | 0.6 | Pass |
| GLD | Ensemble | −0.05 | 28% | 2.0 pts | 58% | 49 | Pass |
| DBC | Fixed 50/200 | +0.27 | 43% | −7.1 pts | 44% | 0.7 | Pass |
| DBC | Ensemble | +0.30 | 61% | −7.7 pts | 45% | 47 | Pass |

All 10 combinations go to the holdout; the Bonferroni correction stays at 10. Drawdown reductions for SPY, EEM and DBC are inflated by the start-date artifact.

"Position changes per year" for the ensemble counts each 1/26 step. The ensemble changes its invested fraction about once a week.

**Robustness** (development period, Sharpe vs B&H / drawdown reduction):

| | 0 bps | 5 bps | 20 bps | 5 bps, no cash | Start +1 year | Start +2 years |
|---|---|---|---|---|---|---|
| SPY fixed | −0.02 / 32% | −0.02 / 32% | −0.03 / 32% | −0.03 / 32% | −0.31 / 0% | −0.35 / 0% |
| SPY ensemble | +0.13 / 65% | +0.11 / 65% | +0.05 / 64% | +0.10 / 65% | −0.18 / 48% | −0.19 / 48% |
| EEM fixed | −0.10 / 15% | −0.11 / 15% | −0.12 / 13% | −0.12 / 14% | −0.26 / −30% | −0.35 / −30% |
| EEM ensemble | +0.11 / 47% | +0.08 / 45% | +0.02 / 39% | +0.07 / 45% | −0.11 / 16% | −0.12 / 16% |
| TLT fixed | −0.13 / 1% | −0.14 / 0% | −0.16 / −2% | −0.15 / 0% | −0.12 / −7% | −0.09 / −7% |
| TLT ensemble | −0.01 / 30% | −0.03 / 29% | −0.10 / 25% | −0.05 / 29% | −0.05 / 11% | −0.02 / 11% |
| GLD fixed | +0.08 / 20% | +0.07 / 20% | +0.06 / 18% | +0.06 / 19% | +0.08 / 20% | +0.05 / 20% |
| GLD ensemble | −0.03 / 31% | −0.05 / 28% | −0.12 / 21% | −0.07 / 28% | −0.02 / 28% | −0.02 / 28% |
| DBC fixed | +0.28 / 44% | +0.27 / 43% | +0.25 / 42% | +0.25 / 41% | +0.06 / 34% | +0.01 / 34% |
| DBC ensemble | +0.33 / 63% | +0.30 / 61% | +0.21 / 55% | +0.27 / 60% | +0.07 / 55% | +0.23 / 55% |

The quarter-rounded ensemble tracks the full ensemble closely (for example SPY +0.08 / 65%, DBC +0.31 / 61% at 5 bps). Results are insensitive to costs and cash, and very sensitive to the start date for SPY and EEM.

**Cash check:** over the development period, BIL returned 0.42% a year and the ^IRX-based rate 0.52%. The gap is consistent with BIL's fees; the cash assumption is reasonable.

## Not yet done

- Weekly-frequency robustness (§8.6) is not run.
- The matched random strategy for criterion 1(b) is built at stage 5, where it is used.

## Points for reassessment before the holdout

1. **Start-date artifact.** The development screen is flattered by starting flat in 2008. It does not affect the holdout. No protocol change is required, but the report must say it.
2. **Ensemble trading frequency.** The ensemble adjusts its position about weekly in 1/26 steps. The quarter-rounded version performs similarly and trades far less, which matters with minimum commissions.
3. **Fixed 50/200 in fast crashes.** It did not exit before the 2020 trough. Its protective value depends on crashes being slow, like 2008 and 2022.
4. **Regime criterion.** Both candidates breached the 5-point regime limit on SPY and EEM in development. Criterion 3 is likely to decide the holdout outcome.
