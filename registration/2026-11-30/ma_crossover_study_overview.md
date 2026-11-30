# Moving Average Crossover Signals: Predictive Content or Data-Snooping Artefact?

**Study protocol**

| | |
|---|---|
| Document | Study protocol |
| Version | 1.0 |
| Date | 30 November 2026 |
| Status | Approved for execution, subject to registration of `PREREGISTRATION.md` |
| Binding parameters | `PREREGISTRATION.md` (takes precedence over this document where they differ) |

> For research purposes only. Nothing in this document constitutes investment advice.

---

## 1. Objective

The study tests whether moving average (MA) crossover signals carry predictive information about future returns beyond what an equivalent search over random data would produce, and whether any such information survives realistic costs, execution and out-of-sample evaluation.

It has two deliverables:

1. **Research finding:** an estimate of crossover signal quality across asset classes, market regimes and MA types, corrected for the number of variants tested.
2. **Trading decision:** a go/no-go determination against criteria registered before analysis. If a rule passes, it receives a written specification and a paper-trading validation phase before any capital is committed.

A finding that no rule meets the criteria is a valid and complete outcome.

---

## 2. Research questions

| ID | Question |
|---|---|
| RQ1 | Do MA crossover entries produce forward returns above random entry, after correction for multiple testing? |
| RQ2 | Does performance differ between trending and choppy, and calm and volatile, regimes? How much drawdown is incurred before exits trigger in crashes? |
| RQ3 | Do results differ across equities, bonds, gold and commodities? |
| RQ4 | At matched average lag, does the EMA exchange earlier crash exits for more frequent whipsaws relative to the SMA? |
| RQ5 | Does a procedure that re-selects the best variant on past data retain its performance on later data, and does an ensemble that requires no selection do better? |
| RQ6 | Does any candidate meet the registered go/no-go criteria net of costs? |

---

## 3. Data

### 3.1 Universe

| Asset class | Instrument |
|---|---|
| US equities | SPY |
| Emerging-market equities | EEM |
| Long-duration US Treasuries | TLT |
| Gold | GLD |
| Broad commodities | DBC |

EEM is used in preference to EFA because EFA's correlation with SPY (≈0.85–0.9) adds little independent evidence. BTC-USD may be included as a supplementary high-volatility series if the schedule allows; it does not enter the decision.

### 3.2 Specification

| Item | Specification |
|---|---|
| Source | yfinance. Data is downloaded once and archived with its download date. The archived snapshot is the source of truth. |
| Frequency | Daily. Weekly data is used for robustness only. |
| Prices | Fully adjusted OHLC (`auto_adjust=True`). Signals and fills use the same adjusted basis. |
| Cash rate | 13-week T-bill yield (^IRX), converted to a daily rate as (1 + y)^(1/252) − 1. BIL total return is used as a cross-check. |
| Sample | From DBC inception (February 2006) to the download date. |
| Scoring start | The first date on which every variant has finished its warm-up (§4.1), expected in mid-2008 (EMA-200 requires 600 trading days after DBC inception). |

Intraday data is excluded: Yahoo's hourly history covers about two years and omits the 2020 and 2022 drawdowns.

### 3.3 Data quality

- ETFs are used in preference to continuous futures, which contain roll discontinuities.
- Series are checked for gaps, stale prices and outliers before analysis. All corrections are logged.
- Cross-asset correlation (notably SPY and EEM) means that results across assets are not independent evidence. This is accounted for in the null models (§6).

---

## 4. Signal definition

### 4.1 Moving averages

| Type | Definition | Warm-up |
|---|---|---|
| SMA | Equal-weighted mean of the last N closes | N days |
| EMA | Exponential smoothing with α = 2/(N + 1), `adjust=False` | 3N days |

An EMA of span N and an SMA of length N have the same average lag, (N − 1)/2 days, so the two types are compared at equal N. All variants are scored from the common scoring start.

### 4.2 Parameter grid

- Short window ∈ {5, 10, 20, 50}
- Long window ∈ {20, 50, 100, 200}
- Pairs with short < long only: **13 pairs**
- × 2 MA types: **26 variants per asset, 130 in total**

The grid is fixed. No pairs are added after results are observed.

