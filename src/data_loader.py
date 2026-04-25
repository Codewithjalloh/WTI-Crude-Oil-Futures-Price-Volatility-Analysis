"""
data_loader.py
--------------
Handles all data ingestion, cleaning, and validation for WTI Crude Oil
historical price data sourced from Investing.com / similar UK-format exports.

Column mapping from raw CSV:
    Date       -> date (datetime index)
    Price      -> close
    Open       -> open
    High       -> high
    Low        -> low
    Vol.       -> volume  (e.g. "307.14K", "1.20M")
    Change %   -> pct_change_raw  (e.g. "-1.51%")
"""

import re
import logging
import pandas as pd
import numpy as np
from pathlib import Path

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_volume(val: str) -> float:
    """Convert volume strings like '307.14K' or '1.20M' to float."""
    if pd.isna(val) or str(val).strip() in ("-", ""):
        return np.nan
    val = str(val).strip().replace(",", "")
    multipliers = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}
    match = re.match(r"^([\d.]+)([KMB])?$", val, re.IGNORECASE)
    if match:
        number = float(match.group(1))
        suffix = (match.group(2) or "").upper()
        return number * multipliers.get(suffix, 1)
    return np.nan


def _parse_pct(val: str) -> float:
    """Convert percentage strings like '-1.51%' to float (as decimal 0.xx)."""
    if pd.isna(val) or str(val).strip() in ("-", ""):
        return np.nan
    return float(str(val).replace("%", "").replace(",", "").strip()) / 100


# ---------------------------------------------------------------------------
# Main loader
# ---------------------------------------------------------------------------

def load_data(filepath: str | Path) -> pd.DataFrame:
    """
    Load, clean, and validate WTI crude oil historical price data.

    Parameters
    ----------
    filepath : str or Path
        Path to the raw CSV file.

    Returns
    -------
    pd.DataFrame
        Cleaned DataFrame with DatetimeIndex and standardised columns:
        open, high, low, close, volume, pct_change_raw
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"Data file not found: {filepath}")

    logger.info("Loading data from %s", filepath)

    raw = pd.read_csv(filepath, thousands=",")

    # ---- Normalise column names ----
    raw.columns = [c.strip().lower() for c in raw.columns]
    rename_map = {
        "price":    "close",
        "vol.":     "volume_raw",
        "change %": "pct_change_raw",
    }
    raw = raw.rename(columns=rename_map)

    required = {"date", "open", "high", "low", "close"}
    missing = required - set(raw.columns)
    if missing:
        raise ValueError(f"Missing expected columns: {missing}")

    # ---- Parse dates (DD/MM/YYYY) ----
    raw["date"] = pd.to_datetime(raw["date"], dayfirst=True)
    raw = raw.set_index("date").sort_index()

    # ---- Numeric OHLC ----
    for col in ["open", "high", "low", "close"]:
        raw[col] = pd.to_numeric(
            raw[col].astype(str).str.replace(",", ""), errors="coerce"
        )

    # ---- Volume ----
    if "volume_raw" in raw.columns:
        raw["volume"] = raw["volume_raw"].apply(_parse_volume)
        raw = raw.drop(columns=["volume_raw"])
    else:
        raw["volume"] = np.nan

    # ---- Percentage change (already present in source) ----
    if "pct_change_raw" in raw.columns:
        raw["pct_change_raw"] = raw["pct_change_raw"].apply(_parse_pct)

    # ---- Drop duplicates ----
    n_before = len(raw)
    raw = raw[~raw.index.duplicated(keep="first")]
    if len(raw) < n_before:
        logger.warning("Dropped %d duplicate rows", n_before - len(raw))

    # ---- Drop rows where all OHLC are NaN ----
    raw = raw.dropna(subset=["open", "high", "low", "close"], how="all")

    # ---- Forward-fill remaining NaNs in OHLC (weekend/holiday gaps) ----
    for col in ["open", "high", "low", "close"]:
        before = raw[col].isna().sum()
        raw[col] = raw[col].ffill()
        if before:
            logger.info("Forward-filled %d NaN values in '%s'", before, col)

    logger.info(
        "Data loaded: %d rows | %s → %s",
        len(raw),
        raw.index.min().date(),
        raw.index.max().date(),
    )
    return raw


def validate_data(df: pd.DataFrame) -> dict:
    """
    Run data quality checks and return a summary report.

    Parameters
    ----------
    df : pd.DataFrame

    Returns
    -------
    dict
        Validation results including row count, date range, missing values,
        and price-consistency checks.
    """
    issues = []

    # High must be >= Low
    invalid_hl = (df["high"] < df["low"]).sum()
    if invalid_hl:
        issues.append(f"{invalid_hl} rows where High < Low")

    # Close must be within [Low, High]
    invalid_close = ((df["close"] < df["low"]) | (df["close"] > df["high"])).sum()
    if invalid_close:
        issues.append(f"{invalid_close} rows where Close outside [Low, High]")

    # Negative prices
    neg_prices = (df[["open", "high", "low", "close"]] < 0).any(axis=1).sum()
    if neg_prices:
        issues.append(f"{neg_prices} rows with negative prices")

    report = {
        "rows":         len(df),
        "date_start":   str(df.index.min().date()),
        "date_end":     str(df.index.max().date()),
        "missing_ohlc": df[["open", "high", "low", "close"]].isna().sum().to_dict(),
        "missing_vol":  int(df["volume"].isna().sum()),
        "issues":       issues if issues else ["None detected"],
    }
    return report
