# Audit index

Where to find the methodology, approach, execution and results for every piece of work in this project, and how to check each one. Status as of 2026-12-01.

---

## 1. Status at a glance

| Part | Status | Holdout (2021 onward) used? |
|---|---|---|
| Registered study, stages 1–4 (development period 2008–2020) | Complete | No |
| Registered study, stage 5 (holdout go/no-go) | Complete: **0 of 10 approved, do not trade** | Yes, once, opened 2026-12-01 00:09:51 SGT |
| Exploratory analyses (§3) | Complete, all run before the holdout was opened | No |

All analysis code lives in the `mastudy` package and is covered by 73 tests (`.venv/bin/python -m pytest`). The state before the holdout was opened is tagged `pre-holdout` in git.

---

## 2. The registered study

### 2.1 Methodology and approach

| What | Where |
|---|---|
| Full method: research questions, data, signals, execution, metrics, null models, regimes, evaluation design, decision criteria, trading specification | [ma_crossover_study_overview.md](ma_crossover_study_overview.md) (protocol v1.0) |
| Every fixed parameter, including power-analysis results | [PREREGISTRATION.md](PREREGISTRATION.md) |
| Frozen copies made before any study data existed (2026-11-30 20:23 SGT) | [registration/2026-11-30/](registration/2026-11-30/) and its `SHA256SUMS` |
| Power analysis behind the registered thresholds | [scripts/power_analysis.py](scripts/power_analysis.py) → [reports/power_analysis.json](reports/power_analysis.json) |

### 2.2 Data

| What | Where |
|---|---|
| Study snapshot (SPY, EEM, TLT, GLD, DBC, ^IRX, BIL; 2006 to 2026-11-27), read-only | [data/raw/](data/raw/) with `DOWNLOAD.json` (download time, yfinance version) and `SHA256SUMS` |
| Quality checks and decisions (one DBC close glitch retained; no corrections) | [scripts/data_quality.py](scripts/data_quality.py) → [reports/data_quality.md](reports/data_quality.md) |
| Holdout guard: every study analysis loads data through `load_development_panel`, which cuts at 2020-12-31 and raises if a later date survives | [src/mastudy/study.py](src/mastudy/study.py), tested in [tests/test_stage_modules.py](tests/test_stage_modules.py) |

### 2.3 Execution: code

| Module | Implements | Tests |
|---|---|---|
| [signals.py](src/mastudy/signals.py) | SMA/EMA, crossover state, tie rule, 2-day execution delay | [test_signals.py](tests/test_signals.py) (incl. no look-ahead) |
| [backtest.py](src/mastudy/backtest.py) | Next-open (or next-close) returns, costs, cash on the uninvested fraction | [test_execution.py](tests/test_execution.py) (incl. no overnight-gap capture), [test_backtest_metrics.py](tests/test_backtest_metrics.py) |
| [metrics.py](src/mastudy/metrics.py) | Sharpe on excess returns, CAGR, drawdown, round trips, whipsaws | [test_backtest_metrics.py](tests/test_backtest_metrics.py), [test_stage_modules.py](tests/test_stage_modules.py) |
| [grid.py](src/mastudy/grid.py) | Parameter grids; evaluating every variant on real or simulated paths | [test_backtest_metrics.py](tests/test_backtest_metrics.py), [test_execution.py](tests/test_execution.py) |
| [events.py](src/mastudy/events.py) | Event study, Benjamini-Hochberg / -Yekutieli, rank correlation | [test_stage_modules.py](tests/test_stage_modules.py) |
| [nulls.py](src/mastudy/nulls.py), [simulate.py](src/mastudy/simulate.py) | Block bootstrap (single, with opens, joint panel), GBM, jump-diffusion, OU, Markov switching | [test_walkforward_pbo_nulls.py](tests/test_walkforward_pbo_nulls.py), [test_stage_modules.py](tests/test_stage_modules.py) |
| [regimes.py](src/mastudy/regimes.py) | Trend × volatility labels, crash episodes, exit lag | [test_stage_modules.py](tests/test_stage_modules.py) (incl. no look-ahead) |
| [walkforward.py](src/mastudy/walkforward.py), [pbo.py](src/mastudy/pbo.py) | Walk-forward selection, ensemble, PBO (CSCV) | [test_walkforward_pbo_nulls.py](tests/test_walkforward_pbo_nulls.py) (incl. selection never sees test-year data) |
| [power.py](src/mastudy/power.py) | Bootstrap interval for a Sharpe-ratio difference (criterion 1a) | [test_power.py](tests/test_power.py) |
| [study.py](src/mastudy/study.py), [data.py](src/mastudy/data.py) | Loading, alignment, rounding, holdout guard, guarded downloads | [test_execution.py](tests/test_execution.py), [test_stage_modules.py](tests/test_stage_modules.py) |

