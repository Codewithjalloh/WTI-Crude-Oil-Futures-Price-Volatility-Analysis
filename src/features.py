"""
features.py
-----------
Feature engineering for WTI crude oil price analysis.

All functions are pure transformations — they accept a DataFrame and return
an enriched copy. This keeps the pipeline composable and testable.
"""

import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


def compute_returns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute daily percentage returns and log returns from the close price.

    - daily_return   : arithmetic % change  (Close_t / Close_{t-1} - 1)
    - log_return     : natural log return   (ln(Close_t / Close_{t-1}))
    """
    df = df.copy()
    df["daily_return"] = df["close"].pct_change()
    df["log_return"]   = np.log(df["close"] / df["close"].shift(1))
    logger.debug("Returns computed.")
    return df


def compute_moving_averages(df: pd.DataFrame,
                            windows: list[int] | None = None) -> pd.DataFrame:
    """
    Add simple moving averages (SMA) for the specified windows.

    Default windows: [7, 30, 50, 200]
    """
    if windows is None:
        windows = [7, 30, 50, 200]
    df = df.copy()
    for w in windows:
        df[f"sma_{w}"] = df["close"].rolling(window=w, min_periods=w).mean()
    logger.debug("Moving averages computed for windows: %s", windows)
    return df


def compute_rolling_volatility(df: pd.DataFrame,
                               windows: list[int] | None = None) -> pd.DataFrame:
    """
    Annualised rolling volatility (std of log returns * sqrt(252)).

    Columns added: vol_7d, vol_30d (and any additional windows)
    """
    if windows is None:
        windows = [7, 30]
    df = df.copy()
    if "log_return" not in df.columns:
        df = compute_returns(df)
    for w in windows:
        df[f"vol_{w}d"] = (
            df["log_return"]
            .rolling(window=w, min_periods=w)
            .std()
            * np.sqrt(252)
        )
    logger.debug("Rolling volatility computed for windows: %s", windows)
    return df


def compute_momentum(df: pd.DataFrame, window: int = 14) -> pd.DataFrame:
    """
    Price momentum: Close_t - Close_{t-window} (rate of change).
    Also computes a normalised momentum index (%).
    """
    df = df.copy()
    df[f"momentum_{window}d"] = df["close"] - df["close"].shift(window)
    df[f"momentum_{window}d_pct"] = df["close"].pct_change(periods=window) * 100
    logger.debug("Momentum indicator computed (window=%d).", window)
    return df


def compute_hl_spread(df: pd.DataFrame) -> pd.DataFrame:
    """
    High-Low spread: absolute range and as a % of the close price.
    Captures intraday volatility / trading range.
    """
    df = df.copy()
    df["hl_spread"]     = df["high"] - df["low"]
    df["hl_spread_pct"] = (df["hl_spread"] / df["close"]) * 100
    return df


def compute_drawdown(df: pd.DataFrame) -> pd.DataFrame:
    """
    Drawdown from rolling peak (peak-to-trough decline).

    - drawdown      : absolute price drop from peak  (negative values)
    - drawdown_pct  : drawdown as % of peak price    (negative values)

    A drawdown of -0.30 means price is 30 % below its prior peak.
    """
    df = df.copy()
    rolling_peak     = df["close"].cummax()
    df["drawdown"]     = df["close"] - rolling_peak
    df["drawdown_pct"] = df["drawdown"] / rolling_peak
    logger.debug("Drawdown computed.")
    return df


def compute_ma_crossover_signal(df: pd.DataFrame,
                                fast: int = 7,
                                slow: int = 30) -> pd.DataFrame:
    """
    Simple moving-average crossover signal.

    signal = +1 (bullish) when fast SMA > slow SMA
    signal = -1 (bearish) when fast SMA < slow SMA
    signal =  0 on crossover day

    Adds columns: signal_raw, signal, signal_label
    """
    df = df.copy()
    fast_col = f"sma_{fast}"
    slow_col = f"sma_{slow}"

    if fast_col not in df.columns or slow_col not in df.columns:
        df = compute_moving_averages(df, windows=[fast, slow])

    df["signal_raw"] = np.where(
        df[fast_col] > df[slow_col], 1,
        np.where(df[fast_col] < df[slow_col], -1, 0)
    )
    # Detect crossover days
    prev_signal = df["signal_raw"].shift(1)
    df["signal"] = np.where(df["signal_raw"] != prev_signal, 0, df["signal_raw"])
    df["signal_label"] = df["signal_raw"].map({1: "Bullish", -1: "Bearish", 0: "Neutral"})
    logger.debug("MA crossover signal computed (fast=%d, slow=%d).", fast, slow)
    return df


def build_feature_set(df: pd.DataFrame) -> pd.DataFrame:
    """
    Full feature engineering pipeline.

    Applies all transformations in the correct order and returns a single
    enriched DataFrame ready for analysis and visualisation.
    """
    logger.info("Building full feature set...")
    df = compute_returns(df)
    df = compute_moving_averages(df, windows=[7, 30, 50, 200])
    df = compute_rolling_volatility(df, windows=[7, 30])
    df = compute_momentum(df, window=14)
    df = compute_hl_spread(df)
    df = compute_drawdown(df)
    df = compute_ma_crossover_signal(df, fast=7, slow=30)
    logger.info("Feature set complete. Shape: %s", df.shape)
    return df
