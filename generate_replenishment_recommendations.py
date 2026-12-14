
import pandas as pd
import numpy as np

from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR / "data" / "processed" / "forecasting"
)

INPUT_FILE = (
    FORECAST_DIR / "inventory_metrics.csv"
)

OUTPUT_FILE = (
    FORECAST_DIR / "replenishment_recommendations.csv"
)

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

TARGET_COVERAGE_DAYS = 30

# --------------------------------------------------
# LOAD INVENTORY METRICS
# --------------------------------------------------

print("Loading inventory metrics...")

df = pd.read_csv(
    INPUT_FILE,
    dtype={"StockCode": str}
)

# --------------------------------------------------
# TARGET INVENTORY
# --------------------------------------------------

df["Target_Stock_Level"] = np.ceil(
    df["Average_Daily_Demand"]
    * TARGET_COVERAGE_DAYS
    + df["Safety_Stock"]
).astype(int)

# --------------------------------------------------
# NET REPLENISHMENT REQUIREMENT
# --------------------------------------------------

df["Net_Replenishment_Need"] = (
    df["Target_Stock_Level"]
    - df["Current_Stock"]
).clip(lower=0)

# --------------------------------------------------
# APPLY MINIMUM ORDER QUANTITY
# --------------------------------------------------

df["Recommended_Order_Quantity"] = np.where(
    df["Net_Replenishment_Need"] > 0,
    np.maximum(
        df["Net_Replenishment_Need"],
        df["Minimum_Order_Quantity"]
    ),
    0
).astype(int)

# --------------------------------------------------
# RECOMMENDATION STATUS
# --------------------------------------------------

df["Recommendation"] = np.where(
    df["Recommended_Order_Quantity"] > 0,
    "Place Replenishment Order",
    "No Immediate Order"
)

# --------------------------------------------------
# PRIORITY
# --------------------------------------------------

df["Priority"] = np.select(
    [
        df["Current_Stock"] <= df["Lead_Time_Demand"],
        df["Current_Stock"] <= df["Reorder_Point"]
    ],
    [
        "Critical",
        "High"
    ],
    default="Normal"
)

# --------------------------------------------------
# POST-ORDER STOCK
# --------------------------------------------------

df["Projected_Stock_After_Order"] = (
    df["Current_Stock"]
    + df["Recommended_Order_Quantity"]
)

# --------------------------------------------------
# SAVE
# --------------------------------------------------

df.to_csv(
    OUTPUT_FILE,
    index=False
)

# --------------------------------------------------
# REPORT
# --------------------------------------------------

print("\n========== REPLENISHMENT RECOMMENDATIONS ==========")

print(
    df[
        [
            "StockCode",
            "Current_Stock",
            "Reorder_Point",
            "Target_Stock_Level",
            "Minimum_Order_Quantity",
            "Recommended_Order_Quantity",
            "Projected_Stock_After_Order",
            "Priority",
            "Recommendation"
        ]
    ].to_string(index=False)
)

print("\nProducts requiring replenishment:",
      (df["Recommended_Order_Quantity"] > 0).sum())

print("\nTotal recommended units:",
      df["Recommended_Order_Quantity"].sum())

print("\nSaved to:")
print(OUTPUT_FILE)
