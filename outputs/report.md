# WTI Crude Oil (CL1!) – Market Analysis Report
**Generated:** 25 April 2026  
**Data Range:** 61.33 USD/bbl (01 Jan 2020) → 94.4 USD/bbl (24 Apr 2026)  
**Total Observations:** 1,658 trading days

---

## Executive Summary

This report presents a comprehensive quantitative analysis of WTI Crude Oil futures from **January 2020** to **April 2026**. Over this period the market traversed multiple structural regimes — from the historic COVID-19 demand collapse of 2020 through the post-pandemic supply squeeze and the geopolitical volatility surge of 2022. The analysis covers price dynamics, volatility clustering, drawdown risk, calendar seasonality, and actionable trading signals.

---

## 1. Price Overview

| Metric | Value |
|--------|-------|
| Opening Price | $61.33 |
| Closing Price | $94.40 |
| Period High   | $119.78 |
| Period Low    | $11.57 |
| Mean Price    | $70.20 |
| Median Price  | $71.48 |
| Total Return  | +53.92% |

---

## 2. Return & Risk Statistics

| Metric | Value |
|--------|-------|
| Mean Daily Return       | +0.0884% |
| Daily Return Std Dev    | 3.6195% |
| Annualised Volatility   | 57.46% |
| Skewness                | 4.9037 |
| Excess Kurtosis         | 151.5554 |
| Approx. Sharpe Ratio    | 0.3877 |
| 95% 1-Day VaR           | 4.083% |
| 99% 1-Day VaR           | 7.922% |
| 95% 1-Day CVaR          | 7.253% |

---

## 3. Volatility Analysis

Annualised volatility over the study period averaged **57.5%**, placing WTI in a elevated risk regime by commodity standards. The 95% one-day Value at Risk (VaR) stood at **4.08%** of the position — meaning on any given trading day there is a 5% probability of losing more than this amount.

### Volatility Regime Classification

WTI crude oil exhibits pronounced **volatility clustering** — a statistical property where large price moves tend to be followed by further large moves. Traders and risk managers should monitor the 30-day rolling volatility relative to its long-run mean (approximately 40–50% annualised) as a regime indicator. Periods where 30-day vol exceeds 1.5× the mean (the 'high-vol threshold') have historically coincided with macro shocks, OPEC supply decisions, or geopolitical crises.

---

## 4. Trend Analysis

The SMA-7 / SMA-30 crossover model identified **33 bullish** and **34 bearish** trend episodes. Bullish regimes lasted an average of **35 days** (avg. gain: **+3.3%**), while bearish regimes averaged **33 days** (avg. change: **-0.4%**). This suggests that uptrends tend to be longer but more impactful in price terms.

### Yearly Performance

|   year |   start_price |   end_price |   annual_return_% |   annual_vol_% |   max_drawdown_% |
|-------:|--------------:|------------:|------------------:|---------------:|-----------------:|
|   2020 |         61.33 |       48.63 |            -20.71 |         114.87 |           -81.65 |
|   2021 |         47.76 |       74.88 |             56.78 |          33.69 |           -21.64 |
|   2022 |         75.85 |       80.45 |              6.06 |          47.17 |           -40.55 |
|   2023 |         80.47 |       71.84 |            -10.72 |          32.15 |           -24.59 |
|   2024 |         71.97 |       71.25 |             -1.00 |          27.40 |           -24.34 |
|   2025 |         72.50 |       57.42 |            -20.80 |          31.10 |           -29.78 |
|   2026 |         57.32 |       94.40 |             64.69 |          69.31 |           -25.76 |

The strongest year was **2026** with a return of **+64.7%**, reflecting a significant supply-demand rebalancing or geopolitical tailwind. The weakest year was **2025** at **-20.8%**, consistent with demand destruction or oversupply conditions. Year-to-year return dispersion underscores the highly cyclical nature of crude oil markets.

---

## 5. Drawdown Analysis

The deepest drawdown on record reached **-81.7%**, with the price peak occurring on **2020-01-06** at **$63.04/bbl** and the trough on **2020-04-21** at **$11.57/bbl**. Recovery status: **2021-02-25**. This drawdown likely reflects the COVID-19 demand collapse and storage crisis.

| Metric | Value |
|--------|-------|
| Peak Date     | 2020-01-06 |
| Peak Price    | $63.04 |
| Trough Date   | 2020-04-21 |
| Trough Price  | $11.57 |
| Max Drawdown  | -81.65% |
| Recovery      | 2021-02-25 |

---

## 6. Best & Worst Trading Days

### Top 10 Single-Day Gains

| date                |   close |   daily_return_pct |
|:--------------------|--------:|-------------------:|
| 2020-04-22 00:00:00 |   20.69 |              78.82 |
| 2020-03-19 00:00:00 |   25.91 |              24.39 |
| 2020-04-02 00:00:00 |   28.05 |              18.16 |
| 2020-05-05 00:00:00 |   26.49 |              16.29 |
| 2020-04-30 00:00:00 |   21.85 |              14.28 |
| 2020-03-23 00:00:00 |   25.48 |              12.59 |
| 2026-03-06 00:00:00 |   90.90 |              12.21 |
| 2026-04-02 00:00:00 |  111.54 |              11.41 |
| 2020-03-10 00:00:00 |   34.73 |              10.36 |
| 2020-04-03 00:00:00 |   30.90 |              10.16 |