### 4.3 Trading rules

| Rule | Definition |
|---|---|
| Entry | short_t > long_t and short_{t−1} ≤ long_{t−1} |
| Exit | short_t < long_t and short_{t−1} ≥ long_{t−1} |
| Initial state | Flat. The first position requires a fresh crossover after the scoring start. |
| Ties | "Above" requires short − long > 10⁻¹⁰ × long. Exact ties, including those created by floating-point rounding, count as "not above". |
| Position | Long or flat. No short positions. |
| Flat periods | Earn the cash rate. |
| Execution | Signal at the close of day t; fill at the open of day t+1. |
| Return accounting | Open-to-open on adjusted prices while in position. Costs are charged on each change in position, per unit traded. |

---

## 5. Performance measurement

### 5.1 Event level

- Forward returns at 5, 20 and 60 trading days, measured from the t+1 open after each upward crossover.
- Comparison: forward returns from randomly selected days in the same asset and period.
- Hit rate: share of crossovers followed by a positive forward return, compared with the unconditional base rate.
- Inference: stationary block bootstrap with mean block length matched to the horizon (20 days for the 5- and 20-day horizons, 60 days for the 60-day horizon), 2,000 resamples. Overlapping windows make standard t-tests invalid.

### 5.2 Strategy level

- Net-of-cost CAGR, annualised volatility, Sharpe ratio on returns in excess of the cash rate, maximum drawdown, Calmar ratio.
- Trade count, average holding period, time in market (average fraction invested for ensembles), turnover.
- Whipsaws: round trips closed at a loss within 10 trading days.

### 5.3 Benchmarks

1. **Buy and hold** of the same instrument.
2. **Matched random strategy:** for a single variant, the same number of trades and holding-period distribution with random entry dates and cash earned while flat. For the ensemble, each member variant's trades are randomised in this way and the results averaged. The benchmark separates timing skill from the mechanical effect of spending time out of the market, and is the reference for the drawdown criterion (§10, criterion 1b).

---

## 6. Data-snooping control: null distribution

The null distribution answers RQ1 and RQ3: how strong the best single variant appears when no genuine signal exists. It also provides the selection control for any statement about an individual pair.

### 6.1 Null models

All null models are calibrated on the development period only (§8.1).

| Model | Specification |
|---|---|
| Geometric Brownian motion | Per-asset drift and volatility; assets simulated jointly with the development-period correlation matrix. |
| Stationary block bootstrap | Mean block length 10 trading days; identical dates resampled across all assets to preserve cross-correlation. Preserves volatility clustering and fat tails; destroys trends longer than about two weeks. |

Block lengths of 5 and 20 days are reported as sensitivity analysis. Conclusions use 10 days only.

### 6.2 Procedure

1. Generate 1,000 joint histories per null model.
2. Run the full 130-variant grid on each history, with the same costs, cash rate and execution as the real backtest.
3. Record, for each history, the best-of-grid net-of-cost Sharpe-ratio difference versus buy and hold across all 130 variants, and separately across the 26 variants of each asset.
4. An individual variant is described as significant only if it exceeds the 95th percentile of the best-of-grid distribution under **both** null models.

### 6.3 Power analysis

Before real data is acquired, a known Sharpe-ratio advantage of 0.2, 0.4 and 0.6 is injected into the bootstrap null, and the rate at which the holdout test (§10, criterion 1a) detects it is measured with the registered Bonferroni correction (§8.4). The results are recorded in `PREREGISTRATION.md`.

The analysis has been completed (`scripts/power_analysis.py`). With a 6-year holdout and the Bonferroni correction for 10 tests, criterion 1(a) detects a true Sharpe advantage of 0.4 in 22% of simulations for the ensemble and 14% for a single variant, rising to 55% and 37% at 0.6. With no true advantage it passes in under 0.5% of simulations, as designed. Criterion 1(a) therefore has low power. Failing it is reported as inconclusive rather than as evidence that no edge exists, and criterion 1(b) is the more likely route to a pass.

The confidence interval for criterion 1(a) uses a paired stationary block bootstrap of daily observations (mean block length 20 days, 2,000 resamples, percentile interval).

---

## 7. Regime analysis

