
import pandas as pd
import numpy as np
from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
)

FORECAST_FILE = (
    FORECAST_DIR
    / "corrected_demand_forecasts.csv"
)

ERROR_FILE = (
    FORECAST_DIR
    / "fair_benchmark_predictions.csv"
)

OUTPUT_FILE = (
    FORECAST_DIR
    / "forecast_uncertainty_report.csv"
)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ERROR_QUANTILE = 0.90

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading corrected forecasts...")

forecasts = pd.read_csv(
    FORECAST_FILE,
    dtype={"StockCode": str},
    parse_dates=["Forecast_Month"]
)

print("Loading historical forecast errors...")

errors = pd.read_csv(
    ERROR_FILE,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

# --------------------------------------------------
# FILTER OVERALL CHAMPION MODEL
# --------------------------------------------------

errors = errors[
    errors["Model"] == "Exponential Smoothing"
].copy()

# --------------------------------------------------
# CALCULATE ABSOLUTE HISTORICAL ERRORS
# --------------------------------------------------

errors["Absolute_Error"] = (
    errors["Actual"] - errors["Predicted"]
).abs()

# Calculate one empirical error threshold per product.
error_summary = (
    errors.groupby("StockCode")
    .agg(
        Historical_Forecasts=("Absolute_Error", "count"),
        Mean_Absolute_Error=("Absolute_Error", "mean"),
        Error_90th_Percentile=(
            "Absolute_Error",
            lambda values: values.quantile(ERROR_QUANTILE)
        )
    )
    .reset_index()
)

# --------------------------------------------------
# MERGE ERROR ESTIMATES WITH FUTURE FORECASTS
# --------------------------------------------------

report = forecasts.merge(
    error_summary,
    on="StockCode",
    how="left"
)

# --------------------------------------------------
# GENERATE EMPIRICAL ERROR BANDS
# --------------------------------------------------

report["Uncertainty_Lower"] = (
    report["Overall_Forecast"]
    - report["Error_90th_Percentile"]
).clip(lower=0)

report["Uncertainty_Upper"] = (
    report["Overall_Forecast"]
    + report["Error_90th_Percentile"]
)

report["Uncertainty_Method"] = (
    "Historical 90th percentile absolute error"
)

report["Uncertainty_Quality"] = (
    "Experimental - small validation sample"
)

# --------------------------------------------------
# SAVE
# --------------------------------------------------

report.to_csv(
    OUTPUT_FILE,
    index=False
)

# --------------------------------------------------
# DISPLAY
# --------------------------------------------------

print("\n========== FORECAST UNCERTAINTY REPORT ==========")

print(
    report[
        [
            "StockCode",
            "Forecast_Month",
            "Overall_Forecast",
            "Uncertainty_Lower",
            "Uncertainty_Upper",
            "Historical_Forecasts",
            "Error_90th_Percentile"
        ]
    ].round(2).to_string(index=False)
)

print("\nSaved to:")
print(OUTPUT_FILE)
