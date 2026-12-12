# Verification and reproducibility

This document records how the study can be checked: what was claimed, what was fixed in advance and when, what was done and in what order, every departure and error, the known weaknesses, and how to verify each claim independently.

Status as of 2026-12-01 (updated after the follow-up analyses). All times are Singapore time (SGT, UTC+8) unless marked UTC.

---

## 1. What the study claims

**Question.** Do moving-average crossover rules on five ETFs (SPY, EEM, TLT, GLD, DBC) carry information beyond what searching over random data produces, and does any rule meet pre-set criteria for trading?

**Conclusions.**

1. Crossover entries do not predict forward returns: 0 of 390 event-level tests survive false-discovery-rate correction (2008–2020).
2. No individual rule beats the best-of-grid null: the best of 130 variants ranks at the 86th percentile of the block-bootstrap null; the 95th was required.
3. Selecting the best recent rule does not work: walk-forward selection trailed buy and hold on 4 of 5 assets; probability of backtest overfitting (PBO) 0.54.
4. On the one-time holdout (2021-01-04 to 2026-11-27), **0 of 10** registered candidate–asset combinations met all four criteria. The registered decision is **do not trade**.

Results files: [reports/development_results.md](reports/development_results.md) (stages 1–4) and [reports/holdout_results.md](reports/holdout_results.md) (stage 5).

---

## 2. Timeline and the evidence for it

