"""
visualisation.py
----------------
All chart generation for the WTI crude oil analysis project.

Style philosophy:
  - Dark professional theme (finance / trading aesthetic)
  - Consistent colour palette across all charts
  - Each function saves the figure to disk and returns the path

Colour palette (WTI brand colours):
  - Oil black   : #1a1a2e
  - Crude amber : #e8a838
  - Bull green  : #26a69a
  - Bear red    : #ef5350
  - Neutral grey: #90a4ae
"""

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.ticker as mticker
import seaborn as sns
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Global style
# ---------------------------------------------------------------------------

PALETTE = {
    "background":  "#0d1117",
    "surface":     "#161b22",
    "amber":       "#e8a838",
    "green":       "#26a69a",
    "red":         "#ef5350",
    "grey":        "#8b949e",
    "white":       "#e6edf3",
    "sma_fast":    "#58a6ff",
    "sma_slow":    "#bc8cff",
    "sma_50":      "#ffa657",
    "sma_200":     "#ff7b72",
}


def _apply_dark_style() -> None:
    """Apply the project-wide dark finance theme."""
    plt.rcParams.update({
        "figure.facecolor":  PALETTE["background"],
        "axes.facecolor":    PALETTE["surface"],
        "axes.edgecolor":    PALETTE["grey"],
        "axes.labelcolor":   PALETTE["white"],
        "axes.titlecolor":   PALETTE["white"],
        "axes.titlesize":    13,
        "axes.labelsize":    10,
        "axes.grid":         True,
        "grid.color":        "#21262d",
        "grid.linewidth":    0.6,
        "xtick.color":       PALETTE["grey"],
        "ytick.color":       PALETTE["grey"],
        "xtick.labelsize":   8,
        "ytick.labelsize":   8,
        "legend.facecolor":  PALETTE["surface"],
        "legend.edgecolor":  PALETTE["grey"],
        "legend.labelcolor": PALETTE["white"],
        "legend.fontsize":   8,
        "text.color":        PALETTE["white"],
        "lines.linewidth":   1.4,
        "figure.dpi":        150,
    })


def _save(fig: plt.Figure, path: Path, tight: bool = True) -> Path:
    if tight:
        fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight",
                facecolor=PALETTE["background"])
    plt.close(fig)
    logger.info("Saved chart → %s", path)
    return path


# ---------------------------------------------------------------------------
# 1. Price over time
# ---------------------------------------------------------------------------

def plot_price_history(df: pd.DataFrame, output_dir: Path) -> Path:
    """
    Close price time series with volume bars in a sub-panel.
    """
    _apply_dark_style()
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(14, 8),
        gridspec_kw={"height_ratios": [3, 1]},
        sharex=True
    )
    fig.suptitle("WTI Crude Oil – Price History", fontsize=15,
                 color=PALETTE["white"], fontweight="bold", y=0.98)

    ax1.plot(df.index, df["close"], color=PALETTE["amber"],
             linewidth=1.2, label="Close Price")
    ax1.fill_between(df.index, df["close"].min(), df["close"],
                     alpha=0.08, color=PALETTE["amber"])
    ax1.set_ylabel("Price (USD / bbl)", color=PALETTE["white"])
    ax1.legend(loc="upper left")
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.0f"))

    # Volume bars
    if "volume" in df.columns and df["volume"].notna().any():
        ax2.bar(df.index, df["volume"] / 1e3, color=PALETTE["grey"],
                alpha=0.6, width=1)
        ax2.set_ylabel("Volume (K)", color=PALETTE["white"])
    else:
        ax2.set_visible(False)

    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.autofmt_xdate()

    return _save(fig, output_dir / "01_price_history.png")


# ---------------------------------------------------------------------------
# 2. Moving averages overlay
# ---------------------------------------------------------------------------

