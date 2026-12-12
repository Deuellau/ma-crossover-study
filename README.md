# On the Merit of Moving-Average Crossover Rules Relative to Buy and Hold

Deuel Lau · December 2026 · [Full paper (PDF)](paper/paper.pdf)

Published backtests often report that moving-average crossover rules outperform buy and hold, yet the
rule reported is usually selected after the results are known. We therefore specified every rule, test
and decision criterion before obtaining the data. We then evaluated 130 simple (SMA) and exponential
(EMA) crossover rules on five exchange-traded funds over a 12.5-year development period, and tested two
pre-selected rules once on the subsequent 5.9 years. The rules showed no advantage: crossover signals
did not predict subsequent returns, and the best of the 130 rules performed no better than the best
rule obtained by chance on simulated markets. None of the pre-selected rules satisfied the criteria
fixed in advance. The rules did reduce losses during gradual market declines, but for individual funds
this protection was no greater than that of spending the same length of time out of the market on
randomly chosen days.

**Decision: 0 of 10 rule–fund combinations approved. Do not trade.**

---

## Contents

1. [The question](#1-the-question)
2. [Design at a glance](#2-design-at-a-glance)
3. [Data](#3-data)
4. [Methodology](#4-methodology)
5. [Development-period results](#5-development-period-results)
6. [Holdout results](#6-holdout-results)
7. [Supporting analyses](#7-supporting-analyses)
8. [Limitations](#8-limitations)
9. [Conclusion](#9-conclusion)
10. [Repository and reproduction](#10-repository-and-reproduction)

---

## 1. The question

The "golden cross" is among the most widely cited signals in retail investing. It buys when a short
moving average of the price rises above a long one and sells when it falls back below, and charts of
long histories show it stepping aside from nearly every major bear market. An influential study found
that simple moving-average rules applied to a century of US stock prices outperformed holding the index
(Brock et al., 1992). Part of this reputation is deserved. Slow rules do move to cash during prolonged
declines, such as the fall in long-dated Treasuries in 2022, and the losses they avoid are real.
Whether the timing of those exits adds anything beyond the time spent out of the market is less clear,
and it is the question this study addresses: **do moving-average crossover rules outperform buy and
hold?**

The question cannot be settled by a backtest alone, because of *data snooping*. When many rules are
tested on the same history, the best of them appears profitable even if none has genuine predictive
ability, so its backtest overstates its likely performance on new data. Correcting for the
specification search behind Brock et al.'s rules, Sullivan, Timmermann and White (1999) found that the
best rule's advantage did not persist in the decade following their sample. Two safeguards address the
problem. *Pre-registration* records the rules, tests and decision criteria before the data are
examined. A *holdout* is a final segment of data that is evaluated once, after all other analysis is
complete, and used solely for the decision.

This study applies both safeguards and asks three questions:

1. **Signal.** Do crossover signals predict subsequent returns, and does the best rule outperform the
   best of the same rules applied to simulated markets without timing information?
2. **Selection.** Is selecting the best recent rule effective in later years?
3. **Candidates.** Do two rules specified in advance, a fixed SMA 50/200 rule and an equal-weight
   ensemble of all 26 rules, satisfy four pre-registered criteria on the holdout?

The scope is historical. Each rule is evaluated as a long-or-cash position in a single fund, the form
in which retail investors typically apply the golden cross. Trend following as deployed by
institutional investors combines signals across many low-correlation markets, often with short
positions, and this study does not evaluate that form. Nothing here is investment advice.

## 2. Design at a glance

| Element | Specification |
|---|---|
| Registration | Protocol and pre-registration frozen with SHA-256 fingerprints on 30 November 2026, before the study data were downloaded ([`registration/`](registration/)) |
| Funds | SPY (US equities), EEM (emerging-market equities), TLT (Treasuries over 20 years), GLD (gold), DBC (broad commodities) |
| Rules | SMA and EMA crossovers, short window {5, 10, 20, 50} × long window {20, 50, 100, 200}, short < long: 13 pairs × 2 types = 26 per fund, 130 in total |
| Execution | Signal at the close, trade at the next open; 5 bps per unit traded; cash earns the 13-week Treasury-bill rate |
| Development period | 25 June 2008 – 31 December 2020 (3,151 trading days) |
| Holdout | 4 January 2021 – 27 November 2026 (1,483 trading days), opened once on 1 December 2026 |
| Candidates | Fixed SMA 50/200 and the 26-rule ensemble, on each fund: 10 combinations |
| Decision | Trade a combination only if all four registered criteria hold on the holdout |

## 3. Data

Daily prices for the five funds and the 13-week US Treasury-bill yield, adjusted for dividends and
splits, run from 6 February 2006 to 27 November 2026. The first 600 trading days serve only as a
warm-up, because an exponential average with a 200-day span needs roughly three times its span before
its initial value ceases to influence it. Cash yielded 0.52% a year on average over the development
period and 3.29% over the holdout.

The two periods differ markedly. The development period includes the 2008 financial crisis and a long
spell of near-zero interest rates; the holdout includes the simultaneous fall in stocks and bonds in
2022 and much higher cash yields.

| Fund | Dev. volatility | Dev. CAGR | Dev. max DD | Holdout volatility | Holdout CAGR | Holdout max DD |
|---|---:|---:|---:|---:|---:|---:|
| SPY | 20% | +11.0% | −47% | 17% | +13.5% | −26% |
| EEM | 27% | +3.2% | −57% | 20% | +4.0% | −40% |
| TLT | 15% | +7.6% | −27% | 15% | −7.5% | −44% |
| GLD | 18% | +5.7% | −45% | 18% | +11.2% | −38% |
| DBC | 19% | −8.2% | −76% | 19% | +15.4% | −27% |

*Buy and hold by fund: annualised volatility of open-to-open returns, compound annual growth rate and
maximum drawdown.*

## 4. Methodology

### 4.1 Rules and returns

Let $P_t$ be the closing price on day $t$. The simple and exponential moving averages over $N$ days are

$$
\mathrm{SMA}_N(t)=\frac{1}{N}\sum_{i=0}^{N-1}P_{t-i},\qquad
\mathrm{EMA}_N(t)=\alpha P_t+(1-\alpha)\,\mathrm{EMA}_N(t-1),\quad \alpha=\frac{2}{N+1}.
$$

A rule with short window $s$ and long window $l>s$ is *above* on day $t$ when its short average exceeds
its long one by more than a relative tolerance of $10^{-10}$; its state $z_t\in\{0,1\}$ equals 1 while
above. Each registered rule begins in cash at the scoring start and enters only after its first
crossover.

The position held from the open of day $t-1$ to the open of day $t$ is $w_t=z_{t-2}$, so a signal at
the close of day $t$ earns nothing before the next open. With $r_t=O_t/O_{t-1}-1$ the fund's
open-to-open return and $c_t$ the daily cash rate, the rule's return is

$$
R_t = w_t\,r_t + (1-w_t)\,c_t - \kappa\,\lvert w_t-w_{t-1}\rvert,\qquad \kappa = 5\text{ bps}.
$$

The ensemble holds the average of the 26 rules' positions, so its $w_t$ is the fraction of rules that
are long.

### 4.2 Measures

Each rule is compared with buying and holding the same fund:

- **Sharpe-ratio difference** $\mathrm{SR}(R)-\mathrm{SR}(r)$, where $\mathrm{SR}$ is the annualised
  mean of returns in excess of cash divided by their standard deviation;
- **drawdown reduction** $1-\mathrm{MDD}(R)/\mathrm{MDD}(r)$, where $\mathrm{MDD}$ is the largest
  peak-to-trough decline;
- **CAGR shortfall**, the buy-and-hold growth rate minus that of the rule.

### 4.3 Selection bias in the best rule

When many rules are compared, the largest estimate is biased upwards even if no rule has an advantage.

> **Proposition.** If the estimated Sharpe-ratio differences $D_1,\dots,D_k$ are each normal with mean
> zero and standard deviation $\varsigma$, with arbitrary dependence between them, then
> $$\mathbb{E}\Bigl[\max_{i\le k} D_i\Bigr] \le \varsigma\sqrt{2\ln k}.$$

The proof (paper, Appendix A) applies Jensen's inequality to $e^{\lambda M}$ and optimises over
$\lambda$; only the marginal distributions enter, so the bound holds for any correlation between rules.
For a rule whose returns have correlation $\rho$ with buy and hold over $Y$ years,
$\varsigma\approx\sqrt{2(1-\rho)/Y}$ (Lo, 2002). With $\rho=0.74$ and $Y=12.5$, $\varsigma\approx0.20$,
and with $k=130$ rules the bound is $0.20\times3.12=0.63$. **A best rule with an advantage of this size
could arise from the search alone.** Because crossover rules are strongly correlated, the expected
maximum is lower than the bound, and we estimate it directly by simulation.

### 4.4 Null models, event study and selection

- **Null models.** A stationary block bootstrap (Politis and Romano, 1994; mean block 10 days, same
  dates for all funds) rebuilds a history that keeps volatility clustering, heavy tails and the
  correlation between funds but removes trends longer than about two weeks. Geometric Brownian motion
  (GBM) draws independent normal returns with each fund's mean, volatility and correlation. For 1,000
  histories per model we apply all 130 rules and record the best Sharpe-ratio difference, the
  comparison underlying White's (2000) reality check. A rule is significant only above the 95th
  percentile of this best-of-grid distribution under both models.
- **Event study.** Returns over the 5, 20 and 60 days after each upward crossover are compared with
  returns over the same horizons from all days; $p$-values come from a block bootstrap and the 390 tests
  are corrected with the Benjamini–Hochberg procedure at a 10% false discovery rate.
- **Selection.** Walk-forward selection picks, each January, the rule with the best Sharpe-ratio
  difference over the previous five years. The probability of backtest overfitting (PBO; Bailey et al.,
  2017) splits the period into 10 blocks and, over all 252 ways of choosing half of them, records how
  often the best rule on one half ranks in the bottom half of the other.

### 4.5 Pre-selected rules and decision criteria

Two candidates per fund were registered: the fixed SMA 50/200 rule, chosen on convention and on S&P 500
data from before 2006 (outside the study sample), and the 26-rule ensemble, which involves no
selection. A combination is approved only if **all four** criteria hold on the holdout, after costs:

| # | Criterion | Threshold |
|---|---|---|
| 1 | Performance or protection | (a) the 90% interval for the Sharpe-ratio difference lies above zero; **or** (b) drawdown reduction ≥ 30%, CAGR shortfall ≤ 2 points a year, and the drawdown reduction beats a matched random-timing rule (same trades and holding periods on random dates) in more than 99.5% of 2,000 draws |
| 2 | Stability | The fixed rule's grid neighbours, or the ensemble's SMA and EMA halves, point the same way |
| 3 | Regimes | No regime of at least 250 holdout days trails buy and hold by more than 5 points a year |
| 4 | Loss tolerance | Maximum drawdown from the scoring start to the end of the data no worse than 25% |

Both thresholds in criterion 1 are Bonferroni-adjusted for 10 combinations. A power analysis run before
the study data were obtained showed that criterion 1(a) would detect a true Sharpe-ratio advantage of
0.4 in only 14% of cases for the fixed rule and 22% for the ensemble, so criterion 1(b) was expected to
be the realistic route to approval.

## 5. Development-period results

**Crossover signals did not predict subsequent returns.** Of 390 event tests, 22 had a raw $p$-value
below 0.05, close to the 19.5 expected by chance, and none survived the false-discovery-rate
correction. The average excess return after a crossover was +0.05%, +0.24% and +0.41% over 5, 20 and
60 days.

**The best rule performed no better than chance.** The best of the 130 rules, DBC EMA 5/20, had a
Sharpe-ratio difference of +0.52. That lies at the 86th percentile of the block-bootstrap null (95th
percentile 0.64). The GBM null is easier to exceed because it lacks the volatile spells in which trend
rules move to cash, so the bootstrap is the decisive test. A search over 130 rules in markets without
timing information routinely produced a result of this size. The best backtest was a product of the
search.

![Best rule relative to chance](docs/figures/hero_null.png)

*Best observed Sharpe-ratio difference for each fund and for all 130 rules (dots), against the 95th
percentiles of the best-of-grid distribution under the block-bootstrap (grey) and GBM (green) nulls. A
rule is significant only if its dot lies to the right of both ticks.*

**Selecting the best recent rule was ineffective.** Walk-forward selection over 2014–2020
underperformed buy and hold on four of the five funds and switched between three and six rules in seven
years. PBO was 0.54 across all 130 rules, so the best rule on one half of the data was as likely as not
to rank in the bottom half of the other.

| Fund | Best rule | SR diff. | Null 95th | Percentile | Walk-forward SR diff. | Picks | PBO |
|---|---|---:|---:|---:|---:|---:|---:|
| SPY | EMA 20/50 | +0.25 | 0.35 | 86 | −0.18 | 6 | 0.41 |
| EEM | SMA 5/100 | +0.31 | 0.39 | 89 | −0.01 | 5 | 0.35 |
| TLT | SMA 20/100 | +0.09 | 0.28 | 68 | −0.29 | 4 | 0.67 |
| GLD | EMA 50/200 | +0.15 | 0.34 | 73 | −0.27 | 3 | 0.45 |
| DBC | EMA 5/20 | +0.52 | 0.64 | 87 | +0.40 | 4 | 0.56 |

**Faster rules added noise without protection.** Exponential rules produced more losing round trips
closed within ten days on all five funds (736 against 555), yet exited first in only 2 of 7 crash
episodes. The fixed 50/200 rule gave no protection in the rapid 2020 crash: on SPY it was still fully
invested at the low on 23 March 2020 and took the full 33.7% drawdown.

**Development drawdown figures are flattered by the start date.** All 10 candidate combinations passed
the development screen, and the ensemble cut drawdowns by 28–65%. Scoring began in June 2008, during the
crisis, and every rule started in cash, so the rules avoided most of 2008 while buy and hold on SPY fell
47%. The artefact was an unintended consequence of the registered initialisation rule, which was
applied as written because the registration was frozen. With scoring started a year later, the fixed
rule's drawdown reduction on SPY falls from 32% to 0%. The holdout is unaffected, because every
position there continues from the development history.

## 6. Holdout results

**None of the pre-selected rules satisfied the criteria: 0 of 10 combinations met all four, so the
registered decision is not to trade.** No combination met criterion 1. The highest Bonferroni-adjusted
lower bound for the Sharpe-ratio difference was −0.31, and the highest unadjusted bound −0.15. The
verdict rests on near-zero point estimates as well as on the strictness of the criteria: the
unadjusted Sharpe-ratio differences ranged from −0.11 to +0.18 and were +0.01 and 0.00 for the two SPY
candidates.

| Fund | Candidate | SR diff. | Adj. lower bound | DD cut (%) | CAGR shortfall (pp) | Random pct | C1 | C2 | C3 | C4 |
|---|---|---:|---:|---:|---:|---:|:-:|:-:|:-:|:-:|
| SPY | Fixed 50/200 | +0.01 | −0.56 | 25 | +1.5 | 75.65 | – | – | – | – |
| SPY | Ensemble | 0.00 | −0.49 | 33 | +3.6 | 99.45 | – | – | – | ✓ |
| EEM | Fixed 50/200 | +0.08 | −0.47 | 45 | −1.7 | 80.50 | – | ✓ | ✓ | – |
| EEM | Ensemble | −0.05 | −0.66 | 44 | +0.5 | 99.40 | – | ✓ | – | – |
| TLT | Fixed 50/200 | +0.18 | −0.84 | 64 | −6.6 | 87.40 | – | ✓ | – | – |
| TLT | Ensemble | −0.09 | −0.87 | 60 | −5.2 | 37.95 | – | ✓ | – | ✓ |
| GLD | Fixed 50/200 | −0.05 | −0.67 | 24 | +1.7 | 17.45 | – | ✓ | – | – |
| GLD | Ensemble | +0.18 | −0.31 | 41 | −1.3 | 0.35 | – | ✓ | ✓ | – |
| DBC | Fixed 50/200 | −0.01 | −0.45 | −11 | +1.4 | 16.10 | – | – | – | – |
| DBC | Ensemble | −0.11 | −0.52 | −13 | +4.2 | 0.00 | – | – | – | – |

**The rules reduced losses during gradual declines, by a margin that random timing came close to
matching.** TLT in the 2022 bond decline shows this most clearly. Buy and hold fell 43.8% and lost 7.5%
a year; the fixed 50/200 rule fell 15.7% and lost 0.9% a year. A rule out of the market for the same
total time on random dates did almost as well: the real rule beat 87.4% of random draws, short of the
required 99.5%. In a prolonged, steady decline, any rule that spends substantial time in cash avoids
much of the loss. Time out of the market did most of the work.

![Holdout growth of $1](docs/figures/holdout_growth.png)

*Growth of $1 over the holdout for buy and hold (dashed), the fixed SMA 50/200 rule (blue) and the
ensemble (orange), after costs and with cash earning the Treasury-bill rate.*

**The two equity ensembles came closest, and both fell short.** The EEM ensemble cut drawdowns by 44% at
a cost of 0.5 points of growth and beat 99.40% of random draws, just below the threshold; it also failed
criteria 3 and 4. The SPY ensemble beat 99.45% of draws and gave up 3.6 points of growth a year, above
the 2-point limit.

**Part of the apparent gain was the cash rate.** Registered expectation (e), that interest earned in
cash would account for a material share of any advantage, could be assessed only on the holdout, where
cash yielded 3.29%. Re-running the candidates with cash earning nothing reduced the Sharpe-ratio
differences by 0.04 to 0.29 and cut the number of positive differences from four to two. The fixed rule
on TLT moved from +0.18 to −0.09, so cash interest accounted for all of its advantage.

**Three checks after the decision leave it unchanged.** An independent re-implementation found that the
holdout window included one extra interval from the last trading day of 2020; correcting it changed 0
of 40 criterion outcomes. The registered choice between fixed and volatility-targeted sizing was omitted
before the holdout; applying it afterwards selects volatility targeting and still approves 0 of 10.
Walk-forward selection continued through the holdout trailed buy and hold on three of five funds.

## 7. Supporting analyses

The registered robustness checks come first. The remaining analyses were added after the decision and
cannot change it; they test whether the conclusion depends on the particular tests, rules and period.

**Registered robustness.** Costs of 10 bps reduce Sharpe-ratio differences by at most 0.03. Removing
cash interest has little effect at development-period rates. Weekly decisions keep the candidates within
0.08 of their daily results. Only the start date matters materially, through the artefact described in
Section 5.

**Multiple-testing corrections.** No correction identifies a rule that outperforms buy and hold. These
analyses add two rules to the 26 crossovers: a *monthly* rule that holds the fund when the month-end
close is above its 200-day average, and a *daily 250-day* rule that holds it while the price is above
its 250-day average. The deflated Sharpe ratio (Bailey and López de Prado, 2014) adjusts for the number
of rules tried, sample length, skewness and kurtosis; the Romano–Wolf (2005) stepdown adjusts each
rule's $p$-value for the whole family; the reality check and Hansen's (2005) SPA test ask whether any
rule beats buy and hold.

| Family | Rules | Reality check $p$ | SPA $p$ | Romano–Wolf passes | DSR passes | Best rule | SR diff. | RW $p$ | DSR | PBO (embargo 0 / 20 / 63 days) |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|
| Per fund, 2008–2020 | 140 | 0.37 | 0.52 | 0 | 0 | DBC EMA 5/20 | +0.48 | 0.56 | 0.33 | 0.60 / 0.54 / 0.47 |
| S&P 500, 1960–2005 | 28 | 0.39 | 0.35 | 0 | 0 | Monthly SMA 200 | +0.16 | 0.36 | 0.18 | 0.16 / 0.21 / 0.11 |

Over 1960–2005 the PBO is lower, so rankings were more stable over those decades; even so, the most
consistent rules did not outperform buy and hold.

**Plateaus.** No region of good rules recurs across funds. A rule with genuine timing ability should do
well across a broad region of neighbouring window lengths, and that region should recur across funds.
The number of positive rules ranged from 4 to 25 of 26 by fund, the best pair differed for every fund,
and the average correlation of the grid between two funds was 0.02. DBC is the one broad plateau, and it
reflects a single long decline in commodity prices: the DBC ensemble, which averages that plateau, went
from +0.30 in development to −0.11 in the holdout.

![Sharpe-ratio difference across the grid](docs/figures/grid_heatmap.png)

*Development-period Sharpe-ratio difference for each pair of short and long windows, by fund. Blue
outperforms buy and hold; red underperforms.*

**Representativeness of the holdout.** For US equities, the holdout was an ordinary period for these
rules. Across all 481 windows of the holdout's length in the S&P 500 from 1960 to 2005, the holdout
results on SPY lay between the 12th and 60th percentiles, and the fixed SMA 50/200 rule at the 43rd.
Over the full 46 years, the rules' Sharpe-ratio differences ranged from 0.00 to +0.16, and the upper
ends of their 90% intervals from +0.20 to +0.34. Because the index excludes dividends, these bounds
favour the rules, so the long history limits any advantage to roughly 0.3 or less. The same index
informed the choice of candidates, and no comparably long history exists for the other four funds.

![Representativeness of the holdout](docs/figures/holdout_context.png)

*(a) Each rule's Sharpe-ratio difference in every holdout-length window of the S&P 500, 1960–2005
(grey), and on SPY in the holdout (orange). (b) Estimates with 90% intervals for the full 1960–2005
index, SPY in development and SPY in the holdout.*

**A correlation-preserving random-timing benchmark.** A fairer benchmark leaves the decision unchanged.
The registered benchmark shuffles the ensemble's 26 member rules independently, which produces a
smoother random counterpart than the real ensemble and so flatters the benchmark. Rotating each
candidate's own weight series through all 1,358 offsets keeps the correlation between members and moves
only the timing. Under it, the GLD ensemble's percentile rose from 0.4% to 73.1%. Only the SPY ensemble
cleared 99.5%, at 99.8%, and it still fails criterion 1(b) on its 3.6-point growth shortfall as well as
criteria 2 and 3.

## 8. Limitations

**Limited statistical power.** Over 5.9 years, criterion 1(a) would detect a true advantage of 0.4 in
only 14–22% of cases, and the fixed rule's six-year results in 1960–2005 ranged from −0.26 to +0.49
between the 10th and 90th percentiles. A small advantage could remain undetected in the holdout; the
bound on any advantage rests on the longer history.

**Uneven random-timing benchmark.** The fixed rule on SPY admitted only 12 distinct random
arrangements, so route 1(b) was unattainable for it. The correlation-preserving benchmark above leaves
the decision unchanged.

**Limited breadth.** Five funds in four asset classes are far fewer than the 58 futures markets on which
time-series momentum was established (Moskowitz, Ooi and Pedersen, 2012). The conclusions concern
single-fund rules on these markets and do not address diversified trend-following programmes.

**Few independent crashes.** The 2008, 2020 and 2022 episodes account for most of the protection
measured. Estimates of protection are therefore imprecise; the conclusion about risk-adjusted return
does not depend on them.

**Limited prior exposure to the holdout.** Before the evaluation, data-quality checks displayed the
holdout's final date, two large daily moves and the peak cash rate, and the author knew the broad market
history of the period. No strategy result was computed on holdout data before the evaluation, and no
rule was changed.

**Partly local evidence of ordering.** GitHub's push log shows that the rules were published before the
holdout results. That the registration preceded the data download rests on local file times.

**Simplified costs and data.** Costs are a flat 5 bps, without minimum commissions, currency conversion
or taxes, and prices come from a free provider. Higher costs would widen the gap with buy and hold, so
the simplification favours the rules.

## 9. Conclusion

Moving-average crossover rules did not outperform buy and hold on these five funds once the search over
rules was taken into account and the rules were evaluated on data not used in their selection. Their
signals did not predict returns, the best of 130 rules performed no better than chance, and none of the
pre-selected rules satisfied the holdout criteria. The one persistent effect is mechanical: a slow rule
moves to cash during prolonged declines and reduces losses at a cost in growth, and for individual
funds this protection was no greater than that of random timing with the same time out of the market.
Formal multiple-testing corrections, the grid of window lengths and the 1960–2005 index support this
conclusion, and for US equities the holdout was a typical period.

The broader lesson concerns method. A backtest that selects its rule after the results are known will
usually show an advantage, and specifying the rule, the test and the decision in advance is what makes
the result credible. Whether slow rules held across many asset classes protect better than random
timing in broad declines is a question for a pre-registered test on independent data.

*A backtest chooses its rule after the fact; a credible test chooses it before.*

## 10. Repository and reproduction

```
.
├── PREREGISTRATION.md            # registered hypotheses, candidates and decision criteria
├── ma_crossover_study_overview.md# full protocol (v1.0)
├── registration/2026-11-30/      # frozen copies of both documents with SHA256SUMS
├── VERIFICATION.md               # timeline, departures, errors and how to verify each claim
├── data/raw/                     # study data snapshot (read-only, fingerprinted)
├── src/mastudy/                  # analysis package: signals, backtest, nulls, PBO, holdout, tests
├── scripts/                      # every analysis, one script each
├── tests/                        # 94 tests, including no look-ahead and holdout isolation
├── reports/                      # results as Markdown and JSON
├── exploration/, notebooks/      # pre-2006 exploration that informed the candidates
├── paper/                        # LaTeX source, generated tables and figures, paper.pdf
└── docs/figures/                 # figures used in this README
```

All analytical logic lives in the `mastudy` package and is covered by tests. Every number in the paper
is generated from the stored results by a single script.

```bash
python -m venv .venv && .venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest                       # 94 tests
.venv/bin/python scripts/run_development.py      # development analysis (data cut at 2020-12-31)
.venv/bin/python scripts/run_holdout.py --verify # re-checks the stored holdout result without reopening it
.venv/bin/python scripts/multiple_testing.py     # supporting analyses (post-decision)
.venv/bin/python scripts/holdout_context.py
.venv/bin/python scripts/holdout_diagnostics.py
.venv/bin/python scripts/make_paper.py && make -C paper
```

The holdout was opened once, on 1 December 2026; the access record is
[`reports/holdout/ACCESS.json`](reports/holdout/ACCESS.json), and the evaluation code refuses a second
opening. [`VERIFICATION.md`](VERIFICATION.md) records every departure from the registration, every error
found and the evidence for the order of events.

### References

- Bailey, D. H., Borwein, J. M., López de Prado, M. and Zhu, Q. J. (2017). The probability of backtest
  overfitting. *Journal of Computational Finance*, 20(4), 39–69.
- Bailey, D. H. and López de Prado, M. (2014). The deflated Sharpe ratio. *The Journal of Portfolio
  Management*, 40(5), 94–107.
- Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate. *Journal of the Royal
  Statistical Society: Series B*, 57(1), 289–300.
- Brock, W., Lakonishok, J. and LeBaron, B. (1992). Simple technical trading rules and the stochastic
  properties of stock returns. *The Journal of Finance*, 47(5), 1731–1764.
- Hansen, P. R. (2005). A test for superior predictive ability. *Journal of Business & Economic
  Statistics*, 23(4), 365–380.
- Lo, A. W. (2002). The statistics of Sharpe ratios. *Financial Analysts Journal*, 58(4), 36–52.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial
  Economics*, 104(2), 228–250.
- Politis, D. N. and Romano, J. P. (1994). The stationary bootstrap. *Journal of the American
  Statistical Association*, 89(428), 1303–1313.
- Romano, J. P. and Wolf, M. (2005). Stepwise multiple testing as formalized data snooping.
  *Econometrica*, 73(4), 1237–1282.
- Sullivan, R., Timmermann, A. and White, H. (1999). Data-snooping, technical trading rule performance,
  and the bootstrap. *The Journal of Finance*, 54(5), 1647–1691.
- White, H. (2000). A reality check for data snooping. *Econometrica*, 68(5), 1097–1126.