### 7.1 Observed regimes

All labels use only information available at time t.

| Dimension | Definition |
|---|---|
| Trend | Sign of the trailing 252-day return |
| Volatility | Trailing 63-day realised volatility above or below its expanding-window median; minimum 252 days of history |
| Crash | Price more than 20% below its running peak |

Trend and volatility combine into four regimes: up/calm, up/volatile, down/calm, down/volatile. Crash periods are analysed separately for exit lag.

Moving-average-based regime definitions are excluded as circular. The 252-day trend label remains closely related to a long-window crossover signal, so upward crossovers concentrate in the "up" regime by construction. Regime results for slow pairs are interpreted with this in mind.

### 7.2 Macro regimes (supplementary)

If the schedule allows: Federal Reserve rate cycle (hiking, cutting, on hold) and the 10-year minus 2-year Treasury spread (inverted or normal), from FRED. Series are lagged by their publication delay. Few episodes per regime limit inference; results are descriptive.

### 7.3 Simulated regimes

| Regime | Model |
|---|---|
| Steady bull market | GBM with positive drift and low volatility |
| Sudden crash | Jump-diffusion with negative jumps |
| Range-bound | Ornstein-Uhlenbeck mean-reverting price |
| Regime switching | Three-state Markov switching (bull, bear, high volatility) |

These isolate the mechanism: capture of trends, whipsaws in range-bound markets, delayed exits in crashes, and the SMA–EMA difference in each.

### 7.4 Regime metrics

- Hit rate and forward return relative to random entry, by regime.
- Whipsaw frequency by regime.
- Exit lag: drawdown incurred between the market peak and the exit signal. Peaks are identified ex post, so this measure is descriptive.
- Every holdout result (§10) is also reported by regime, so that the regime composition of the holdout is visible next to the headline figure.

---

## 8. Evaluation design

### 8.1 Sample partition

| Period | Dates | Use |
|---|---|---|
| Development | Scoring start – 31 Dec 2020 | Null calibration, PBO, walk-forward evaluation (out-of-sample years 2014–2020), candidate screening |
| Holdout | 1 Jan 2021 – download date | Accessed once, for the go/no-go decision |

A single selection/validation split is not used. One split yields one out-of-sample result whose verdict depends largely on the regime that period happens to contain. Walk-forward evaluation and PBO replace it, because both test the selection procedure across many periods and regimes.

Regime analysis (§7) may use the full sample descriptively. The trading decision uses the holdout only.

### 8.2 Candidates

Two trading candidates are registered for each asset, giving 10 candidate–asset combinations. Neither is chosen using study data.

| Candidate | Definition |
|---|---|
| **Fixed SMA 50/200** | Fully invested when the 50-day SMA is above the 200-day SMA, otherwise in cash (§4.3). Chosen before registration on convention and on the pre-2006 exploration (§9), so the study period is a genuine out-of-sample test. |
| **Ensemble** | Equal-weight average of the positions of all 26 study variants. The fraction invested each day is the share of variants that are long. No selection is involved. |

**Walk-forward selection (research only, RQ5).** At the start of each calendar year, the variant with the highest net-of-cost Sharpe-ratio difference versus buy and hold over the previous 5 complete calendar years is selected and held for that year. Selections continue through the holdout on the same schedule, using only data before each year. The procedure is evaluated and reported but is not a trading candidate. The 5-year window is the longest that leaves a meaningful number of out-of-sample years (2014–2020) inside the development period, given the mid-2008 scoring start.

### 8.3 Development-period screening

A candidate–asset combination is carried to the holdout only if its maximum drawdown over the development period is lower than buy and hold's.

Position sizing (fixed fraction or volatility targeting) is the only other decision taken on development data, and it is applied to all candidates alike. No parameter, threshold or rule may change.

### 8.4 Multiple-testing control

- All tested variants are counted: pairs × MA types × assets, including regime splits.
- Event-level tests: Benjamini-Hochberg false discovery rate at q = 0.10; Benjamini-Yekutieli as a conservative cross-check.
- Individual-variant claims: best-of-grid null (§6).
- Holdout: Bonferroni correction across the candidate–asset combinations carried forward (at most 10). It applies to the confidence interval in criterion 1(a) and to the random-strategy percentile in criterion 1(b).
- Supplementary: deflated Sharpe ratio, White's reality check.