Stages 1–4 run from one script: [scripts/run_development.py](scripts/run_development.py) (about 90 seconds, fixed seeds).

### 2.4 Results

| What | Where |
|---|---|
| Written results for stages 1–4, with tables and caveats | [reports/development_results.md](reports/development_results.md) |
| All numbers | [reports/development/results.json](reports/development/results.json), [reports/development/event_study.csv](reports/development/event_study.csv) |
| Figures: heatmaps, null distributions, candidate growth, PBO | [reports/development/figures/](reports/development/figures/) |

Headline: no event-level signal (0 of 390 tests after correction); no variant beats the best-of-grid null; walk-forward selection fails (PBO 0.54); both candidates pass the development screen on all five assets, but drawdown figures are inflated by starting flat during the 2008 crash.

### 2.5 Stage 5: holdout

| What | Where |
|---|---|
| Criteria, matched random-timing benchmark, one-time access lock | [src/mastudy/holdout.py](src/mastudy/holdout.py), tested in [tests/test_holdout.py](tests/test_holdout.py) |
| Guarded full-data loader | `load_full_panel` in [src/mastudy/study.py](src/mastudy/study.py) |
| Script: `--dry-run` rehearsal on 2018–2020, `--open` for the one real run (checks registration, data hashes, clean commit and `pre-holdout` ancestry first) | [scripts/run_holdout.py](scripts/run_holdout.py) |
| Rehearsal output (stand-in window, not results) | [reports/holdout_dry_run/](reports/holdout_dry_run/) |
| Access record, written before any holdout data was read | [reports/holdout/ACCESS.json](reports/holdout/ACCESS.json): 2026-12-01 00:09:51 SGT, commit `ae2e8729dc` |
| Results | [reports/holdout_results.md](reports/holdout_results.md), [reports/holdout/results.json](reports/holdout/results.json), [reports/holdout/growth.png](reports/holdout/growth.png) |

Headline: 0 of 10 combinations met all four criteria, so the registered decision is **do not trade**. No combination met criterion 1. Criterion 4 (full-sample drawdown ≤ 25%) could be met only by the SPY and TLT ensembles; this was known from development data before the run.

### 2.6 Decisions and departures since registration

No change has been made to the registered rules or thresholds, so the deviation log in `PREREGISTRATION.md` is empty. Judgement calls made within the protocol:

| Item | Decision | Where documented |
|---|---|---|
| DBC close repeated 29 Jul – 2 Aug 2011 | Retained unchanged; negligible effect | [reports/data_quality.md](reports/data_quality.md) |
| Regime analysis | Restricted to 2008–2020, stricter than the protocol's "full sample, descriptive" | [reports/development_results.md](reports/development_results.md) |
| Start-date artifact (flat through 2008) | Reported; affects development figures only, not the holdout | [reports/development_results.md](reports/development_results.md) |
| Power analysis | Run with next-close fills before the next-open engine existed; difference judged immaterial | This file |
| Weekly-frequency robustness | Not yet run | [reports/development_results.md](reports/development_results.md) |
| Matched random strategy for criterion 1(b) | Built at stage 5 by shuffling each rule's in- and out-of-market spells; for the ensemble, each member separately | [src/mastudy/holdout.py](src/mastudy/holdout.py) |

---

## 3. Exploratory analyses (not part of the registered decision)

