
import warnings
import numpy as np
import pandas as pd

from pathlib import Path
from statsmodels.tsa.holtwinters import SimpleExpSmoothing

warnings.filterwarnings("ignore")

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
    / "sample_forecasting_dataset.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
)

OUTPUT_FILE = (
    OUTPUT_DIR
    / "corrected_demand_forecasts.csv"
)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

FORECAST_HORIZON = 3

PRODUCT_CHAMPIONS = {
    "21212": "Moving Average",
    "84077": "Exponential Smoothing",
    "85099B": "Naive"
}

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading historical demand data...")

df = pd.read_csv(
    INPUT_FILE,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

df = df.sort_values(
    ["StockCode", "Month"]
)

# --------------------------------------------------
# REMOVE INCOMPLETE DECEMBER 2011
# --------------------------------------------------

print("Removing incomplete December 2011...")

df = df[
    df["Month"] < pd.Timestamp("2011-12-01")
].copy()

# --------------------------------------------------
# FORECAST GENERATION
# --------------------------------------------------

print("Generating corrected forecasts...")

forecast_rows = []

for product in sorted(df["StockCode"].unique()):

    product_df = (
        df[df["StockCode"] == product]
        .sort_values("Month")
        .copy()
    )

    history = (
        product_df["Monthly_Units_Sold"]
        .astype(float)
        .tolist()
    )

    last_month = product_df["Month"].max()

    future_months = pd.date_range(
        start=last_month + pd.offsets.MonthBegin(1),
        periods=FORECAST_HORIZON,
        freq="MS"
    )

    # --------------------------------------------------
    # OVERALL CHAMPION
    # --------------------------------------------------

    ses_model = SimpleExpSmoothing(
        history,
        initialization_method="estimated"
    ).fit(optimized=True)

    ses_forecasts = np.maximum(
        0,
        ses_model.forecast(FORECAST_HORIZON)
    )

    # --------------------------------------------------
    # PRODUCT-SPECIFIC MODEL
    # --------------------------------------------------

    challenger_name = PRODUCT_CHAMPIONS[product]

    if challenger_name == "Moving Average":

        challenger_forecasts = [
            float(np.mean(history[-3:]))
        ] * FORECAST_HORIZON

    elif challenger_name == "Exponential Smoothing":

        challenger_forecasts = ses_forecasts.copy()

    elif challenger_name == "Naive":

        challenger_forecasts = [
            float(history[-1])
        ] * FORECAST_HORIZON

    else:
        raise ValueError(
            f"Unknown product model: {challenger_name}"
        )

    # --------------------------------------------------
    # SAVE FORECASTS
    # --------------------------------------------------

    for i, forecast_month in enumerate(future_months):

        forecast_rows.append({

            "StockCode": product,

            "Forecast_Month": forecast_month,

            "Forecast_Horizon": i + 1,

            "Last_Training_Month": last_month,

            "Overall_Model": "Exponential Smoothing",

            "Overall_Forecast": round(
                float(ses_forecasts[i]), 2
            ),

            "Product_Model": challenger_name,

            "Product_Forecast": round(
                float(challenger_forecasts[i]), 2
            ),

            "Forecast_Type": "Experimental"

        })

# --------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------

forecast_df = pd.DataFrame(
    forecast_rows
)

forecast_df.to_csv(
    OUTPUT_FILE,
    index=False
)

# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\n========== CORRECTED FORECAST SUMMARY ==========")

print(
    forecast_df.to_string(index=False)
)

print("\nHistorical training cutoff:")
print(df["Month"].max())

print("\nProducts:", forecast_df["StockCode"].nunique())

print("Forecast records:", len(forecast_df))

print("\nSaved to:")
print(OUTPUT_FILE)
