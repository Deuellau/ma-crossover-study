# Monthly contributions with a cash reserve

Each month $1,000 is contributed on the first trading day and bought at that day's close. **DCA** invests all of it. **Reserve plans** invest $800 and put $200 in T-bills, except in months when a downtrend signal (read from the previous close) is on: then the full $1,000 is invested and the reserve is deployed, either all at once or in six equal monthly tranches. **Random timing** deploys the reserve in the same number of months as the signal, at random (average of 200 draws). **Static 80/20** never deploys. Results are ending wealth relative to DCA over rolling windows, one starting each month. No costs or taxes. No data after 2020-12-31 is used.

## SPY with dividends, 10-year windows starting 1994–2011

204 windows. DCA median ending wealth: $170,447 from $120,000 contributed.

| Plan | Median vs DCA | Worst | Best | Windows beating DCA | Months signal on |
|---|---|---|---|---|---|
| Static 80/20, never deployed | -4.1% | -10.6% | +15.5% | 12% | – |
| Price below 200-day SMA, all at once | -1.2% | -2.7% | -0.8% | 0% | 27% |
| Price below 200-day SMA, over 6 months | -1.5% | -3.8% | -0.3% | 0% |  |
| Price below 200-day SMA, random timing | -0.3% | -1.2% | +0.2% | 14% |  |
| SMA 50 below SMA 200, all at once | -0.9% | -3.6% | +0.2% | 12% | 28% |
| SMA 50 below SMA 200, over 6 months | -1.3% | -3.7% | +0.1% | 7% |  |
| SMA 50 below SMA 200, random timing | -0.2% | -1.1% | +0.2% | 14% |  |
| 10% below peak, all at once | -0.7% | -3.8% | +0.5% | 36% | 49% |
| 10% below peak, over 6 months | -0.4% | -5.4% | +0.9% | 40% |  |
| 10% below peak, random timing | -0.1% | -1.4% | +0.1% | 17% |  |
| 20% below peak, all at once | +0.4% | -5.5% | +2.3% | 58% | 30% |
| 20% below peak, over 6 months | +1.0% | -8.6% | +4.9% | 64% |  |
| 20% below peak, random timing | -0.2% | -5.4% | +0.2% | 16% |  |

## S&P 500 price index, 20-year windows starting 1961–1986

300 windows. DCA median ending wealth: $659,588 from $240,000 contributed.

| Plan | Median vs DCA | Worst | Best | Windows beating DCA | Months signal on |
|---|---|---|---|---|---|
| Static 80/20, never deployed | -5.2% | -13.5% | +18.1% | 29% | – |
| Price below 200-day SMA, all at once | +0.2% | -0.2% | +0.4% | 77% | 33% |
| Price below 200-day SMA, over 6 months | +0.4% | -1.1% | +0.7% | 70% |  |
| Price below 200-day SMA, random timing | +0.0% | -0.4% | +0.1% | 56% |  |
| SMA 50 below SMA 200, all at once | +0.2% | -0.3% | +0.4% | 76% | 31% |
| SMA 50 below SMA 200, over 6 months | +0.5% | -1.3% | +0.8% | 70% |  |
| SMA 50 below SMA 200, random timing | +0.0% | -0.4% | +0.1% | 55% |  |
| 10% below peak, all at once | +0.3% | -2.5% | +0.9% | 60% | 40% |
| 10% below peak, over 6 months | +0.3% | -2.7% | +1.3% | 59% |  |
| 10% below peak, random timing | +0.0% | -0.4% | +0.1% | 56% |  |
| 20% below peak, all at once | +0.7% | -4.3% | +3.0% | 61% | 16% |
| 20% below peak, over 6 months | +0.5% | -4.1% | +4.7% | 58% |  |
| 20% below peak, random timing | +0.1% | -1.3% | +0.3% | 54% |  |

![Ending wealth relative to DCA by window start](figures/cash_reserve_plans.png)