These were run to answer follow-up questions. None uses data from 2021 onward. Those after the registration date (#4–#8) used development-period study data, which had already been analysed, so their results are exploratory and cannot inform the holdout decision.

| # | Question | Data and period | Method | Code | Results | Finding |
|---|---|---|---|---|---|---|
| 1 | What does the MA grid look like, and does the best pair beat luck? | S&P 500 index 1960–2005; SPY 1996–2005 | 162-variant grid; block-bootstrap best-of-grid null | [exploration/explore.py](exploration/explore.py) | [Interactive explorer](https://claude.ai/artifact/FW5LvXKT6zxs91PapJtF7i) | Best pair at 84th percentile of the null |
| 2 | Does re-picking the best pair work on unseen years? | Same | Walk-forward, ensemble, PBO | [notebooks/01_walk_forward_exploration.ipynb](notebooks/01_walk_forward_exploration.ipynb) | Notebook and explorer | Walk-forward trails buy and hold; ensemble halves drawdowns. Led to the candidate design |
| 3 | How much power does the holdout have? | Simulated from S&P 500 1960–2005 | Injected-edge simulation | [scripts/power_analysis.py](scripts/power_analysis.py) | [reports/power_analysis.json](reports/power_analysis.json) | 14–22% power at a 0.4 Sharpe edge (registered) |
| 4 | Does a cash reserve deployed in downtrends beat monthly investing? | SPY 1994–2020; S&P 500 1960–2005 | Rolling-window contribution simulation with random-timing control | [scripts/cash_reserve_plans.py](scripts/cash_reserve_plans.py), [contrib.py](src/mastudy/contrib.py) | [reports/cash_reserve_plans.md](reports/cash_reserve_plans.md) | Within ±1% of DCA; crossover triggers worse than random |
| 5 | Does the 50/200 spread predict returns? | S&P 500 1960–2005; five study assets 2008–2020 | Rank correlation, long-block bootstrap, BH correction | [scripts/ma_spread.py](scripts/ma_spread.py) | [reports/ma_spread.md](reports/ma_spread.md) | 0 of 12 significant; sign flips between eras |
| 6 | Does growth-trend timing (price + unemployment) work in the US? | S&P 500 1960–2005; SPY 1994–2020 | Rule fixed before running; random-timing control | [scripts/growth_trend.py](scripts/growth_trend.py), [macro.py](src/mastudy/macro.py) | [reports/growth_trend.md](reports/growth_trend.md) | +0.15 Sharpe on SPY, from 2–3 recessions; rule was designed on this data |
| 7 | Does growth-trend work in other countries? | UK, Germany, Japan, Canada, Australia, France, 1980s–2020 | Same rule unchanged, local data | [scripts/growth_trend_intl.py](scripts/growth_trend_intl.py) | [reports/growth_trend_intl.md](reports/growth_trend_intl.md) | Average +0.06; does not beat the plain 200-day rule |
| 8 | Does a model combining trend, spread, unemployment and yield curve predict months? | Seven countries, tested 1990–2020 | Logistic regression, leave-one-country-out and walk-forward | [scripts/combined_model.py](scripts/combined_model.py), [model.py](src/mastudy/model.py) | [reports/combined_model.md](reports/combined_model.md) | Accuracy at or below the base rate; worse than the plain 200-day rule |

Data for #6–#8 (FRED and index downloads) is in [exploration/data/fred/](exploration/data/fred/) and [exploration/data/intl/](exploration/data/intl/). Several FRED files contain values after 2020; every script cuts them at 2020-12-31 before use.

---

## 4. How to reproduce

From the project root, with the virtual environment set up (`python3 -m venv .venv && .venv/bin/pip install -e ".[dev]" scikit-learn`):

```
.venv/bin/python -m pytest                       # 67 tests
.venv/bin/python scripts/data_quality.py         # data checks
.venv/bin/python scripts/run_development.py      # stages 1-4 (~90 s)
.venv/bin/python scripts/power_analysis.py       # ~4 min
.venv/bin/python exploration/explore.py          # explorer data (~40 s)
.venv/bin/python scripts/cash_reserve_plans.py
.venv/bin/python scripts/ma_spread.py
.venv/bin/python scripts/growth_trend.py
.venv/bin/python scripts/growth_trend_intl.py
.venv/bin/python scripts/combined_model.py
.venv/bin/python scripts/run_holdout.py --dry-run  # stage 5 rehearsal; the --open run is one-time and already done
```

All random elements use fixed seeds, so outputs are reproducible.

## 5. Integrity checks

```
cd registration/2026-11-30 && shasum -a 256 -c SHA256SUMS     # registered documents unchanged
cmp PREREGISTRATION.md registration/2026-11-30/PREREGISTRATION.md
cd data/raw && shasum -a 256 -c SHA256SUMS                      # data snapshot unchanged
```

All three passed on 2026-11-30, and again automatically inside the stage-5 run on 2026-12-01 before the holdout was opened.
