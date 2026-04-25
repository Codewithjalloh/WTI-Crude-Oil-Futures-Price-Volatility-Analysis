"""
main.py
-------
Entry point for the WTI Crude Oil Market Analysis project.

Run from the project root:
    python main.py

Optional arguments (edit CONFIG below or pass as environment variables):
    DATA_FILE   : path to the raw CSV (default: data/wti_crude_oil_historical.csv)
    OUTPUT_DIR  : outputs directory    (default: outputs/)
    VISUALS_DIR : visuals directory    (default: visuals/)
"""

import logging
import sys
from pathlib import Path

# ---- Path setup (allows running from project root without pip install) ----
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data_loader   import load_data, validate_data
from src.features      import build_feature_set
from src.analysis      import run_full_analysis
from src.visualisation import generate_all_charts
from src.report        import generate_report


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

CONFIG = {
    "data_file":   PROJECT_ROOT / "data"    / "wti_crude_oil_historical.csv",
    "output_dir":  PROJECT_ROOT / "outputs",
    "visuals_dir": PROJECT_ROOT / "visuals",
    "log_level":   logging.INFO,
}


# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------

def setup_logging(level: int = logging.INFO) -> None:
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(CONFIG["output_dir"] / "run.log", mode="w"),
        ],
    )


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

def run_pipeline() -> None:
    CONFIG["output_dir"].mkdir(parents=True, exist_ok=True)
    CONFIG["visuals_dir"].mkdir(parents=True, exist_ok=True)
    setup_logging(CONFIG["log_level"])
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("  WTI Crude Oil Market Analysis – Pipeline Start")
    logger.info("=" * 60)

    # ── Step 1: Load & validate data ────────────────────────────────────────
    logger.info("[1/5] Loading data...")
    df_raw = load_data(CONFIG["data_file"])
    validation = validate_data(df_raw)
    logger.info("Data validation: %s", validation)

    # ── Step 2: Feature engineering ─────────────────────────────────────────
    logger.info("[2/5] Engineering features...")
    df = build_feature_set(df_raw)

    # ── Step 3: Analysis ────────────────────────────────────────────────────
    logger.info("[3/5] Running analysis suite...")
    results = run_full_analysis(df)

    # Print key stats to stdout
    s = results["summary_stats"]
    print("\n" + "─" * 50)
    print("  KEY STATISTICS")
    print("─" * 50)
    print(f"  Period      : {df.index.min().date()} → {df.index.max().date()}")
    print(f"  Close range : ${s['price']['min']:.2f} → ${s['price']['max']:.2f}")
    print(f"  Total Return: {s['price']['total_return_pct']:+.2f}%")
    print(f"  Ann. Vol    : {s['daily_returns']['annualised_vol_pct']:.2f}%")
    print(f"  Sharpe (~)  : {s['daily_returns']['sharpe_approx']:.3f}")
    print(f"  95% VaR (1d): {results['var_95_1d']['var_pct']:.3f}%")
    print(f"  Max Drawdown: {results['max_drawdown']['max_drawdown_pct']:.2f}%")
    print("─" * 50 + "\n")

    # ── Step 4: Visualisations ───────────────────────────────────────────────
    logger.info("[4/5] Generating charts...")
    saved_charts = generate_all_charts(df, results, CONFIG["visuals_dir"])
    logger.info("Generated %d charts.", len(saved_charts))

    # ── Step 5: Report ──────────────────────────────────────────────────────
    logger.info("[5/5] Writing analyst report...")
    report_path = generate_report(
        df,
        results,
        CONFIG["output_dir"] / "report.md"
    )

    logger.info("=" * 60)
    logger.info("  Pipeline complete.")
    logger.info("  Report   → %s", report_path)
    logger.info("  Visuals  → %s", CONFIG["visuals_dir"])
    logger.info("  Log      → %s", CONFIG["output_dir"] / "run.log")
    logger.info("=" * 60)


# ---------------------------------------------------------------------------

if __name__ == "__main__":
    run_pipeline()