### 8.5 Probability of backtest overfitting

PBO is estimated by combinatorially symmetric cross-validation (Bailey, Borwein, López de Prado and Zhu, 2017). The development period is split into 10 equal blocks. For each of the 252 ways of assigning 5 blocks to in-sample, the variant with the best in-sample Sharpe-ratio difference is identified and its relative rank out of sample recorded. PBO is the share of splits in which that variant ranks at or below the out-of-sample median. It is computed per asset over the 26-variant grid, and for the full 130-variant grid. PBO answers RQ5 alongside the walk-forward results: a value of 0.25 or below is reported as evidence that picking the best in-sample variant carries information, and a value near 0.5 as evidence that it does not.

### 8.6 Robustness

| Dimension | Variations |
|---|---|
| Transaction costs | 0, 5 (base case), 10, 20 bps per side |
| Cash return | Zero vs T-bill |
| Frequency | Weekly |
| Forward horizons | 5, 20, 60 days |
| Start date | Shifted by one and two years |
| Walk-forward training window | 3 and 7 years |
| Ensemble composition | SMA-only and EMA-only halves; positions rounded to quarters (0, 25, 50, 75, 100%) |
| Null block length | 5, 10 (base case), 20 days |

Robustness results are reported but do not override the registered base case.

---

## 9. Exploratory analysis before registration

The method was trialled on S&P 500 data ending 31 December 2005, which lies wholly outside the study sample. Code is in `exploration/` and `notebooks/01_walk_forward_exploration.ipynb`.

| Finding (index 1960–2005 unless stated; 5 bps, T-bills while flat) | Result |
|---|---|
| Best of 162 variants vs best-of-grid null | 84th percentile (95th required) |
| Walk-forward re-selection (10-year window), out of sample 1970–2005 | Sharpe vs buy and hold −0.07 (study grid) to −0.11 (full grid) |
| Ensemble of 26 study variants, out of sample 1970–2005 | Sharpe vs buy and hold −0.02; maximum drawdown −22% vs −49%; CAGR 7.1% vs 7.5% |
| Fixed SMA 50/200, 1970–2005 | Sharpe vs buy and hold +0.14; maximum drawdown −33% vs −49%; CAGR 9.2% vs 7.5%; about one entry every two years |
| Walk-forward on SPY, out of sample 2001–2005 | Sharpe vs buy and hold +0.40, driven by the 2000–2003 bear market |

These results motivated the candidate design (§8.2): a fixed slow pair and an ensemble, neither selected on study data, with walk-forward selection retained as a research question. They also motivated the regime reporting of holdout results (§7.4). They are not evidence for the study's conclusions. The price index excludes dividends, which favours the rules.

---

## 10. Decision criteria

A candidate–asset combination is approved for trading only if **all** of the following hold on the holdout, net of base-case costs (5 bps per side), with cash earned while flat.

| # | Criterion | Threshold |
|---|---|---|
| 1 | Edge or protection | **(a)** Sharpe-ratio difference versus buy and hold with a 90% block-bootstrap confidence interval entirely above zero, Bonferroni-adjusted; **or** **(b)** maximum drawdown reduced by at least 30% relative to buy and hold, CAGR shortfall no greater than 2 percentage points a year, and the drawdown reduction above the Bonferroni-adjusted percentile of the matched random strategy (99.5th for 10 combinations) |
| 2 | Stability | Fixed SMA 50/200: at least 2 of its 3 grid neighbours (SMA 20/200, SMA 50/100, EMA 50/200) meet criterion 1 in direction (positive Sharpe difference, or drawdown reduction of at least 30%) on the holdout. Ensemble: the SMA-only and EMA-only halves each meet criterion 1 in direction on the holdout |
| 3 | Regime robustness | In no regime with at least 250 observations does the candidate trail buy and hold by more than 5 percentage points a year |
| 4 | Loss tolerance | Maximum full-sample drawdown no greater than 25% |

No separate selection control is needed, because neither candidate is chosen using study data.

If no candidate–asset combination meets all four criteria, the decision is **do not trade**.