def plot_moving_averages(df: pd.DataFrame, output_dir: Path) -> Path:
    """
    Price with SMA-7, SMA-30, SMA-50, and SMA-200 overlaid.
    Highlights bullish/bearish crossover signal in the background.
    """
    _apply_dark_style()
    fig, ax = plt.subplots(figsize=(14, 7))
    fig.suptitle("WTI Crude Oil – Moving Average Analysis",
                 fontsize=15, color=PALETTE["white"], fontweight="bold")

    ax.plot(df.index, df["close"], color=PALETTE["amber"],
            linewidth=1, alpha=0.8, label="Close Price")

    ma_config = [
        ("sma_7",  PALETTE["sma_fast"], "--", "SMA-7"),
        ("sma_30", PALETTE["sma_slow"], "-",  "SMA-30"),
        ("sma_50", PALETTE["sma_50"],   "-.", "SMA-50"),
        ("sma_200",PALETTE["sma_200"],  ":",  "SMA-200"),
    ]
    for col, color, ls, label in ma_config:
        if col in df.columns:
            ax.plot(df.index, df[col], color=color,
                    linestyle=ls, linewidth=1.1, label=label)

    # Background shading for crossover signal
    if "signal_raw" in df.columns:
        bull_mask = df["signal_raw"] == 1
        bear_mask = df["signal_raw"] == -1
        ax.fill_between(df.index, df["close"].min(), df["close"].max(),
                        where=bull_mask, alpha=0.04,
                        color=PALETTE["green"], label="Bullish regime")
        ax.fill_between(df.index, df["close"].min(), df["close"].max(),
                        where=bear_mask, alpha=0.04,
                        color=PALETTE["red"], label="Bearish regime")

    ax.set_ylabel("Price (USD / bbl)")
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.0f"))
    ax.legend(loc="upper left", ncol=2)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.autofmt_xdate()

    return _save(fig, output_dir / "02_moving_averages.png")


# ---------------------------------------------------------------------------
# 3. Volatility over time
# ---------------------------------------------------------------------------

def plot_volatility(df: pd.DataFrame, output_dir: Path) -> Path:
    """
    Annualised rolling volatility (7-day and 30-day) with a long-run mean line.
    """
    _apply_dark_style()
    fig, ax = plt.subplots(figsize=(14, 6))
    fig.suptitle("WTI Crude Oil – Rolling Volatility (Annualised)",
                 fontsize=15, color=PALETTE["white"], fontweight="bold")

    if "vol_7d" in df.columns:
        ax.plot(df.index, df["vol_7d"] * 100, color=PALETTE["sma_fast"],
                linewidth=0.9, alpha=0.7, label="7-Day Volatility")
    if "vol_30d" in df.columns:
        ax.plot(df.index, df["vol_30d"] * 100, color=PALETTE["amber"],
                linewidth=1.3, label="30-Day Volatility")
        # Long-run average
        mean_vol = df["vol_30d"].mean() * 100
        ax.axhline(mean_vol, color=PALETTE["grey"], linestyle="--",
                   linewidth=1, label=f"Mean Vol ({mean_vol:.1f}%)")
        # High-vol threshold
        threshold = df["vol_30d"].mean() * 1.5 * 100
        ax.axhline(threshold, color=PALETTE["red"], linestyle=":",
                   linewidth=1, label=f"High-Vol Threshold ({threshold:.1f}%)")
        ax.fill_between(df.index, threshold, df["vol_30d"] * 100,
                        where=(df["vol_30d"] * 100 > threshold),
                        alpha=0.15, color=PALETTE["red"])

    ax.set_ylabel("Annualised Volatility (%)")
    ax.legend(loc="upper right")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.autofmt_xdate()

    return _save(fig, output_dir / "03_volatility.png")


# ---------------------------------------------------------------------------
# 4. Returns distribution
# ---------------------------------------------------------------------------

def plot_returns_distribution(df: pd.DataFrame, output_dir: Path) -> Path:
    """
    Histogram + KDE of daily returns with normal distribution overlay.
    Includes key statistics as annotations.
    """
    _apply_dark_style()
    r = df["daily_return"].dropna() * 100
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.suptitle("WTI Crude Oil – Daily Returns Distribution",
                 fontsize=15, color=PALETTE["white"], fontweight="bold")

    # Histogram
    ax.hist(r, bins=80, density=True, color=PALETTE["amber"],
            alpha=0.6, label="Daily Returns")

    # KDE
    kde_x = np.linspace(r.min(), r.max(), 300)
    from scipy.stats import norm, gaussian_kde
    kde  = gaussian_kde(r)
    ax.plot(kde_x, kde(kde_x), color=PALETTE["amber"], linewidth=2, label="KDE")

    # Normal distribution overlay
    mu, sigma = r.mean(), r.std()
    ax.plot(kde_x, norm.pdf(kde_x, mu, sigma),
            color=PALETTE["grey"], linestyle="--",
            linewidth=1.5, label="Normal Dist.")

    # VaR lines
    var_95 = np.percentile(r, 5)
    var_99 = np.percentile(r, 1)
    ax.axvline(var_95, color=PALETTE["red"], linestyle="--", linewidth=1,
               label=f"95% VaR ({var_95:.2f}%)")
    ax.axvline(var_99, color="#ff1744", linestyle=":", linewidth=1,
               label=f"99% VaR ({var_99:.2f}%)")

    # Stats box
    stats_text = (f"Mean: {mu:.3f}%\n"
                  f"Std:  {sigma:.3f}%\n"
                  f"Skew: {r.skew():.3f}\n"
                  f"Kurt: {r.kurt():.3f}")
    ax.text(0.02, 0.97, stats_text, transform=ax.transAxes,
            fontsize=8, verticalalignment="top",
            bbox=dict(boxstyle="round", facecolor=PALETTE["surface"],
                      edgecolor=PALETTE["grey"], alpha=0.9),
            color=PALETTE["white"])

    ax.set_xlabel("Daily Return (%)")
    ax.set_ylabel("Density")
    ax.legend(loc="upper right")

    return _save(fig, output_dir / "04_returns_distribution.png")


