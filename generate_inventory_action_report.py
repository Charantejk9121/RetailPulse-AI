
import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR / "data" / "processed" / "forecasting"
)

INPUT_FILE = FORECAST_DIR / "inventory_risk_report.csv"
OUTPUT_FILE = FORECAST_DIR / "inventory_action_report.csv"

print("Loading inventory risk data...")

df = pd.read_csv(
    INPUT_FILE,
    dtype={"StockCode": str}
)

# Estimated deficit under average lead-time demand
df["Lead_Time_Stock_Deficit"] = np.ceil(
    (-df["Estimated_Stock_At_Arrival"]).clip(lower=0)
).astype(int)

# Consistent action policy
df["Recommended_Action"] = np.select(
    [
        df["Stockout_Risk"] == "High",
        df["Recommended_Order_Quantity"] > 0
    ],
    [
        "Expedite Replenishment",
        "Place Replenishment Order"
    ],
    default="No Immediate Action"
)

df["Action_Priority"] = np.select(
    [
        df["Recommended_Action"] == "Expedite Replenishment",
        df["Recommended_Action"] == "Place Replenishment Order"
    ],
    [
        "Urgent",
        "Routine"
    ],
    default="Low"
)

df.to_csv(OUTPUT_FILE, index=False)

print("\n========== UPDATED INVENTORY ACTION REPORT ==========")

print(
    df[
        [
            "StockCode",
            "Current_Stock",
            "Days_of_Inventory_Cover",
            "Lead_Time_Stock_Deficit",
            "Recommended_Order_Quantity",
            "Action_Priority",
            "Recommended_Action"
        ]
    ].to_string(index=False)
)

print("\n========== ACTION SUMMARY ==========")

print(df["Recommended_Action"].value_counts())

print("\nSaved to:")
print(OUTPUT_FILE)