Meeting the criteria permits trading but does not require it. A passing candidate may be declined for practical reasons, such as too few trades or holding periods too long to be useful. Declining needs no deviation entry, and the report still states that the candidate passed.

---

## 11. Trading rule specification

Completed only for an approved candidate.

| Field | Specification |
|---|---|
| Instrument | Either the tested US-listed ETF or its Irish-domiciled UCITS equivalent (USD line), at the investor's choice: SPY → CSPX, EEM → EIMI, TLT → IDTL, GLD → IGLN, DBC → CMOD. UCITS funds reduce US dividend withholding from 30% to 15% for a Singapore resident and are not US-situs assets for estate tax |
| Signal source | Signals are always computed on the US-listed ETF, the instrument tested. Orders are placed in the chosen instrument at its next opening auction |
| UCITS eligibility | A UCITS instrument may be traded only if its weekly returns correlate with the US ETF's at 0.95 or above over their common history, and its annual tracking difference is reported. Daily returns are not used because the London and New York closes differ |
| Rule | Fixed SMA 50/200: hold the full allocation when the 50-day SMA is above the 200-day SMA, otherwise cash. Ensemble: hold (allocation × share of the 26 variants that are long) |
| Execution | Signals at the close; market orders at the next open. Market-on-close orders are not permitted |
| Position sizing | A dedicated allocation of 10% of the portfolio, unless volatility targeting is chosen under §8.3. Sizing in live trading matches the backtest |
| Maximum allocation | 25% of the portfolio, after 12 months of live performance consistent with the backtest |
| Assumed costs | 5 bps per side, plus the broker's minimum commission per order. If minimum commissions make single-variant ensemble steps (1/26 of the allocation) uneconomic, the quarter-rounded ensemble from §8.6 is traded only if it also met all criteria |
| Suspension triggers | Live drawdown greater than 1.5 × the backtest maximum; annualised tracking error versus the backtest above 2%; any missed or incorrectly executed signal; average slippage over the first 10 trades above twice the assumed cost |

---

## 12. Paper-trading validation

1. The approved rule runs on an Interactive Brokers paper account.
2. Every signal and fill is recorded in `paper_trading/log.csv`: date, signal, intended price, fill price, slippage, position, P&L.
3. Live results are reconciled daily against the backtest on the same dates.
4. Slow variants may trade only a few times a year. The paper phase therefore validates execution (signal computation, order timing, slippage), not performance.
5. Paper fills do not model opening-auction liquidity or queue position, and are optimistic. Slippage assumptions are confirmed against the first live trades.
6. Live capital is committed at the initial allocation (§11) only once execution reconciles, and is increased only as the live record accumulates.

To test the data, signal, order and logging pipeline before the decision date, a placeholder rule (SPY SMA 50/200) may run on the paper account from 12 December 2026. It is labelled as a pipeline test and is not a candidate.

---

## 13. Assumptions and limitations

- Adjusted prices are accurate, and no future information enters signals, selections or regime labels.
- Costs, slippage and the cash rate are approximations; fills at the open may differ.
- Correlated assets overstate the quantity of independent evidence.
- Historical regimes may not recur; the small number of crash episodes widens uncertainty.
- The trend regime label is related to the signal (§7.1).
- Ex-post measures (crash peaks, exit lag) are descriptive and not used for trading.
- The instrument set contains survivorship bias toward well-established ETFs.
- The ≈6-year holdout has limited power to detect moderate effects (§6.3).
- The development period yields only 7 walk-forward out-of-sample years, all after 2013.
- Taxes, including dividend withholding and UCITS treatment, are excluded or approximated.
- All returns are measured in US dollars. Conversion costs and currency risk for a Singapore-dollar investor are not modelled.
- yfinance is unofficial; the archived snapshot is authoritative.

---

## 14. Prior expectations

Recorded before analysis to allow assessment of the results against them:

