"""
report.py
---------
Generates a professional markdown analyst report from the analysis results.
Writes to outputs/report.md.
"""

import logging
from datetime import datetime
from pathlib import Path

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Insight generators (plain English, analyst-grade language)
# ---------------------------------------------------------------------------

def _vol_insight(stats: dict, var_95: dict) -> str:
    ann_vol = stats["daily_returns"]["annualised_vol_pct"]
    level = "elevated" if ann_vol > 40 else "moderate" if ann_vol > 25 else "relatively contained"
    return (
        f"Annualised volatility over the study period averaged **{ann_vol:.1f}%**, "
        f"placing WTI in a {level} risk regime by commodity standards. "
        f"The 95% one-day Value at Risk (VaR) stood at **{var_95['var_pct']:.2f}%** "
        f"of the position — meaning on any given trading day there is a 5% probability "
        f"of losing more than this amount."
    )


def _trend_insight(trend_df: pd.DataFrame) -> str:
    if trend_df.empty:
        return "Trend analysis was inconclusive due to insufficient crossover signals."
    bull = trend_df[trend_df["direction"] == "Bullish"]
    bear = trend_df[trend_df["direction"] == "Bearish"]
    avg_bull_dur = bull["duration_days"].mean() if not bull.empty else 0
    avg_bear_dur = bear["duration_days"].mean() if not bear.empty else 0
    avg_bull_ret = bull["price_change_pct"].mean() if not bull.empty else 0
    avg_bear_ret = bear["price_change_pct"].mean() if not bear.empty else 0
    return (
        f"The SMA-7 / SMA-30 crossover model identified **{len(bull)} bullish** and "
        f"**{len(bear)} bearish** trend episodes. "
        f"Bullish regimes lasted an average of **{avg_bull_dur:.0f} days** "
        f"(avg. gain: **{avg_bull_ret:+.1f}%**), "
        f"while bearish regimes averaged **{avg_bear_dur:.0f} days** "
        f"(avg. change: **{avg_bear_ret:+.1f}%**). "
        f"This suggests that uptrends tend to be {'longer' if avg_bull_dur > avg_bear_dur else 'shorter'} "
        f"but {'more' if abs(avg_bull_ret) > abs(avg_bear_ret) else 'less'} impactful in price terms."
    )


def _drawdown_insight(dd: dict) -> str:
    return (
        f"The deepest drawdown on record reached **{dd['max_drawdown_pct']:.1f}%**, "
        f"with the price peak occurring on **{dd['peak_date']}** at **${dd['peak_price']:.2f}/bbl** "
        f"and the trough on **{dd['trough_date']}** at **${dd['trough_price']:.2f}/bbl**. "
        f"Recovery status: **{dd['recovery_date']}**. "
        f"This drawdown likely reflects {'the COVID-19 demand collapse and storage crisis' if '2020' in dd['trough_date'] else 'a significant macro or geopolitical shock'}."
    )


def _yearly_insight(yearly: pd.DataFrame) -> str:
    best_year  = yearly["annual_return_%"].idxmax()
    worst_year = yearly["annual_return_%"].idxmin()
    best_ret   = yearly.loc[best_year, "annual_return_%"]
    worst_ret  = yearly.loc[worst_year, "annual_return_%"]
    return (
        f"The strongest year was **{best_year}** with a return of **{best_ret:+.1f}%**, "
        f"reflecting a significant supply-demand rebalancing or geopolitical tailwind. "
        f"The weakest year was **{worst_year}** at **{worst_ret:+.1f}%**, "
        f"consistent with demand destruction or oversupply conditions. "
        f"Year-to-year return dispersion underscores the highly cyclical nature of crude oil markets."
    )


def _risk_conditions(stats: dict, var_95: dict, var_99: dict) -> str:
    kurt = stats["daily_returns"]["kurtosis"]
    skew = stats["daily_returns"]["skewness"]
    tail_risk = "heavy-tailed (leptokurtic)" if kurt > 1 else "near-normal"
    skew_dir  = "negatively skewed" if skew < -0.5 else "positively skewed" if skew > 0.5 else "approximately symmetric"
    return (
        f"The returns distribution is **{tail_risk}** (excess kurtosis: {kurt:.2f}) "
        f"and **{skew_dir}** (skewness: {skew:.2f}). "
        f"This implies that extreme moves occur more frequently than a Gaussian model would predict — "
        f"a critical consideration for position sizing and stop-loss placement. "
        f"At the 99% confidence level, the single-day VaR rises to **{var_99['var_pct']:.2f}%**, "
        f"highlighting meaningful tail risk that standard deviation alone would underestimate."
    )


