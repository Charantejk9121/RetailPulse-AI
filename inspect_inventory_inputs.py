
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR / "data" / "processed" / "forecasting"
)

PROFILE_FILE = (
    FORECAST_DIR / "forecasting_candidate_profiles.csv"
)

FORECAST_FILE = (
    FORECAST_DIR / "corrected_demand_forecasts.csv"
)

profiles = pd.read_csv(
    PROFILE_FILE,
    dtype={"StockCode": str}
)

forecasts = pd.read_csv(
    FORECAST_FILE,
    dtype={"StockCode": str},
    parse_dates=["Forecast_Month"]
)

print("\n========== PRODUCT PROFILE ==========")

print(
    profiles[
        [
            "StockCode",
            "Total_Units",
            "Observed_Complete_Months",
            "Coefficient_of_Variation",
            "Trend",
            "Demand_Profile"
        ]
    ].head(10).to_string(index=False)
)

print("\n========== FORECAST SUMMARY ==========")

print(
    forecasts[
        [
            "StockCode",
            "Forecast_Month",
            "Overall_Forecast",
            "Product_Model",
            "Product_Forecast"
        ]
    ].to_string(index=False)
)

print("\n========== DATASET SUMMARY ==========")

print("Products in profile:", profiles["StockCode"].nunique())
print("Products in forecast:", forecasts["StockCode"].nunique())

print(
    "Forecast months:",
    forecasts["Forecast_Month"].nunique()
)