- Most individual variants will not exceed the best-of-grid null.
- Walk-forward re-selection will not beat buy and hold on a risk-adjusted basis, and its selections will change frequently.
- The ensemble will reduce drawdowns materially with a small CAGR shortfall, making criterion 1(b) its most likely route to a pass.
- Fixed SMA 50/200 will also reduce drawdowns, but with few trades per asset in the holdout, so its results will carry wide uncertainty.
- Any edge will concentrate in trending regimes and in asset classes other than single equity indices.
- Interest earned while flat will account for a material share of any apparent advantage during 2022–2025.
- EMA variants will exit crashes earlier but whipsaw more than SMA variants.

---

## 15. Deliverables

### 15.1 Repository

```
.
├── PREREGISTRATION.md
├── ma_crossover_study_overview.md
├── pyproject.toml              # installable package: pip install -e ".[dev]"
├── src/mastudy/
│   ├── data.py                 # acquisition, archiving, aligned loading
│   ├── signals.py              # SMA/EMA, crossovers, tie rule, execution delay
│   ├── backtest.py             # positions to returns, costs, cash
│   ├── metrics.py              # Sharpe, CAGR, drawdown
│   ├── grid.py                 # parameter grids, evaluation of every variant
│   ├── nulls.py                # block-bootstrap (and GBM) simulation
│   ├── walkforward.py          # walk-forward selection, ensemble
│   ├── pbo.py                  # probability of backtest overfitting (CSCV)
│   └── power.py                # Sharpe-difference interval for criterion 1(a)
├── scripts/                    # reproducible runs (e.g. power_analysis.py)
├── tests/                      # pytest: rules, costs, no look-ahead, walk-forward isolation, PBO
├── notebooks/                  # analysis and figures only; all logic imported from mastudy
├── exploration/                # pre-2006 trial (outside the study sample) and browser explorer
├── data/{raw,processed}/       # study data snapshot
├── reports/{report.md,figures/}
└── paper_trading/log.csv
```

All analytical logic lives in `mastudy` and is covered by tests. Notebooks contain no logic of their own.

### 15.2 Figures

1. Pair performance heatmaps (short × long) by asset, against the null distribution.
2. Best-of-grid null distribution, with observed values marked.
3. Regime breakdown: hit rate, whipsaws and crash exit lag, SMA versus EMA.
4. Walk-forward selections by year, and out-of-sample growth of the ensemble, walk-forward and buy and hold.
5. PBO logit distributions by asset.
6. Holdout results by regime.
7. Cost sensitivity, with and without cash return.
8. Paper-trading versus backtest equity curves.

### 15.3 Report

A concise report stating the question, the method, the decision and its supporting evidence. Where the holdout cannot distinguish "no edge" from "insufficient power", the report says so explicitly.

---

## 16. Schedule

| Date | Work package |
|---|---|
| 5–6 Dec 2026 | Repository and version control, power analysis on simulated data, registration commit, data acquisition and quality checks |
| 12–13 Dec 2026 | Next-open execution in the engine, event study; pipeline test begins |
| 19–20 Dec 2026 | Null distribution simulations |
| 26–27 Dec 2026 | Regime analysis (observed and simulated) |
| 2–3 Jan 2027 | Walk-forward, ensemble, PBO, screening, robustness |
| 9–10 Jan 2027 | Contingency |
| 16–17 Jan 2027 | Holdout evaluation, go/no-go decision, report |
| Late Jan – Apr 2027 | Paper-trading validation of the approved rule, if any |

**Scope:** 5 instruments, 13 pairs, 2 MA types, 2 trading candidates, 4 regimes. Macro regimes and BTC-USD are supplementary and only if time allows. No parameter is adjusted after the holdout is observed.

---

## 17. Risks and controls

| Risk | Control |
|---|---|
| Scope expansion | Fixed scope (§16) |
| Look-ahead in labels, thresholds, null calibration or selection | Time-t definitions; development-period-only calibration; tests for look-ahead and walk-forward isolation; registration before data acquisition |
| Selection luck | Neither trading candidate is selected on study data; walk-forward and PBO measure the cost of selection as a research question |
| Regime-dependent verdict | Walk-forward across many years; holdout reported by regime |
| Repeated holdout access | Single access, logged |
| Underpowered holdout | Power analysis recorded in advance; reporting distinguishes "no edge" from "undetectable" |
| Over-interpretation of a pass | Paper-trading phase and staged capital allocation |
| Instrument mismatch | UCITS re-validation before trading (§11) |