# ---------------------------------------------------------------------------
# 5. Drawdown chart
# ---------------------------------------------------------------------------

def plot_drawdown(df: pd.DataFrame, output_dir: Path) -> Path:
    """
    Underwater (drawdown) chart showing peak-to-trough declines over time.
    """
    _apply_dark_style()
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(14, 8),
        gridspec_kw={"height_ratios": [2, 1]},
        sharex=True
    )
    fig.suptitle("WTI Crude Oil – Price & Drawdown Analysis",
                 fontsize=15, color=PALETTE["white"], fontweight="bold")

    # Price
    ax1.plot(df.index, df["close"], color=PALETTE["amber"], linewidth=1.2)
    rolling_peak = df["close"].cummax()
    ax1.plot(df.index, rolling_peak, color=PALETTE["grey"],
             linestyle="--", linewidth=0.8, alpha=0.7, label="Rolling Peak")
    ax1.set_ylabel("Price (USD / bbl)")
    ax1.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.0f"))
    ax1.legend()

    # Drawdown
    if "drawdown_pct" in df.columns:
        dd = df["drawdown_pct"] * 100
        ax2.fill_between(df.index, 0, dd, color=PALETTE["red"], alpha=0.7)
        ax2.plot(df.index, dd, color=PALETTE["red"], linewidth=0.8)
        ax2.set_ylabel("Drawdown (%)")
        ax2.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0f%%"))
        # Mark max drawdown
        max_dd_date = df["drawdown_pct"].idxmin()
        ax2.annotate(
            f"Max DD\n{dd.min():.1f}%",
            xy=(max_dd_date, dd.min()),
            xytext=(max_dd_date, dd.min() - 5),
            color=PALETTE["white"],
            fontsize=8,
            ha="center",
        )

    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.autofmt_xdate()

    return _save(fig, output_dir / "05_drawdown.png")


# ---------------------------------------------------------------------------
# 6. Monthly returns heatmap
# ---------------------------------------------------------------------------

def plot_monthly_heatmap(monthly_matrix: pd.DataFrame, output_dir: Path) -> Path:
    """
    Calendar heatmap of monthly returns (rows = year, cols = month).
    """
    _apply_dark_style()
    fig, ax = plt.subplots(figsize=(14, max(5, len(monthly_matrix) * 0.55)))
    fig.suptitle("WTI Crude Oil – Monthly Returns Heatmap (%)",
                 fontsize=15, color=PALETTE["white"], fontweight="bold")

    mask = monthly_matrix.isna()
    cmap = sns.diverging_palette(10, 130, as_cmap=True)

    sns.heatmap(
        monthly_matrix,
        annot=True,
        fmt=".1f",
        cmap=cmap,
        center=0,
        linewidths=0.4,
        linecolor="#21262d",
        mask=mask,
        ax=ax,
        cbar_kws={"shrink": 0.6, "label": "Return (%)"},
        annot_kws={"size": 8, "color": PALETTE["white"]},
    )
    ax.set_xlabel("Month")
    ax.set_ylabel("Year")
    ax.tick_params(axis="x", colors=PALETTE["white"])
    ax.tick_params(axis="y", colors=PALETTE["white"], rotation=0)
    ax.collections[0].colorbar.ax.yaxis.label.set_color(PALETTE["white"])
    ax.collections[0].colorbar.ax.tick_params(colors=PALETTE["white"])

    return _save(fig, output_dir / "06_monthly_heatmap.png")


