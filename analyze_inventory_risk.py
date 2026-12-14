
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
    FORECAST_DIR / "replenishment_recommendations.csv"
)

OUTPUT_FILE = (
    FORECAST_DIR / "inventory_risk_report.csv"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading replenishment recommendations...")

df = pd.read_csv(
    INPUT_FILE,
    dtype={"StockCode": str}
)

# --------------------------------------------------
# DAYS OF INVENTORY COVER
# --------------------------------------------------

df["Days_of_Inventory_Cover"] = (
    df["Current_Stock"]
    / df["Average_Daily_Demand"]
)

# --------------------------------------------------
# ESTIMATED STOCK AT ARRIVAL
# --------------------------------------------------

df["Expected_Lead_Time_Demand"] = (
    df["Average_Daily_Demand"]
    * df["Lead_Time_Days"]
)

df["Estimated_Stock_At_Arrival"] = (
    df["Current_Stock"]
    - df["Expected_Lead_Time_Demand"]
)

# --------------------------------------------------
# STOCKOUT RISK
# --------------------------------------------------

df["Stockout_Risk"] = np.select(
    [
        df["Days_of_Inventory_Cover"]
        <= df["Lead_Time_Days"],

        df["Days_of_Inventory_Cover"]
        <= df["Lead_Time_Days"] + 7
    ],
    [
        "High",
        "Medium"
    ],
    default="Low"
)

# --------------------------------------------------
# INVENTORY RISK STATUS
# --------------------------------------------------

df["Inventory_Risk_Status"] = np.select(
    [
        df["Estimated_Stock_At_Arrival"] <= 0,

        df["Current_Stock"]
        <= df["Reorder_Point"]
    ],
    [
        "Potential Stockout Before Replenishment",
        "Reorder Point Breached"
    ],
    default="Inventory Above Reorder Point"
)

# --------------------------------------------------
# SAVE REPORT
# --------------------------------------------------

df.to_csv(
    OUTPUT_FILE,
    index=False
)

# --------------------------------------------------
# DISPLAY
# --------------------------------------------------

print("\n========== INVENTORY RISK REPORT ==========")

print(
    df[
        [
            "StockCode",
            "Current_Stock",
            "Average_Daily_Demand",
            "Lead_Time_Days",
            "Days_of_Inventory_Cover",
            "Estimated_Stock_At_Arrival",
            "Stockout_Risk",
            "Inventory_Risk_Status"
        ]
    ].round(2).to_string(index=False)
)

print("\n========== RISK SUMMARY ==========")

print(
    df["Stockout_Risk"].value_counts()
)

print("\nSaved to:")
print(OUTPUT_FILE)
