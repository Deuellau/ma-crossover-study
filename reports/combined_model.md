# Combined-feature model, leave one country out

Combined-feature model, tested leave-one-country-out and walk-forward.  
  
Fixed before running:  
- Features at the previous close: SMA50/SMA200 - 1; close/SMA200 - 1; unemployment minus its  
  12-month average (month m used from the 10th of month m+2); 10-year minus 3-month yield  
  (month m used from the 10th of month m+1).  
- Logistic regression, features standardised on training data, L2 with C = 1.  
- Monthly decisions on the first trading day; in if predicted P(beat cash) >= 0.5.  
  Secondary: position = predicted probability.  
- For each country and year 1990-2020: train on the other six countries' months that ended  
  before that year. Retrain yearly.  
- Benchmarks checked monthly: buy and hold, 200-day rule, growth-trend. 5 bps per unit of  
  position change; local cash rate while out. Data to 2020-12-31.

## Results by country (monthly, out of sample)

| Country | Period | Plan | Sharpe vs B&H | CAGR | Max drawdown | Time out | Switches |
|---|---|---|---|---|---|---|---|
| US | 1990–2020 | Buy and hold | +0.00 | 7.8% | -55% | 0% | 0 |
| US | 1990–2020 | 200-day rule | +0.18 | 8.2% | -15% | 25% | 36 |
| US | 1990–2020 | Growth-trend | +0.17 | 9.3% | -24% | 15% | 18 |
| US | 1990–2020 | Model (in if p ≥ 0.5) | -0.10 | 6.0% | -55% | 10% | 28 |
| US | 1990–2020 | Model (position = p) | -0.01 | 5.7% | -33% | 46% | 371 |
| UK | 1990–2020 | Buy and hold | +0.00 | 3.2% | -47% | 0% | 0 |
| UK | 1990–2020 | 200-day rule | +0.01 | 3.9% | -19% | 35% | 63 |
| UK | 1990–2020 | Growth-trend | +0.05 | 4.2% | -30% | 13% | 21 |
| UK | 1990–2020 | Model (in if p ≥ 0.5) | +0.14 | 5.3% | -29% | 32% | 32 |
| UK | 1990–2020 | Model (position = p) | +0.00 | 4.0% | -22% | 48% | 371 |
| Germany | 1990–2020 | Buy and hold | +0.00 | 6.7% | -68% | 0% | 0 |
| Germany | 1990–2020 | 200-day rule | +0.06 | 7.0% | -30% | 33% | 45 |
| Germany | 1990–2020 | Growth-trend | +0.01 | 6.8% | -54% | 10% | 15 |
| Germany | 1990–2020 | Model (in if p ≥ 0.5) | +0.04 | 7.4% | -66% | 15% | 28 |
| Germany | 1990–2020 | Model (position = p) | -0.03 | 5.3% | -40% | 44% | 345 |
| Japan | 1990–2020 | Buy and hold | +0.00 | -1.2% | -80% | 0% | 0 |
| Japan | 1990–2020 | 200-day rule | +0.05 | 1.0% | -37% | 50% | 62 |
| Japan | 1990–2020 | Growth-trend | +0.01 | -0.1% | -58% | 27% | 60 |
| Japan | 1990–2020 | Model (in if p ≥ 0.5) | +0.07 | 0.7% | -65% | 12% | 16 |
| Japan | 1990–2020 | Model (position = p) | +0.01 | 0.5% | -44% | 47% | 371 |
| Canada | 1990–2020 | Buy and hold | +0.00 | 4.9% | -48% | 0% | 0 |
| Canada | 1990–2020 | 200-day rule | +0.08 | 5.5% | -25% | 33% | 57 |
| Canada | 1990–2020 | Growth-trend | +0.10 | 6.1% | -29% | 17% | 31 |
| Canada | 1990–2020 | Model (in if p ≥ 0.5) | +0.03 | 5.2% | -43% | 9% | 30 |
| Canada | 1990–2020 | Model (position = p) | -0.01 | 4.4% | -27% | 46% | 371 |
| Australia | 1990–2020 | Buy and hold | +0.00 | 4.7% | -53% | 0% | 0 |
| Australia | 1990–2020 | 200-day rule | +0.04 | 5.4% | -20% | 30% | 56 |
| Australia | 1990–2020 | Growth-trend | -0.01 | 4.7% | -27% | 15% | 40 |
| Australia | 1990–2020 | Model (in if p ≥ 0.5) | +0.08 | 5.9% | -25% | 30% | 46 |
| Australia | 1990–2020 | Model (position = p) | +0.02 | 5.3% | -25% | 48% | 371 |
| France | 1990–2020 | Buy and hold | +0.00 | 3.5% | -62% | 0% | 0 |
| France | 1990–2020 | 200-day rule | +0.01 | 4.0% | -33% | 36% | 57 |
| France | 1990–2020 | Growth-trend | -0.06 | 2.6% | -58% | 15% | 31 |
| France | 1990–2020 | Model (in if p ≥ 0.5) | +0.03 | 4.2% | -36% | 22% | 34 |
| France | 1990–2020 | Model (position = p) | -0.04 | 3.4% | -34% | 46% | 359 |

## Summary across the seven countries

| Plan | Average Sharpe vs B&H | Countries above B&H | Average max drawdown | Average time out |
|---|---|---|---|---|
| Buy and hold | +0.000 | 0 of 7 | -59% | 0% |
| 200-day rule | +0.063 | 7 of 7 | -25% | 35% |
| Growth-trend | +0.039 | 5 of 7 | -40% | 16% |
| Model (in if p ≥ 0.5) | +0.041 | 6 of 7 | -46% | 18% |
| Model (position = p) | -0.008 | 2 of 7 | -32% | 46% |

## Prediction quality

| Country | Model accuracy | Months beating cash (base rate) | Months with all features |
|---|---|---|---|
| US | 54.4% | 60.1% | 100% |
| UK | 54.2% | 52.3% | 100% |
| Germany | 57.1% | 57.7% | 93% |
| Japan | 52.6% | 50.1% | 100% |
| Canada | 56.1% | 56.6% | 100% |
| Australia | 51.5% | 56.1% | 100% |
| France | 54.6% | 54.6% | 98% |

Always predicting 'beats cash' would score the base rate; accuracy above it is the only evidence of skill.

## What the model learned (standardised coefficients, averaged over all yearly refits)

| Feature | Mean | Share of refits positive |
|---|---|---|
| spread_50_200 | +0.095 | 87% |
| price_vs_200 | -0.029 | 46% |
| unemployment_gap | +0.123 | 100% |
| yield_curve | +0.106 | 100% |