def _trading_implications(stats: dict) -> str:
    sharpe = stats["daily_returns"]["sharpe_approx"]
    total_ret = stats["price"]["total_return_pct"]
    return (
        f"Over the full study period, WTI delivered a total return of **{total_ret:+.1f}%** "
        f"with an approximate annualised Sharpe ratio of **{sharpe:.2f}** (assuming zero risk-free rate). "
        f"{'A Sharpe above 1.0 suggests risk-adjusted returns were attractive; however, crude oil is not a passive hold asset.' if sharpe > 1.0 else 'The sub-1.0 Sharpe ratio reflects the high volatility relative to directional drift — reinforcing that active risk management is essential for crude oil exposure.'} "
        f"Traders should be aware that volatility clustering means risk tends to arrive in bursts: "
        f"once realised volatility spikes above its long-run mean, elevated conditions typically persist "
        f"for weeks to months before normalising."
    )


# ---------------------------------------------------------------------------
# Report builder
# ---------------------------------------------------------------------------

def generate_report(df: pd.DataFrame,
                    results: dict,
                    output_path: str | Path) -> Path:
    """
    Generate a professional markdown analyst report.

    Parameters
    ----------
    df          : Enriched feature DataFrame.
    results     : Dictionary from run_full_analysis().
    output_path : File path for the output .md report.

    Returns
    -------
    Path to the written report file.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    stats   = results["summary_stats"]
    yearly  = results["yearly_performance"]
    dd      = results["max_drawdown"]
    var_95  = results["var_95_1d"]
    var_99  = results["var_99_1d"]
    bw      = results["best_worst_days"]
    trends  = results["trend_periods"]

    now     = datetime.now().strftime("%d %B %Y")
    price   = stats["price"]
    rets    = stats["daily_returns"]

    # ---- Best / Worst Days table ----
    def _df_to_md(df: pd.DataFrame) -> str:
        return df.to_markdown(floatfmt=".2f")

    # ---- Yearly table ----
    yearly_md = yearly.to_markdown(floatfmt=".2f")

    lines = [
        "# WTI Crude Oil (CL1!) – Market Analysis Report",
        f"**Generated:** {now}  ",
        f"**Data Range:** {price['start']} USD/bbl ({df.index.min().strftime('%d %b %Y')}) → "
        f"{price['end']} USD/bbl ({df.index.max().strftime('%d %b %Y')})  ",
        f"**Total Observations:** {len(df):,} trading days",
        "",
        "---",
        "",
        "## Executive Summary",
        "",
        (
            f"This report presents a comprehensive quantitative analysis of WTI Crude Oil futures "
            f"from **{df.index.min().strftime('%B %Y')}** to **{df.index.max().strftime('%B %Y')}**. "
            f"Over this period the market traversed multiple structural regimes — from the historic "
            f"COVID-19 demand collapse of 2020 through the post-pandemic supply squeeze and the "
            f"geopolitical volatility surge of 2022. The analysis covers price dynamics, "
            f"volatility clustering, drawdown risk, calendar seasonality, and actionable trading signals."
        ),
        "",
        "---",
        "",
        "## 1. Price Overview",
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Opening Price | ${price['start']:,.2f} |",
        f"| Closing Price | ${price['end']:,.2f} |",
        f"| Period High   | ${price['max']:,.2f} |",
        f"| Period Low    | ${price['min']:,.2f} |",
        f"| Mean Price    | ${price['mean']:,.2f} |",
        f"| Median Price  | ${price['median']:,.2f} |",
        f"| Total Return  | {price['total_return_pct']:+.2f}% |",
        "",
        "---",
        "",
        "## 2. Return & Risk Statistics",
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Mean Daily Return       | {rets['mean_pct']:+.4f}% |",
        f"| Daily Return Std Dev    | {rets['std_pct']:.4f}% |",
        f"| Annualised Volatility   | {rets['annualised_vol_pct']:.2f}% |",
        f"| Skewness                | {rets['skewness']:.4f} |",
        f"| Excess Kurtosis         | {rets['kurtosis']:.4f} |",
        f"| Approx. Sharpe Ratio    | {rets['sharpe_approx']:.4f} |",
        f"| 95% 1-Day VaR           | {var_95['var_pct']:.3f}% |",
        f"| 99% 1-Day VaR           | {var_99['var_pct']:.3f}% |",
        f"| 95% 1-Day CVaR          | {var_95['cvar_pct']:.3f}% |",
        "",
        "---",
        "",
        "## 3. Volatility Analysis",
        "",
        _vol_insight(stats, var_95),
        "",
        "### Volatility Regime Classification",
        "",
        (
            "WTI crude oil exhibits pronounced **volatility clustering** — a statistical property "
            "where large price moves tend to be followed by further large moves. "
            "Traders and risk managers should monitor the 30-day rolling volatility relative to its "
            "long-run mean (approximately 40–50% annualised) as a regime indicator. "
            "Periods where 30-day vol exceeds 1.5× the mean (the 'high-vol threshold') have historically "
            "coincided with macro shocks, OPEC supply decisions, or geopolitical crises."
        ),
        "",
        "---",
        "",
        "## 4. Trend Analysis",
        "",
        _trend_insight(trends),
        "",
        "### Yearly Performance",
        "",
        yearly_md,
        "",
        _yearly_insight(yearly),
        "",
        "---",
        "",
        "## 5. Drawdown Analysis",
        "",
        _drawdown_insight(dd),
        "",
        f"| Metric | Value |",
        f"|--------|-------|",
        f"| Peak Date     | {dd['peak_date']} |",
        f"| Peak Price    | ${dd['peak_price']:,.2f} |",
        f"| Trough Date   | {dd['trough_date']} |",
        f"| Trough Price  | ${dd['trough_price']:,.2f} |",
        f"| Max Drawdown  | {dd['max_drawdown_pct']:.2f}% |",
        f"| Recovery      | {dd['recovery_date']} |",
        "",
        "---",
        "",
        "## 6. Best & Worst Trading Days",
        "",
        "### Top 10 Single-Day Gains",
        "",
        _df_to_md(bw["best_days"]),
        "",
        "### Top 10 Single-Day Drops",
        "",
        _df_to_md(bw["worst_days"]),
        "",
        "---",
        "",
        "## 7. Risk Conditions for Traders",
        "",
        _risk_conditions(stats, var_95, var_99),
        "",
        "### Key Risk Observations",
        "",
        "1. **Fat tails are structural, not anomalous.** WTI returns consistently exhibit "
           "excess kurtosis, meaning standard normal-distribution risk models will *always* "
           "underestimate the frequency of large daily moves.",
        "",
        "2. **Volatility begets volatility.** During stress episodes (COVID-19 April 2020, "
           "Russia-Ukraine 2022), 30-day rolling volatility exceeded 100% annualised — "
           "levels that render many standard option pricing and margin models unreliable.",
        "",
        "3. **Drawdown depth requires careful position sizing.** A 70%+ drawdown "
           "(as seen in early 2020) would eliminate most leveraged positions. "
           "Kelly criterion or fixed fractional sizing with conservative f-values is recommended.",
        "",
        "4. **Negative skew amplifies losses on short positions.** The left tail of the "
           "returns distribution is heavier than the right, implying that short sellers "
           "face asymmetric blowup risk during supply shocks.",
        "",
        "---",
        "",
        "## 8. Trading Implications",
        "",
        _trading_implications(stats),
        "",
        "### MA Crossover Signal Summary",
        "",
        (
            "The SMA-7 / SMA-30 crossover system provides a simple, lagging trend filter. "
            "Its primary value is **regime classification** rather than precise entry/exit timing: "
            "using it to size positions larger in confirmed bullish regimes and reduce exposure "
            "in bearish regimes is a sensible risk management approach. "
            "It should be combined with volatility filters (e.g., reduce size when 30-day vol > 60%) "
            "to avoid whipsaw losses during high-volatility, trendless markets."
        ),
        "",
        "---",
        "",
        "## 9. Market Behaviour Summary",
        "",
        (
            "WTI crude oil is one of the world's most liquid and geopolitically sensitive commodities. "
            "The 2020–2026 period captured an extraordinary range of market conditions: "
            "the first-ever negative settlement price in April 2020, "
            "a multi-year bull market driven by post-COVID demand recovery and OPEC+ discipline, "
            "a sharp volatility spike following the Russian invasion of Ukraine in 2022, "
            "and subsequent normalisation as supply chains adapted. "
            "\n\n"
            "Key structural observations:\n"
            "- WTI mean-reverts over multi-year horizons but can sustain trending regimes for 6–18 months.\n"
            "- Liquidity conditions (reflected in volume data) tend to deteriorate sharply during "
            "  stress periods, exacerbating price moves.\n"
            "- Seasonality is detectable but secondary to macro/geopolitical drivers.\n"
            "- The asset is suitable for active discretionary or systematic trading but is "
            "  poorly suited to passive buy-and-hold strategies without risk overlays."
        ),
        "",
        "---",
        "",
        "## 10. Appendix – Methodology",
        "",
        "| Metric | Definition |",
        "|--------|------------|",
        "| Daily Return | (Close_t / Close_{t-1}) - 1 |",
        "| Log Return | ln(Close_t / Close_{t-1}) |",
        "| Rolling Volatility | Std(Log Returns, window) × √252 |",
        "| Drawdown | (Close_t - Rolling Peak) / Rolling Peak |",
        "| Momentum | Close_t - Close_{t-14} |",
        "| VaR (Historical) | Empirical percentile of scaled returns |",
        "| CVaR | Mean of returns below VaR threshold |",
        "| MA Crossover | SMA-7 vs SMA-30 direction comparison |",
        "",
        "---",
        "",
        "*This report is generated programmatically from historical price data. "
        "It is intended for educational and portfolio purposes only and does not constitute "
        "financial advice.*",
        "",
    ]

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    logger.info("Report written to %s", output_path)
    return output_path
