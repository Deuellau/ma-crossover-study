# Does the 50/200 SMA spread predict returns?

Spread = SMA50 / SMA200 − 1 at the close. Rank correlation (Spearman) with the forward return from the next fill. 90% intervals and p-values from a stationary block bootstrap with mean block 250 days, because the spread is very persistent and consecutive days are not independent. Benjamini-Hochberg at q = 0.10 across all 12 tests. No data after 2020-12-31.

| Data | Horizon | Rank correlation | 90% interval | p | Significant after correction |
|---|---|---|---|---|---|
| S&P 500 index 1960–2005 | 20 days | +0.030 | -0.031 to +0.078 | 0.36 | no |
| S&P 500 index 1960–2005 | 60 days | +0.055 | -0.054 to +0.147 | 0.39 | no |
| SPY 2008–2020 | 20 days | -0.089 | -0.235 to +0.041 | 0.30 | no |
| SPY 2008–2020 | 60 days | -0.173 | -0.380 to +0.033 | 0.18 | no |
| EEM 2008–2020 | 20 days | -0.045 | -0.189 to +0.049 | 0.51 | no |
| EEM 2008–2020 | 60 days | -0.139 | -0.319 to -0.001 | 0.15 | no |
| TLT 2008–2020 | 20 days | -0.108 | -0.197 to -0.018 | 0.05 | no |
| TLT 2008–2020 | 60 days | -0.192 | -0.361 to -0.017 | 0.06 | no |
| GLD 2008–2020 | 20 days | +0.010 | -0.130 to +0.081 | 0.88 | no |
| GLD 2008–2020 | 60 days | +0.094 | -0.110 to +0.219 | 0.38 | no |
| DBC 2008–2020 | 20 days | -0.056 | -0.208 to +0.059 | 0.50 | no |
| DBC 2008–2020 | 60 days | -0.116 | -0.326 to +0.060 | 0.33 | no |

**Annualised 60-day forward return by spread quintile** (Q1 = most negative spread, Q5 = most positive):

| Data | Q1 | Q2 | Q3 | Q4 | Q5 |
|---|---|---|---|---|---|
| S&P 500 index 1960–2005 | +6.3% | +6.2% | +7.2% | +10.5% | +9.3% |
| SPY 2008–2020 | +11.6% | +18.4% | +11.2% | +11.8% | +7.3% |
| EEM 2008–2020 | +23.1% | +6.5% | +0.1% | -12.2% | +15.0% |
| TLT 2008–2020 | +8.4% | +11.8% | +17.8% | +14.7% | -11.2% |
| GLD 2008–2020 | +12.8% | -5.1% | -6.4% | +25.3% | +8.8% |
| DBC 2008–2020 | +0.5% | +4.7% | -7.8% | -22.1% | -3.5% |