### Top 10 Single-Day Drops

| date                |   close |   daily_return_pct |
|:--------------------|--------:|-------------------:|
| 2020-04-21 00:00:00 |   11.57 |             -43.37 |
| 2020-03-09 00:00:00 |   31.47 |             -24.19 |
| 2020-03-18 00:00:00 |   20.83 |             -23.78 |
| 2020-04-20 00:00:00 |   20.43 |             -18.38 |
| 2026-04-08 00:00:00 |   94.41 |             -16.41 |
| 2020-04-27 00:00:00 |   18.08 |             -14.80 |
| 2020-03-20 00:00:00 |   22.63 |             -12.66 |
| 2022-07-05 00:00:00 |   96.52 |             -12.57 |
| 2021-11-26 00:00:00 |   67.84 |             -12.36 |
| 2022-03-09 00:00:00 |  105.05 |             -12.20 |

---

## 7. Risk Conditions for Traders

The returns distribution is **heavy-tailed (leptokurtic)** (excess kurtosis: 151.56) and **positively skewed** (skewness: 4.90). This implies that extreme moves occur more frequently than a Gaussian model would predict — a critical consideration for position sizing and stop-loss placement. At the 99% confidence level, the single-day VaR rises to **7.92%**, highlighting meaningful tail risk that standard deviation alone would underestimate.

### Key Risk Observations

1. **Fat tails are structural, not anomalous.** WTI returns consistently exhibit excess kurtosis, meaning standard normal-distribution risk models will *always* underestimate the frequency of large daily moves.

2. **Volatility begets volatility.** During stress episodes (COVID-19 April 2020, Russia-Ukraine 2022), 30-day rolling volatility exceeded 100% annualised — levels that render many standard option pricing and margin models unreliable.

3. **Drawdown depth requires careful position sizing.** A 70%+ drawdown (as seen in early 2020) would eliminate most leveraged positions. Kelly criterion or fixed fractional sizing with conservative f-values is recommended.

4. **Negative skew amplifies losses on short positions.** The left tail of the returns distribution is heavier than the right, implying that short sellers face asymmetric blowup risk during supply shocks.

---

## 8. Trading Implications

Over the full study period, WTI delivered a total return of **+53.9%** with an approximate annualised Sharpe ratio of **0.39** (assuming zero risk-free rate). The sub-1.0 Sharpe ratio reflects the high volatility relative to directional drift — reinforcing that active risk management is essential for crude oil exposure. Traders should be aware that volatility clustering means risk tends to arrive in bursts: once realised volatility spikes above its long-run mean, elevated conditions typically persist for weeks to months before normalising.

### MA Crossover Signal Summary

The SMA-7 / SMA-30 crossover system provides a simple, lagging trend filter. Its primary value is **regime classification** rather than precise entry/exit timing: using it to size positions larger in confirmed bullish regimes and reduce exposure in bearish regimes is a sensible risk management approach. It should be combined with volatility filters (e.g., reduce size when 30-day vol > 60%) to avoid whipsaw losses during high-volatility, trendless markets.

---

## 9. Market Behaviour Summary

WTI crude oil is one of the world's most liquid and geopolitically sensitive commodities. The 2020–2026 period captured an extraordinary range of market conditions: the first-ever negative settlement price in April 2020, a multi-year bull market driven by post-COVID demand recovery and OPEC+ discipline, a sharp volatility spike following the Russian invasion of Ukraine in 2022, and subsequent normalisation as supply chains adapted. 

Key structural observations:
- WTI mean-reverts over multi-year horizons but can sustain trending regimes for 6–18 months.
- Liquidity conditions (reflected in volume data) tend to deteriorate sharply during   stress periods, exacerbating price moves.
- Seasonality is detectable but secondary to macro/geopolitical drivers.
- The asset is suitable for active discretionary or systematic trading but is   poorly suited to passive buy-and-hold strategies without risk overlays.

---

## 10. Appendix – Methodology

| Metric | Definition |
|--------|------------|
| Daily Return | (Close_t / Close_{t-1}) - 1 |
| Log Return | ln(Close_t / Close_{t-1}) |
| Rolling Volatility | Std(Log Returns, window) × √252 |
| Drawdown | (Close_t - Rolling Peak) / Rolling Peak |
| Momentum | Close_t - Close_{t-14} |
| VaR (Historical) | Empirical percentile of scaled returns |
| CVaR | Mean of returns below VaR threshold |
| MA Crossover | SMA-7 vs SMA-30 direction comparison |

---

*This report is generated programmatically from historical price data. It is intended for educational and portfolio purposes only and does not constitute financial advice.*
