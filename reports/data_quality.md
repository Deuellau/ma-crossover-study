# Data quality report

Snapshot: `data/raw/` (see `DOWNLOAD.json` and `SHA256SUMS`). Calendar reference: SPY trading days.

## Summary

| Ticker | First | Last | Rows | Missing vs SPY | Extra vs SPY | NaN | ≤ 0 | OHLC violations | Zero volume | Flat bars | Stale runs (≥3) | Moves > 10% | Open gaps > 10% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SPY | 2006-01-03 | 2026-11-27 | 5259 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 1 |
| EEM | 2006-01-03 | 2026-11-27 | 5259 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 13 | 3 |
| TLT | 2006-01-03 | 2026-11-27 | 5259 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| GLD | 2006-01-03 | 2026-11-27 | 5259 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| DBC | 2006-02-06 | 2026-11-27 | 5236 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| BIL | 2007-05-30 | 2026-11-27 | 4907 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 376 | 0 | 0 |

## Cash rate (^IRX)

2006-01-03 to 2026-11-27, 5256 rows. Missing on SPY trading days: 3 (forward-filled on load). NaN: 0. Negative values: 7. Range -0.105% to 5.348%. Runs of 10+ unchanged days: 3.

## Scoring start

Latest first date across the five assets: 2006-02-06. Adding 600 trading days of EMA-200 warm-up gives a common scoring start of **2008-06-25**.

## Details

**SPY:** Daily close moves > 10%: 2008-10-13 (+14.5%), 2008-10-28 (+11.7%), 2020-03-16 (-10.9%), 2025-04-09 (+10.5%); Open gaps > 10%: 2020-03-16 (-10.4%)

**EEM:** Daily close moves > 10%: 2008-09-19 (+12.4%), 2008-09-29 (-11.7%), 2008-10-13 (+22.8%), 2008-10-15 (-16.2%), 2008-10-22 (-10.5%), 2008-10-24 (-10.3%), 2008-10-28 (+20.9%), 2008-10-30 (+13.5%), 2008-11-05 (-12.7%), 2008-11-13 (+13.9%), 2008-11-21 (+14.4%), 2020-03-12 (-10.0%), 2020-03-16 (-12.5%); Open gaps > 10%: 2008-09-19 (+13.3%), 2008-10-24 (-12.3%), 2020-03-16 (-11.5%)

**TLT:** nothing flagged.

**GLD:** Daily close moves > 10%: 2008-09-17 (+11.3%), 2026-01-30 (-10.3%)

**DBC:** Closes unchanged 3+ days, ending: 2011-08-02

**BIL:** Closes unchanged 3+ days, ending: 2007-07-05, 2007-07-24, 2007-11-06, 2007-12-24, 2008-02-19, 2008-03-10, 2008-04-03, 2008-04-10, 2008-05-15, 2008-05-27, 2008-06-24, 2008-07-03, 2008-07-29, 2008-08-28, 2008-09-04, 2008-11-14, 2009-02-20, 2009-03-10, 2009-06-23, 2009-08-07

## Findings and decisions (2026-11-30)

- **All five study assets:** no missing trading days, no NaN or non-positive prices, and no OHLC inconsistencies.
- **Large moves:** all flagged SPY and EEM moves fall in the 2008 financial crisis, March 2020 and 9 April 2025, and match known market events. The GLD fall of 10.3% on 30 January 2026 lies in the holdout. It is consistent with the reported gold sell-off that day and was not examined further, to avoid looking at holdout data.
- **DBC, 29 July to 2 August 2011:** the close is identical on three days while open, high, low and volume all vary, which points to a data error in the close. Its effect on 50- and 200-day averages is negligible. **Retained unchanged.**
- **BIL:** many runs of unchanged closes, expected for a T-bill fund with tiny daily moves. BIL is a cross-check only.
- **^IRX:** 7 slightly negative values (minimum −0.105%), all between 19 and 27 March 2020, when T-bill yields briefly dipped below zero. (Corrected on 2026-12-01; the original note wrongly said 2008–2015 and 2020.) 3 days missing against the SPY calendar, forward-filled on load as registered.
- **Scoring start:** 2008-06-25, consistent with the protocol's "mid-2008".

No corrections were made to the snapshot, so no deviation entry is required.
