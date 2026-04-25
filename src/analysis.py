"""
analysis.py
-----------
Statistical and market analysis functions for WTI crude oil data.

Functions return structured dictionaries (JSON-serialisable where possible)
so results can be consumed by both the report generator and the notebook.
"""

import logging
import numpy as np
import pandas as pd
from scipy import stats

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Descriptive Statistics
# ---------------------------------------------------------------------------

def summary_statistics(df: pd.DataFrame) -> dict:
    """
    Compute key descriptive statistics for price and returns.
    """
    r = df["daily_return"].dropna()
    close = df["close"]

    return {
        "price": {
            "start":       round(float(close.iloc[0]), 2),
            "end":         round(float(close.iloc[-1]), 2),
            "min":         round(float(close.min()), 2),
            "max":         round(float(close.max()), 2),
            "mean":        round(float(close.mean()), 2),
            "median":      round(float(close.median()), 2),
            "total_return_pct": round(
                (close.iloc[-1] / close.iloc[0] - 1) * 100, 2
            ),
        },
        "daily_returns": {
            "mean_pct":    round(float(r.mean() * 100), 4),
            "std_pct":     round(float(r.std() * 100), 4),
            "skewness":    round(float(stats.skew(r)), 4),
            "kurtosis":    round(float(stats.kurtosis(r)), 4),
            "sharpe_approx": round(
                float(r.mean() / r.std() * np.sqrt(252)), 4
            ),
            "annualised_vol_pct": round(float(r.std() * np.sqrt(252) * 100), 2),
        },
    }


# ---------------------------------------------------------------------------
# Trend Analysis
# ---------------------------------------------------------------------------

def identify_trend_periods(df: pd.DataFrame,
                           signal_col: str = "signal_raw") -> pd.DataFrame:
    """
    Identify bullish and bearish trend periods based on the MA crossover signal.

    Returns a DataFrame with columns:
        start, end, direction, duration_days, price_change_pct
    """
    if signal_col not in df.columns:
        raise ValueError(f"Column '{signal_col}' not found. Run build_feature_set first.")

    sig = df[signal_col].dropna()
    periods = []
    current_signal = None
    start_date = None
    start_price = None

    for date, val in sig.items():
        if val != current_signal:
            if current_signal is not None and start_date is not None:
                end_price = df.loc[date, "close"]
                periods.append({
                    "start":            start_date,
                    "end":              date,
                    "direction":        "Bullish" if current_signal == 1 else "Bearish",
                    "duration_days":    (date - start_date).days,
                    "price_change_pct": round((end_price / start_price - 1) * 100, 2),
                })
            current_signal = val
            start_date  = date
            start_price = df.loc[date, "close"]

    return pd.DataFrame(periods)


# ---------------------------------------------------------------------------
# Volatility Analysis
# ---------------------------------------------------------------------------

def detect_volatility_clusters(df: pd.DataFrame,
                                vol_col: str = "vol_30d",
                                threshold_multiplier: float = 1.5) -> pd.DataFrame:
    """
    Flag periods where rolling volatility exceeds a multiple of the long-run mean.

    Parameters
    ----------
    threshold_multiplier : float
        Rows where vol > mean * threshold_multiplier are flagged as high-vol.

    Returns
    -------
    pd.DataFrame with columns: date, vol_30d, is_high_vol, vol_percentile
    """
    vol = df[vol_col].dropna()
    threshold = vol.mean() * threshold_multiplier
    result = pd.DataFrame({
        "vol_30d":       vol,
        "is_high_vol":   vol > threshold,
        "vol_percentile": vol.rank(pct=True) * 100,
    })
    high_vol_pct = result["is_high_vol"].mean() * 100
    logger.info(
        "Volatility clustering: %.1f%% of days exceed %.1fx mean vol (threshold: %.3f)",
        high_vol_pct, threshold_multiplier, threshold
    )
    return result


def extreme_moves(df: pd.DataFrame,
                  n: int = 10,
                  return_col: str = "daily_return") -> dict:
    """
    Identify the top N largest and smallest single-day moves.

    Returns
    -------
    dict with keys 'largest_gains' and 'largest_drops'
    """
    r = df[return_col].dropna().sort_values()
    cols = ["close", return_col, "volume"]
    available = [c for c in cols if c in df.columns]

    drops = df.loc[r.head(n).index, available].copy()
    drops[return_col] = (drops[return_col] * 100).round(2)

    gains = df.loc[r.tail(n).index[::-1], available].copy()
    gains[return_col] = (gains[return_col] * 100).round(2)

    return {
        "largest_drops": drops,
        "largest_gains": gains,
    }


# ---------------------------------------------------------------------------
# Calendar Analysis
# ---------------------------------------------------------------------------

def monthly_performance(df: pd.DataFrame) -> pd.DataFrame:
    """
    Monthly close-to-close performance matrix (rows = Year, cols = Month).

    Returns a pivot table of % returns, suitable for a heatmap.
    """
    monthly = (
        df["close"]
        .resample("ME")
        .last()
        .pct_change()
        * 100
    )
    monthly.index = monthly.index.to_period("M")
    pivot = monthly.to_frame("return")
    pivot["year"]  = pivot.index.year
    pivot["month"] = pivot.index.month
    matrix = pivot.pivot_table(
        index="year", columns="month", values="return", aggfunc="first"
    )
    matrix.columns = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ]
    return matrix.round(2)