The validity of a pre-registered study rests on order: rules fixed, then data seen, then results. The table separates evidence the project controls (local file times, git dates) from evidence it does not (GitHub's server log).

**File times are no longer checkable.** The file times cited below were read on 1 Dec at about 00:18, before verification. The verification re-runs (1 Dec 00:19–00:25) then rewrote the files for the power analysis, data-quality report, development results, exploratory reports and dry run. Their content is unchanged (check 7), but their file times now show the re-run, so those rows can no longer be confirmed from the files. This was a side effect of re-running every script to confirm reproducibility. The registration copies, data snapshot and `ACCESS.json` were not rewritten.

| Time (SGT) | Event | Evidence | Independent? |
|---|---|---|---|
| 29 Nov | Original plan written; reviewed and revised over several rounds | Conversation history; first version not preserved as a file | No |
| 29 Nov 16:43 | Exploration data downloaded: S&P 500 index, SPY and ^IRX, all **ending 2005-12-31** | File times in `exploration/data/`; last date in each file. The download was run inline and not saved; `scripts/download_exploration_data.py` is a reconstruction made during verification | No |
| 29–30 Nov | Pre-2006 exploration (explorer, walk-forward, PBO); protocol and candidates revised in response (§3.2) | `exploration/`, `notebooks/` | No |
| 30 Nov 20:10 | Power analysis on simulated data drawn from 1960–2005 returns | `reports/power_analysis.json` file time | No |
| 30 Nov 20:22:58 | **Registration**: protocol and pre-registration frozen read-only with SHA-256 fingerprints | `registration/2026-11-30/` file times and `SHA256SUMS` | No |
| 30 Nov 20:23:07 | **Study data downloaded** (2006 to 2026-11-27), 9 seconds after registration | `data/raw/DOWNLOAD.json` (`downloaded_at`) and file times | No |
| 30 Nov 20:23:52 | Data-quality checks on the full snapshot (see §5.3) | `reports/data_quality.md` file time | No |
| 30 Nov ~20:25–20:45 | Next-open execution added to the engine, with tests | Code and tests in commit `c3f65d4` | No |
| 30 Nov 20:48 | Stages 1–4 run on 2008–2020 only | `reports/development/results.json` file time | No |
| 30 Nov 21:10–21:46 | Exploratory analyses #4–#8 (§9), all data cut at 2020-12-31 before use. FRED and international files downloaded 21:23–21:45; the FRED series on disk run to 2026 (§5.3) | Report file times (now overwritten); FRED file times | No |
| 30 Nov 21:55:45 | Commit `c3f65d4` and tag `pre-holdout` | Git (author date) | No |
| **30 Nov 23:56:06** | `main` (= `c3f65d4`) pushed to GitHub | GitHub activity log (15:56:06 UTC) | **Yes** |
| 1 Dec 00:03:01 | Stage-5 rehearsal on 2018–2020 development data | `reports/holdout_dry_run/` | No |
| **1 Dec 00:03:20** | Stage-5 code (commit `ae2e872`) pushed | GitHub activity log (16:03:20 UTC) | **Yes** |
| 1 Dec 00:09:51 | **Holdout opened**: access record written before any holdout data was read | `reports/holdout/ACCESS.json` (names commit `ae2e872`) | No |
| **1 Dec 00:10:40** | Holdout results pushed (commit `fe08901`) | GitHub activity log (16:10:40 UTC) | **Yes** |
| 1 Dec 00:15:30 | Pull request #1 merged into `main` (merge commit `c4faaae`) | GitHub | **Yes** |
| 1 Dec | Verification re-runs, independent cross-check, follow-up analyses; exploratory analyses #9–#11 | Branches `post-holdout` and `extra-rules`, both pushed to GitHub | **Yes** (GitHub push log) |

**What this shows.**

- **Rules and code existed before the holdout results were published: independently verified.** The registered documents in `c3f65d4`, pushed at 23:56:06, are byte-identical to the frozen copies (§10, checks 2 and 5). The code that produced the holdout results was on GitHub at 00:03:20, before the results were pushed at 00:10:40.
- **That the holdout data was unread before 00:09:51 is not independently verified.** The full 2006–2026 snapshot has been on disk since 30 Nov 20:23. GitHub shows when things were *published*, not when data was *read*. Only the local `ACCESS.json` speaks to when holdout data was first used for strategy results, and a local file can be deleted and recreated. The evidence is consistent with a single run, but it is not proof.
- **Rules fixed before the development data: supported only by local evidence.** Registration (20:22:58) precedes the study download (20:23:07) by the copies' file times and the download record, but nothing outside the project's control confirms this. A reader must take the 20:22–20:48 sequence on trust, or treat stages 1–4 as less strongly protected than the published-before-results ordering of stage 5.

---

## 3. Design and registration

### 3.1 What was fixed in advance

Everything in [PREREGISTRATION.md](PREREGISTRATION.md) (governing) and the protocol [ma_crossover_study_overview.md](ma_crossover_study_overview.md):

- Assets, data source, cash rate, sample, scoring start rule.
- The 26-variant grid, entry/exit and tie rules, initial state, next-open execution, return accounting.
- Costs (5 bps per side) and sensitivity levels.
- Event-study horizons and inference; regime definitions; null models and their settings.
- Development/holdout split (2008–2020 / 2021 onward).
- Trading candidates (fixed SMA 50/200; 26-variant ensemble), with walk-forward and PBO as research only.
- Screening rule, four decision criteria with every threshold, the Bonferroni correction for 10 combinations, and the interval method.
- Power-analysis results and their interpretation.

### 3.2 How the design changed before registration

The plan went through several revisions before it was frozen. All of them happened before any 2006+ study data was downloaded, but several were made **after** the pre-2006 exploration.

| Revision | Prompted by |
|---|---|
| Flat periods earn T-bills; adjusted OHLC; next-open execution; tie and warm-up rules | Design review |
| Single selection/validation split replaced by walk-forward + PBO on a development period | Concern that one split's verdict depends on its regime |
| Candidates "top 3 pairs" → "ensemble + walk-forward" | Pre-2006 walk-forward exploration: re-selection failed, ensemble cut drawdowns |
| Candidates → "fixed SMA 50/200 + ensemble"; walk-forward made research only | Wish for a simple on/off rule; 50/200 is conventional and did well pre-2006 |
| Thresholds (30% drawdown cut, 2-point CAGR shortfall, 25% loss limit, 5-point regime limit, PBO 0.25) | Suggested values confirmed by the investor |
| Instrument and currency notes (Singapore resident, UCITS option) | Investor's circumstances |

These choices were informed by S&P 500 data from 1960–2005, which lies outside the study sample, so they do not leak study data. The exploration is disclosed in protocol §9 and pre-registration §13.

### 3.3 Knowledge that could not be excluded

The people designing the study knew the broad market history of 2006–2026 (the 2008 crisis, the 2020 crash, the 2022 bond and equity bear markets). The protocol's prior expectations mention 2022 explicitly. No study data was used before registration, but general knowledge of what happened in the study period could have influenced choices such as including TLT or favouring slow pairs. This is unavoidable in historical backtests and should be weighed accordingly.

---

## 4. Methods and implementation

All logic is in the `mastudy` package; scripts only call it; 82 automated tests.

| Registered item | Code | Tests that check it |
|---|---|---|
| SMA/EMA, crossovers, tie rule, flat start | `signals.py` | Match pandas; known crossover sequences; ties; **no look-ahead** |
| Next-open fills, open-to-open returns, costs, cash | `backtest.py` | Fill prices; **overnight gap after a signal is not captured**; round trip costs twice the per-side cost |
| Metrics (Sharpe on excess returns, CAGR, drawdown, whipsaws) | `metrics.py` | Known values |
| Grid evaluation | `grid.py` | Equals manual backtests |
| Event study, BH/BY corrections | `events.py` | Detects planted signals, not noise |
| Block bootstrap, GBM, simulated regimes | `nulls.py`, `simulate.py` | Index bounds, block length, joint dates, properties |
| Regime labels, crash episodes, exit lag | `regimes.py` | **Labels unchanged when future prices change** |
| Walk-forward, ensemble, PBO | `walkforward.py`, `pbo.py` | **Selection unchanged when test-year data changes**; PBO ≈ 0.5 on noise, ≈ 0 with a real edge |
| Criterion 1(a) interval | `power.py` | Detects large edge; calibrated on no edge |
| Holdout guard, one-time access, criteria, matched random benchmark | `study.py`, `holdout.py` | Development loader cannot return 2021+ dates; access refused the second time; criteria routes; random paths keep trade count and time in market |

---

## 5. Data

### 5.1 Sources

| Data | Source | Where |
|---|---|---|
| Study ETFs, ^IRX, BIL | yfinance 1.8.0, fully adjusted OHLC, downloaded 2026-11-30 20:23:07 | `data/raw/` (read-only, `SHA256SUMS`, `DOWNLOAD.json`) |
| Exploration: S&P 500 index, SPY, ^IRX to 2005 | yfinance, downloaded 2026-11-29 | `exploration/data/` |
| US unemployment; OECD unemployment, short and long rates | FRED public CSV, current (revised) vintages | `exploration/data/fred/`, `exploration/data/intl/` |
| International indices to 2020 | yfinance | `exploration/data/intl/` |

### 5.2 Quality checks

[reports/data_quality.md](reports/data_quality.md): no missing days, gaps, NaNs, impossible prices or OHLC inconsistencies in the five study assets. One probable error retained unchanged: DBC's close repeats for three days (29 Jul – 2 Aug 2011) while the rest of the bar varies; its effect on 50- and 200-day averages is negligible.

### 5.3 Holdout data seen before stage 5

The holdout was not perfectly unseen before stage 5. Holdout-period information was available in three places:

| Source | What it showed or contained | When |
|---|---|---|
| Data-quality report | Last data date; daily moves above 10% (SPY +10.5% on 2025-04-09; GLD −10.3% on 2026-01-30); the cash-rate range, whose maximum (5.348%) fell on 2023-10-06 | 30 Nov 20:23 |
| FRED files on disk | US unemployment and OECD unemployment, short and long rates **through 2026**, including the US 10-year Treasury yield, which drives TLT. Every script cut them at 2020-12-31 before use, but the full files were present | 30 Nov 21:23–21:45 |
| General knowledge | Broad 2021–2026 market history (§3.3) | Throughout |

No strategy, signal or performance figure was computed on holdout data before stage 5, and none of the registered rules or thresholds changed afterwards. The registered rules and thresholds were frozen at 20:22:58, before any of the sources above existed on disk, apart from general knowledge.

---

## 6. Execution

| Stage | Script | Data used | Run |
|---|---|---|---|
| Data checks | `scripts/data_quality.py` | Full snapshot, integrity only | 30 Nov 20:23 |
| 1–4 | `scripts/run_development.py` | 2008–2020 via `load_development_panel` (raises on any 2021+ date) | 30 Nov 20:48, once |
| 5 rehearsal | `scripts/run_holdout.py --dry-run` | 2018–2020 stand-in | 1 Dec 00:03 |
| 5 | `scripts/run_holdout.py --open` | Full snapshot, after preflight checks of registration fingerprints, data fingerprints, clean commit and `pre-holdout` ancestry | 1 Dec 00:09:51, once |

All random elements use fixed seeds.

---

## 7. Results

| Stage | Result | Detail |
|---|---|---|
| 1 Event study | 0 of 390 tests significant after BH correction; 22 raw p < 0.05 vs 19.5 expected by chance | [reports/development_results.md](reports/development_results.md) |
| 2 Null distribution | Best variant (DBC EMA 5/20, +0.52) at 86th percentile (bootstrap) / 99th (GBM); 0 variants pass both | Same |
| 3 Regimes | Rules lose most in volatile regimes; EMA whipsaws more than SMA on every asset; EMA does not reliably exit earlier | Same |
| 4 Walk-forward / PBO / screening | Walk-forward trails on 4 of 5 assets; PBO 0.54; all 10 combinations pass the screen | Same |
| 5 Holdout | 0 of 10 approved; no combination passes criterion 1 | [reports/holdout_results.md](reports/holdout_results.md) |

---

## 8. Departures, implementation decisions and errors

The deviation log in `PREREGISTRATION.md` is empty because no registered rule or threshold was changed. The following were not specified by the registration, departed from it, or were mistakes. Each is listed so its effect can be judged.

### 8.1 Departures from the registered plan

| Item | What happened | Effect |
|---|---|---|
| Weekly-frequency robustness | Registered but not run before the decision. **Done 2026-12-01 per [followups_plan.md](reports/followups_plan.md), committed before the code; results in [followups_results.md](reports/followups_results.md)** | Weekly decisions give similar results: 68 → 70 of 130 variants beat buy and hold; candidates within about ±0.05 Sharpe of their daily versions (DBC fixed −0.08). Development data only |
| Walk-forward continuing through the holdout | Registered (research only) but not run before the decision. **Done 2026-12-01 per [followups_plan.md](reports/followups_plan.md), committed before the code; results in [followups_results.md](reports/followups_results.md)** | Post-decision. Trailed buy and hold on SPY, EEM and DBC; ahead on TLT and GLD; picks changed most years. Research only |
| Sizing decision (fixed fraction vs volatility targeting) | Registered as a development-period decision but **not made before stage 5**, so the registered run used fixed fraction by default. **Done 2026-12-01 per [followups_plan.md](reports/followups_plan.md), committed before the code; results in [followups_results.md](reports/followups_results.md)**. Under the rule fixed in the plan, development data selects **volatility targeting** (average Sharpe vs B&H +0.069 vs +0.049) | **The registered process, followed exactly, would have evaluated the holdout with volatility-targeted sizing.** Re-evaluated on all four criteria ([sizing_check.md](reports/holdout/sizing_check.md)): **0 of 10 approved**, on both the registered and the corrected window. Decision unchanged |
| 10 bps cost level | Computed but not reported. **Done 2026-12-01 per [followups_plan.md](reports/followups_plan.md), committed before the code; results in [followups_results.md](reports/followups_results.md)** | Sharpe differences fall by 0.00–0.05; no conclusion changes |
| Calmar ratio, turnover, average holding period | Registered metrics, not reported. **Done 2026-12-01 per [followups_plan.md](reports/followups_plan.md), committed before the code; results in [followups_results.md](reports/followups_results.md)** | Fixed 50/200 turns over about 1–2 times a year and holds 100–600 days; the ensemble about 5 times a year, holding 30–90 days |
| Best event-level edge in the null distribution | Registered null statistic, not computed before the decision. **Done 2026-12-01 per [followups_plan.md](reports/followups_plan.md), committed before the code; results in [followups_results.md](reports/followups_results.md)** | The best real edge ranks at the 27th, 85th and 84th percentiles of the null (5, 20, 60 days); none reaches the 95th. Confirms stage 1 |
| Regime analysis | Restricted to 2008–2020, stricter than "full sample, descriptive" | None on the decision |
| Power analysis | Run with next-close fills before next-open execution existed | Small; the analysis is descriptive |

### 8.2 Implementation decisions not fixed by the registration

| Decision | Choice made | When |
|---|---|---|
| Matched random benchmark | Shuffle each rule's in- and out-of-market spell lengths (keeps trade count, time in market and holding-period distribution); ensemble = average of members shuffled separately (as registered); 2,000 draws | After stages 1–4, before holdout. **Two consequences found during verification:** (1) with few spells the number of distinct shuffles is small: SPY fixed 50/200 had 3 in-market and 2 out-of-market spells, only 12 distinct shuffles, so its highest attainable percentile was 91.7% and criterion 1(b) could never pass (it also missed the 30% drawdown bar, so the outcome is unchanged). (2) Averaging independently shuffled members spreads the random ensemble's exits over time, which smooths it; the random median drawdown reduction exceeded the real ensemble's on TLT (62% vs 60%), GLD (54% vs 41%) and DBC (33% vs −13%). The benchmark is therefore hard for the ensemble to beat by construction |
| Regime label for a holding day | Label at the previous close | Stage 3 |
| Regime shortfall (criterion 3) | Annualised mean daily difference × 252 (arithmetic) | Stage 3 |
| "Full-sample" drawdown (criterion 4) | Scoring start (2008-06-25) to end of data | Stage 5 |
| GBM null opens | Previous close × (1 + independent normal gap) | Stage 2 |
| Event-study primary statistic | Mean excess forward return; hit rate reported separately | Stage 1 |
| Simulated-regime parameters | Chosen at implementation; descriptive only | Stage 3 |

### 8.3 Errors found

| Error | Found | Effect | Action |
|---|---|---|---|
| **Stage-5 window started one interval early**: the first counted interval runs from the open on 2020-12-31 to the open on 2021-01-04, so one 2020 session is in the holdout figures, contrary to the code comment | Verification, by the independent re-implementation | **No criterion outcome changes**; approved still 0 of 10. Close calls move further from the bar (SPY ensemble 99.45% → 99.15%; EEM ensemble 99.40% → 99.20%) | Registered result kept; comment corrected; [reports/holdout/boundary_check.md](reports/holdout/boundary_check.md) |
| Quality-check script overwrote its hand-written findings section when re-run | Verification re-run | None on data or results | Script now preserves the section |
| Data-quality note dated the negative cash rates to "2008–2015 and 2020"; all seven are 19–27 Mar 2020 | Verification | Documentation only | Note corrected |
| Exploration download code was run inline and never saved | Verification | Data provenance documented only by the files themselves | Reconstruction added: `scripts/download_exploration_data.py` |
| `--verify` ignored lists of different lengths | Verification | Could have missed a truncated result | Fixed; re-verified identical |
| Seven registered items not run or not reported (§8.1) | Verification | Incomplete reporting | All run on 2026-12-01 (§8.1) |
| Sizing decision not made before stage 5, so the holdout used fixed fraction by default; the rule, applied afterwards, selects volatility targeting | Follow-ups | Holdout evaluated with a different sizing from the one the process would have chosen | Re-evaluated with volatility targeting: still 0 of 10 approved ([sizing_check.md](reports/holdout/sizing_check.md)) |
| No test covered the holdout window's edges, so the one-day boundary error was not caught | Verification | — | `holdout_slice` added with three edge tests ([tests/test_followups.py](tests/test_followups.py)) |
| Read-only array in regime labels | Tests, before stage 3 ran | None | Fixed before running |
| Two test expectations set wrongly (power test design; rank-correlation threshold) | Test runs | None (test errors, not code errors) | Tests corrected |
| Exploration only: browser and Python moving averages differed through rounding | Cross-check | Exploration only | Inputs aligned; tie tolerance added |

### 8.4 Known weaknesses

1. **Start-date artifact.** Scoring starts mid-crash (2008-06-25) and rules start flat, so every rule sat out most of 2008. Development drawdown figures, and the criterion-4 full-sample drawdown, are flattered. It does not help any combination pass, since all failed criterion 1.
2. **Low power.** Criterion 1(a) had about a 14–22% chance of detecting a true 0.4 Sharpe advantage. Failing it is inconclusive, not evidence of no edge.
3. **Criterion 4 was nearly decided in advance.** Only the SPY and TLT ensembles could meet it once development data was in; this follows from the registered threshold.
4. **Few independent crash episodes** (2008, 2020, 2022) drive most drawdown results.
5. **Correlated assets** (SPY and EEM) are not independent evidence.
6. **Data.** yfinance is unofficial; adjusted prices can be revised; ^IRX approximates the cash rate (BIL returned 0.42% vs 0.52% a year over 2008–2020); survivorship toward well-known ETFs.
7. **Costs** are a flat 5 bps; minimum commissions, currency conversion and taxes are not modelled.

---

## 9. Exploratory analyses (not confirmatory)

None fed into the registered decision. #1–#8 used no data from 2021 onward. #9–#12 were run after the holdout decision and use holdout data (2021–2026) descriptively; the holdout was not re-evaluated. #4–#12 were run after the development results had been seen, so they are exploratory by construction.

| # | Question | Data | Code → results | Finding |
|---|---|---|---|---|
| 1 | Grid and luck test, pre-2006 | S&P 500 1960–2005; SPY 1996–2005 | `exploration/explore.py` → explorer page | Best pair at 84th percentile of null |
| 2 | Walk-forward, ensemble, PBO, pre-2006 | Same | `notebooks/01_walk_forward_exploration.ipynb` | Re-selection fails; ensemble halves drawdowns |
| 3 | Holdout power | Simulated from 1960–2005 | `scripts/power_analysis.py` → `reports/power_analysis.json` | 14–22% at a 0.4 edge |
| 4 | Cash reserve deployed in downtrends vs monthly investing | SPY 1994–2020; S&P 500 1960–2005 | `scripts/cash_reserve_plans.py` → `reports/cash_reserve_plans.md` | Within ±1% of investing everything |
| 5 | Does the 50/200 spread predict returns? | S&P 500 1960–2005; study assets 2008–2020 | `scripts/ma_spread.py` → `reports/ma_spread.md` | 0 of 12 significant; sign flips by era |
| 6 | Growth-trend timing, US | S&P 500 1960–2005; SPY 1994–2020 | `scripts/growth_trend.py` → `reports/growth_trend.md` | +0.15 Sharpe on SPY from 2–3 recessions; rule designed on this data |
| 7 | Growth-trend, six other countries | 1980s–2020 | `scripts/growth_trend_intl.py` → `reports/growth_trend_intl.md` | Does not replicate |
| 8 | Combined-feature model, leave one country out | Seven countries, tested 1990–2020 | `scripts/combined_model.py` → `reports/combined_model.md` | Accuracy at or below the base rate |
| 9 | Do a monthly 200-day rule, a daily 250-day rule and the SMA 50/200, 20/200 and 50/100 crossovers beat buy and hold? | S&P 500 1960–2005; study ETFs 2008–2020; holdout 2021–2026 (descriptive, already opened) | `scripts/extra_rules.py`, `src/mastudy/rules.py` → `reports/extra_rules.md` | No Sharpe-ratio lower bound above zero in any of 55 cases; drawdown cuts rarely beat random timing and none at a multiple-test-corrected level; not pre-registered |
| 10 | Do breadth, the Deflated Sharpe Ratio, Romano–Wolf, the Reality Check / SPA or purged PBO change the answer, for all 26 pairs plus the monthly 200-day and daily 250-day rules? | Study ETFs 2008–2020 (and pooled holdout, descriptive); S&P 500 1960–2005 | `scripts/multiple_testing.py`, `src/mastudy/multitest.py`, purged `pbo` → `reports/multiple_testing.md` | No risk-adjusted edge under any test (0 of 140 by Romano–Wolf or Deflated Sharpe; Reality Check and SPA p ≥ 0.35). Pooled across the five funds, drawdown cuts beat a timing-preserving common-shift benchmark (exact test over every shift) at the Bonferroni level for 28 rules in 13 rules in development and 12 in the holdout; driven by one crash per period (2008, 2022); benchmark designed after the holdout; not pre-registered |
| 11 | Was the holdout an unusual period, and what advantage does the long history still allow? | S&P 500 1960–2005 (481 rolling windows of the holdout's length); SPY 2008–2020 and 2021–2026 (descriptive) | `scripts/holdout_context.py` → `reports/holdout_context.md` | Holdout results sit between the 12th and 60th percentiles of historical windows (SMA 50/200 at the 43rd); 90% intervals overlap across periods; the 1960–2005 upper bounds are +0.20 to +0.34 (generous to the rules, since the index excludes dividends) |
| 12 | Does a correlation-preserving random-timing benchmark change the verdict, and how much of the holdout result came from cash interest (registered expectation (e))? | Holdout 2021–2026, registered candidates and window (descriptive, already opened) | `scripts/holdout_diagnostics.py` → `reports/holdout/diagnostics.md` | Rotating each candidate's own weight series (1,358 rotations): the SPY ensemble reaches 99.8%, above the 99.5% threshold, but still fails 1(b) on its 3.6-point CAGR shortfall and criteria 2 and 3; GLD ensemble rises from 0.4% to 73.1%. Decision unchanged. Without cash interest, Sharpe differences fall by 0.04–0.29; TLT fixed goes from +0.18 to −0.09 |

FRED files contain values after 2020; every script cuts them at 2020-12-31. The six non-US indices except the DAX exclude dividends, which flatters rules that hold cash.

---

## 10. How to verify

Run from the project root with the environment installed (`python3 -m venv .venv && .venv/bin/pip install -e ".[dev]" scikit-learn`). Each check lists the expected outcome; all were run on 2026-12-01 and passed unless stated.

| # | Check | Command | Expected |
|---|---|---|---|
| 1 | Registered documents unchanged since freezing | `cd registration/2026-11-30 && shasum -a 256 -c SHA256SUMS` | Both `OK` |
| 2 | Working documents equal the frozen copies | `cmp PREREGISTRATION.md registration/2026-11-30/PREREGISTRATION.md` (and the protocol) | No output |
| 3 | Data snapshot unchanged | `cd data/raw && shasum -a 256 -c SHA256SUMS` | 7 `OK` |
| 4 | Registration pushed before the holdout | `gh api "repos/Deuellau/ma-crossover-study/activity" -q '.[] \| "\(.timestamp) \(.activity_type) \(.ref) \(.after[0:7])"'` | `main`/`c3f65d4` at 15:56:06 UTC and `ae2e872` at 16:03:20 UTC, both before the access time in `reports/holdout/ACCESS.json` (16:09:51 UTC) |
| 5 | Registered documents identical at the pushed commit | `git diff c3f65d4 -- PREREGISTRATION.md ma_crossover_study_overview.md registration/` | No output |
| 6 | Tests pass | `.venv/bin/python -m pytest` | 94 passed |
| 7 | Every output reproduces | Run each script in `scripts/` and `exploration/explore.py`, then `git status` | No tracked file changes (the notebook re-executes without error). Also confirmed in a fresh clone of the repository |
| 8 | Holdout results reproduce | `.venv/bin/python scripts/run_holdout.py --verify` | `VERIFIED: recomputed holdout results identical` |
| 9 | Independent re-implementation (pandas only) agrees | `.venv/bin/python scripts/independent_check.py` | `MATCH` (largest difference 0). **Limited scope:** covers only fixed SMA 50/200 (5 of 10 combinations) and four point metrics; it reuses the study's rounding and its window start (including the boundary error); it does not test the intervals, the random benchmark, regimes, criterion 4 or the ensemble |
| 10 | Window-boundary error is immaterial | `.venv/bin/python scripts/holdout_boundary_check.py` | `Criterion outcomes that change: 0` |
| 11 | Development code cannot read holdout dates | Read `load_development_panel` in `src/mastudy/study.py`; test `test_development_panel_rejects_nothing_after_2020` | Cut at 2020-12-31 and raises otherwise |
| 12 | Holdout cannot be opened twice | `.venv/bin/python scripts/run_holdout.py --open` | Refused: "Holdout already opened" (check 8 instead re-reads without recording) |
| 13 | Decision unchanged under the sizing the registered process would have chosen | `.venv/bin/python scripts/holdout_sizing_check.py` | `Approved: 0 of 10` on both windows |
| 14 | Follow-up analyses reproduce | `.venv/bin/python scripts/run_followups.py`, then `git status` | No tracked file changes |

Checks 8–10 re-read holdout data after the decision, for verification only.

---

## 11. Repository map

| Path | Contents |
|---|---|
| `PREREGISTRATION.md`, `ma_crossover_study_overview.md` | Registered plan |
| `registration/2026-11-30/` | Frozen copies and fingerprints |
| `data/raw/` | Study data snapshot |
| `src/mastudy/` | All analysis code |
| `tests/` | 82 tests |
| `scripts/` | One script per analysis, plus verification checks (`independent_check.py`, `holdout_boundary_check.py`, `holdout_sizing_check.py`) and the follow-ups (`run_followups.py`) |
| `reports/` | All results; `development/` and `holdout/` hold the registered stages |
| `exploration/`, `notebooks/` | Pre-2006 exploration and its data |

