# WTI Crude Oil Futures – Price & Volatility Analysis

> A production-quality quantitative analytics project covering WTI Crude Oil (CL1!)
> daily price data from 2020 to present. Built for trading, data analytics, and
> energy sector portfolio applications.

---

## Overview

This project provides a complete end-to-end data analysis pipeline for WTI Crude Oil
futures. It covers data ingestion and cleaning, feature engineering, statistical analysis,
professional visualisations, and an automated analyst-grade report — all driven by a
single command.

The dataset spans one of the most volatile periods in crude oil market history:
the COVID-19 demand collapse (April 2020), the post-pandemic supply squeeze,
the Russia-Ukraine geopolitical shock (2022), and subsequent normalisation.

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| **Python 3.10+** | Core language |
| **Pandas** | Data loading, cleaning, time-series manipulation |
| **NumPy** | Vectorised numerical operations |
| **Matplotlib** | All chart rendering (dark finance theme) |
| **Seaborn** | Monthly heatmap |
| **SciPy** | Statistical tests, KDE, VaR calculations |
| **Jupyter** | Interactive exploration notebook |

---

## Project Structure

```
oil_market_analysis/
│
├── data/
│   └── wti_crude_oil_historical.csv   ← Raw OHLCV data
│
├── notebooks/
│   └── wti_analysis.ipynb             ← Interactive analysis notebook
│
├── src/
│   ├── __init__.py
│   ├── data_loader.py                 ← Ingestion, parsing, validation
│   ├── features.py                    ← All feature engineering
│   ├── analysis.py                    ← Statistical & market analysis
│   ├── visualisation.py               ← Chart generation (8 charts)
│   └── report.py                      ← Automated markdown report
│
├── outputs/
│   ├── report.md                      ← Generated analyst report
│   └── run.log                        ← Pipeline execution log
│
├── visuals/
│   ├── 01_price_history.png
│   ├── 02_moving_averages.png
│   ├── 03_volatility.png
│   ├── 04_returns_distribution.png
│   ├── 05_drawdown.png
│   ├── 06_monthly_heatmap.png
│   ├── 07_yearly_performance.png
│   └── 08_crossover_signal.png
│
├── main.py                            ← Pipeline entry point
├── requirements.txt
└── README.md
```

---

## Key Features

### Data Engineering
- Robust CSV parser handling Investing.com UK-format exports
- Volume parsing (`307.14K`, `1.20M` → float)
- Date parsing (`DD/MM/YYYY`) with proper timezone-naive datetime index
- Duplicate detection, forward-fill gap handling, and OHLC consistency validation

### Feature Engineering
| Feature | Description |
|---------|-------------|
| Daily Return | Arithmetic close-to-close % change |
| Log Return | Natural log return (additive, time-consistent) |
| SMA-7, 30, 50, 200 | Simple moving averages |
| Rolling Vol (7d, 30d) | Annualised σ of log returns × √252 |
| Momentum (14d) | Price and % rate-of-change |
| High-Low Spread | Intraday range absolute and % of close |
| Drawdown | Peak-to-trough % decline from rolling peak |
| MA Crossover Signal | SMA-7 vs SMA-30 bullish/bearish regime flag |

### Analysis Suite
- Descriptive statistics (mean, std, skewness, kurtosis, Sharpe)
- Historical Value at Risk (VaR) at 95% and 99% confidence
- Conditional VaR (CVaR / Expected Shortfall)
- Maximum drawdown identification (peak, trough, recovery)
- Volatility clustering detection (high-vol regime flagging)
- Trend period identification (bullish/bearish episode extraction)
- Monthly and yearly performance calendars
- Best and worst 10 single-day moves

### Visualisations (Dark Finance Theme)
1. **Price History** – Close price with volume sub-panel
2. **Moving Averages** – SMA-7/30/50/200 with regime shading
3. **Volatility** – 7d and 30d rolling vol with high-vol threshold
4. **Returns Distribution** – Histogram + KDE + normal overlay + VaR lines
5. **Drawdown Chart** – Price with rolling peak and underwater chart
6. **Monthly Heatmap** – Calendar grid of monthly % returns
7. **Yearly Performance** – Annual return bar chart (green/red)
8. **Crossover Signal** – Buy/sell markers on price chart

---

## Sample Insights

> *"WTI exhibits pronounced volatility clustering — once the 30-day annualised
> volatility exceeds 1.5× its long-run mean (~65%), elevated conditions typically
> persist for weeks before normalising. This was particularly evident during the
> COVID-19 storage crisis (April 2020) and the Russia-Ukraine supply shock (2022)."*

> *"The returns distribution is leptokurtic (fat-tailed) with negative skew —
> meaning extreme losses occur more frequently than a Gaussian model predicts.
> This makes standard deviation an unreliable sole measure of risk for WTI exposure."*

> *"The SMA-7/SMA-30 crossover identified multiple high-conviction trend episodes.
> Bullish regimes delivered significantly larger absolute returns than bearish
> periods lasted in days — consistent with crude oil's asymmetric supply-demand dynamics."*

---

## How to Run

### 1. Clone / navigate to the project

```bash
cd oil_market_analysis
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the full pipeline

```bash
python main.py
```

This will:
- Load and clean the data
- Engineer all features
- Run the full analysis suite
- Generate 8 charts → `visuals/`
- Write the analyst report → `outputs/report.md`
- Save the run log → `outputs/run.log`

### 4. Open the interactive notebook

```bash
jupyter notebook notebooks/wti_analysis.ipynb
```

---

## Output Files

| File | Description |
|------|-------------|
| `outputs/report.md` | Full analyst report (markdown) |
| `outputs/run.log` | Pipeline execution log |
| `visuals/*.png` | 8 professional charts |

---

## Data Format

The project expects a CSV with the following Investing.com-style columns:

```
"Date","Price","Open","High","Low","Vol.","Change %"
"24/04/2026","94.40","96.62","97.85","92.68","307.14K","-1.51%"
```

- **Date**: `DD/MM/YYYY`
- **Price**: Close price (USD/bbl)
- **Vol.**: Volume with K/M suffix
- **Change %**: Daily % change with % sign

---

## Skills Demonstrated

- Time-series data wrangling with Pandas
- Financial feature engineering (returns, volatility, momentum, drawdown)
- Quantitative risk metrics (VaR, CVaR, Sharpe, max drawdown)
- Statistical analysis (distribution fitting, skewness/kurtosis)
- Professional data visualisation with Matplotlib/Seaborn
- Modular, production-quality Python code with docstrings
- Automated report generation
- Domain knowledge: commodity markets, energy sector, trading

---

## Author

Built as a portfolio project demonstrating quantitative analysis and data engineering
skills for trading, data analytics, and energy sector roles.

---

*Data sourced from public historical price records. This project is for educational
and portfolio purposes only and does not constitute financial advice.*