def yearly_performance(df: pd.DataFrame) -> pd.DataFrame:
    """
    Year-over-year price performance, annual volatility, and max drawdown.
    """
    rows = []
    for year, group in df.groupby(df.index.year):
        start = group["close"].iloc[0]
        end   = group["close"].iloc[-1]
        ret   = (end / start - 1) * 100
        vol   = group["daily_return"].std() * np.sqrt(252) * 100
        peak  = group["close"].cummax()
        dd    = ((group["close"] - peak) / peak).min() * 100
        rows.append({
            "year":            year,
            "start_price":     round(start, 2),
            "end_price":       round(end, 2),
            "annual_return_%": round(ret, 2),
            "annual_vol_%":    round(vol, 2) if not np.isnan(vol) else None,
            "max_drawdown_%":  round(dd, 2),
        })
    return pd.DataFrame(rows).set_index("year")


def best_worst_days(df: pd.DataFrame, n: int = 5) -> dict:
    """
    Return the top N best and worst trading days by daily return.
    """
    r = df["daily_return"].dropna() * 100
    result = df[["close", "daily_return"]].copy()
    result["daily_return_pct"] = r
    result = result.dropna(subset=["daily_return"])

    best  = result.nlargest(n, "daily_return_pct")[["close", "daily_return_pct"]]
    worst = result.nsmallest(n, "daily_return_pct")[["close", "daily_return_pct"]]
    best["daily_return_pct"]  = best["daily_return_pct"].round(2)
    worst["daily_return_pct"] = worst["daily_return_pct"].round(2)
    return {"best_days": best, "worst_days": worst}


# ---------------------------------------------------------------------------
# Risk Metrics
# ---------------------------------------------------------------------------

def value_at_risk(df: pd.DataFrame,
                  confidence: float = 0.95,
                  horizon_days: int = 1) -> dict:
    """
    Historical Value at Risk (VaR) and Conditional VaR (CVaR / Expected Shortfall).

    Parameters
    ----------
    confidence : float
        Confidence level (e.g. 0.95 for 95% VaR).
    horizon_days : int
        Holding period in trading days.

    Returns
    -------
    dict with var_pct and cvar_pct (both as positive numbers representing loss %)
    """
    r = df["daily_return"].dropna()
    scaled = r * np.sqrt(horizon_days)
    var   = np.percentile(scaled, (1 - confidence) * 100)
    cvar  = scaled[scaled <= var].mean()
    return {
        "confidence":  confidence,
        "horizon_days": horizon_days,
        "var_pct":     round(abs(var) * 100, 3),
        "cvar_pct":    round(abs(cvar) * 100, 3),
    }


def max_drawdown_summary(df: pd.DataFrame) -> dict:
    """
    Identify the single worst drawdown period (start, trough, recovery).
    """
    if "drawdown_pct" not in df.columns:
        raise ValueError("Run build_feature_set first to compute drawdown_pct.")

    trough_date = df["drawdown_pct"].idxmin()
    trough_val  = df.loc[trough_date, "drawdown_pct"] * 100

    # Peak is the most recent cummax before the trough
    peak_date = df.loc[:trough_date, "close"].idxmax()

    # Recovery: first date after trough where close >= peak price
    peak_price = df.loc[peak_date, "close"]
    post_trough = df.loc[trough_date:]
    recovery_candidates = post_trough[post_trough["close"] >= peak_price]
    recovery_date = recovery_candidates.index[0] if not recovery_candidates.empty else None

    return {
        "peak_date":       str(peak_date.date()),
        "peak_price":      round(float(df.loc[peak_date, "close"]), 2),
        "trough_date":     str(trough_date.date()),
        "trough_price":    round(float(df.loc[trough_date, "close"]), 2),
        "max_drawdown_pct": round(trough_val, 2),
        "recovery_date":   str(recovery_date.date()) if recovery_date else "Not yet recovered",
    }


def run_full_analysis(df: pd.DataFrame) -> dict:
    """
    Run all analysis functions and return a unified results dictionary.
    """
    logger.info("Running full analysis suite...")
    results = {
        "summary_stats":       summary_statistics(df),
        "yearly_performance":  yearly_performance(df),
        "monthly_performance": monthly_performance(df),
        "best_worst_days":     best_worst_days(df, n=10),
        "extreme_moves":       extreme_moves(df, n=10),
        "var_95_1d":           value_at_risk(df, confidence=0.95, horizon_days=1),
        "var_99_1d":           value_at_risk(df, confidence=0.99, horizon_days=1),
        "max_drawdown":        max_drawdown_summary(df),
        "vol_clusters":        detect_volatility_clusters(df),
        "trend_periods":       identify_trend_periods(df),
    }
    logger.info("Full analysis complete.")
    return results