# ---------------------------------------------------------------------------
# 7. Yearly performance bar chart
# ---------------------------------------------------------------------------

def plot_yearly_performance(yearly_df: pd.DataFrame, output_dir: Path) -> Path:
    """
    Annual return bar chart coloured green/red by direction.
    """
    _apply_dark_style()
    fig, ax = plt.subplots(figsize=(12, 6))
    fig.suptitle("WTI Crude Oil – Annual Return (%)",
                 fontsize=15, color=PALETTE["white"], fontweight="bold")

    col = "annual_return_%"
    colors = [PALETTE["green"] if v >= 0 else PALETTE["red"]
              for v in yearly_df[col]]
    bars = ax.bar(yearly_df.index.astype(str), yearly_df[col],
                  color=colors, edgecolor="#21262d", linewidth=0.5)

    ax.axhline(0, color=PALETTE["grey"], linewidth=0.8)
    ax.set_ylabel("Annual Return (%)")
    ax.set_xlabel("Year")

    for bar, val in zip(bars, yearly_df[col]):
        offset = 0.8 if val >= 0 else -2.5
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + offset,
            f"{val:.1f}%",
            ha="center", va="bottom",
            fontsize=8, color=PALETTE["white"]
        )

    return _save(fig, output_dir / "07_yearly_performance.png")


# ---------------------------------------------------------------------------
# 8. MA Crossover Signal Chart
# ---------------------------------------------------------------------------

def plot_crossover_signal(df: pd.DataFrame, output_dir: Path) -> Path:
    """
    Price chart with SMA-7/SMA-30 crossover buy/sell signals marked.
    """
    _apply_dark_style()
    fig, ax = plt.subplots(figsize=(14, 7))
    fig.suptitle("WTI Crude Oil – MA Crossover Signal (SMA-7 / SMA-30)",
                 fontsize=15, color=PALETTE["white"], fontweight="bold")

    ax.plot(df.index, df["close"], color=PALETTE["amber"],
            linewidth=0.9, alpha=0.7, label="Close")

    if "sma_7" in df.columns:
        ax.plot(df.index, df["sma_7"], color=PALETTE["sma_fast"],
                linewidth=1.2, label="SMA-7")
    if "sma_30" in df.columns:
        ax.plot(df.index, df["sma_30"], color=PALETTE["sma_slow"],
                linewidth=1.2, label="SMA-30")

    # Mark signal crossovers
    if "signal_raw" in df.columns:
        # Crossover detection: compare signal_raw with its shift
        crossovers = df["signal_raw"] != df["signal_raw"].shift(1)
        bull_entries = df[(crossovers) & (df["signal_raw"] == 1)]
        bear_entries = df[(crossovers) & (df["signal_raw"] == -1)]

        ax.scatter(bull_entries.index, bull_entries["close"],
                   marker="^", color=PALETTE["green"], s=40,
                   zorder=5, label="Bullish Cross")
        ax.scatter(bear_entries.index, bear_entries["close"],
                   marker="v", color=PALETTE["red"], s=40,
                   zorder=5, label="Bearish Cross")

    ax.set_ylabel("Price (USD / bbl)")
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("$%.0f"))
    ax.legend(loc="upper left", ncol=3)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.autofmt_xdate()

    return _save(fig, output_dir / "08_crossover_signal.png")


# ---------------------------------------------------------------------------
# Master runner
# ---------------------------------------------------------------------------

def generate_all_charts(df: pd.DataFrame,
                        analysis_results: dict,
                        output_dir: str | Path) -> list[Path]:
    """
    Generate and save all project charts.

    Parameters
    ----------
    df              : Enriched DataFrame from build_feature_set()
    analysis_results: Output of run_full_analysis()
    output_dir      : Directory to save PNG files

    Returns
    -------
    List of saved file paths.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    saved = []

    saved.append(plot_price_history(df, output_dir))
    saved.append(plot_moving_averages(df, output_dir))
    saved.append(plot_volatility(df, output_dir))
    saved.append(plot_returns_distribution(df, output_dir))
    saved.append(plot_drawdown(df, output_dir))
    saved.append(plot_monthly_heatmap(
        analysis_results["monthly_performance"], output_dir
    ))
    saved.append(plot_yearly_performance(
        analysis_results["yearly_performance"], output_dir
    ))
    saved.append(plot_crossover_signal(df, output_dir))

    logger.info("All charts saved to %s", output_dir)
    return saved
