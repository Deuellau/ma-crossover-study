# Follow-up analyses: definitions fixed before running

Written 2026-12-01, after the holdout decision (0 of 10 approved, do not trade). It closes the gaps listed in `VERIFICATION.md` §8.1. Where the registration left a detail open, the choice below was made **before** any of these analyses was run, and is committed before the analysis code exists. None of this can change the registered decision.

**Labels used in the results:**
- **Registered, development data:** items the protocol asked for, run on 2008–2020 only.
- **Post-decision, holdout data:** run on 2021–2026 after the decision; descriptive only.

All settings not mentioned here are the registered ones: next-open fills, 5 bps per side, T-bills while flat, scoring start 2008-06-25, fixed seeds.

---

## 1. Test of the holdout window's edges

A helper `holdout_slice(dates, start)` returns the holding intervals that lie wholly on or after `start`: the first interval begins at the open of the first trading day on or after `start`. Tests check that no counted interval begins before `start`, and record that the registered run's convention (`h0 + 1`) includes the interval beginning at the last pre-holdout open. The registered run is not changed.

## 2. Weekly-frequency robustness (registered, development data)

- Decisions only at the close of each week's last trading day; trades fill at the next open; positions held until the next weekly decision.
- Windows converted from days to weeks by dividing by 5 and rounding: short {5, 10, 20, 50} → {1, 2, 4, 10} weeks; long {20, 50, 100, 200} → {4, 10, 20, 40} weeks. This keeps 13 pairs × SMA/EMA = 26 variants. A 1-week SMA is the weekly close itself.
- Averages computed on weekly closes; EMA warm-up 3N weeks. Scoring from the registered start.
- Reported for: fixed SMA 10/40 weeks (the weekly counterpart of 50/200 days) and the 26-variant weekly ensemble, against their daily versions, on Sharpe vs buy and hold, drawdown reduction and CAGR shortfall; plus the share of the 130 weekly variants beating buy and hold.

## 3. Best event-level edge in the null (registered, development data)

- Null: the registered joint stationary block bootstrap (mean block 10 days, same dates across assets), 1,000 histories, calibrated on development data.
- Statistic, per horizon (5, 20, 60 days): the largest event-level excess (mean forward return after upward crossovers minus the all-day mean) across the 130 variants, counting only variants with **at least 5 events** in the window, so that one or two lucky events cannot dominate.
- The real best is compared with the null's 95th percentile, per horizon.

## 4. Sizing decision (registered, development data)

- **Fixed fraction:** the registered default; the candidate's position as is.
- **Volatility targeting:** the position is multiplied by w = min(1, σ* / σ), where σ is the trailing 63-day realised volatility at the signal close and σ* its expanding median over at least 252 observations (the same volatility measure as the registered regime labels); w = 1 before that. The scaled position uses the same two-day execution delay; costs apply to changes in the scaled position.
- **Decision rule:** one choice for all candidates, as registered. Volatility targeting is chosen only if its average Sharpe difference vs buy and hold across the 10 combinations over 2008–2020 exceeds fixed fraction's.
- The holdout effect of the chosen sizing is then shown as post-decision, descriptive only.

## 5. Missing metrics and the 10 bps level

For each candidate–asset combination and for buy and hold, in the development period and (post-decision) the holdout:

- **Calmar ratio:** CAGR ÷ |maximum drawdown|.
- **Turnover:** annualised sum of absolute position changes (one-way, in units of the allocation).
- **Average holding period:** 2 × mean position ÷ mean absolute daily position change, in trading days. For a fully-in-or-out rule this equals the average length of its in-market spells.
- Sharpe vs buy and hold and CAGR at **10 bps** per side, alongside 5 bps.

## 6. Walk-forward through the holdout (registered research item, post-decision)

- As registered for RQ5: per asset, each calendar year hold the study-grid variant with the best net-of-cost Sharpe difference vs buy and hold over the previous 5 complete calendar years; selections continue through 2021–2026, each year using only data before it.
- Reported: the yearly picks and 2021–2026 performance vs buy and hold. Research only; walk-forward was never a trading candidate.
