
import pandas as pd
import numpy as np

from pathlib import Path
from scipy.stats import norm

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR / "data" / "processed" / "forecasting"
)

PROFILE_FILE = (
    FORECAST_DIR / "forecasting_candidate_profiles.csv"
)

INVENTORY_FILE = (
    FORECAST_DIR / "simulated_inventory_inputs.csv"
)

OUTPUT_FILE = (
    FORECAST_DIR / "inventory_metrics.csv"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading product demand profiles...")

profiles = pd.read_csv(
    PROFILE_FILE,
    dtype={"StockCode": str}
)

print("Loading simulated inventory inputs...")

inventory = pd.read_csv(
    INVENTORY_FILE,
    dtype={"StockCode": str}
)

# --------------------------------------------------
# MERGE
# --------------------------------------------------

df = inventory.merge(
    profiles[
        [
            "StockCode",
            "Average_Monthly_Demand",
            "Demand_Std_Dev",
            "Coefficient_of_Variation",
            "Demand_Profile"
        ]
    ],
    on="StockCode",
    how="left",
    validate="one_to_one"
)

if df["Average_Monthly_Demand"].isna().any():
    raise ValueError("Missing demand profile for an inventory product.")

# --------------------------------------------------
# SERVICE LEVEL FACTORS
# --------------------------------------------------

df["Z_Score"] = df["Service_Level"].apply(
    lambda level: norm.ppf(level)
)

# --------------------------------------------------
# DAILY DEMAND ESTIMATES
# --------------------------------------------------

df["Average_Daily_Demand"] = (
    df["Average_Monthly_Demand"] / 30
)

df["Daily_Demand_Std_Dev"] = (
    df["Demand_Std_Dev"] / np.sqrt(30)
)

# --------------------------------------------------
# SAFETY STOCK
# --------------------------------------------------

df["Safety_Stock"] = (
    df["Z_Score"]
    * df["Daily_Demand_Std_Dev"]
    * np.sqrt(df["Lead_Time_Days"])
)

df["Safety_Stock"] = np.ceil(
    df["Safety_Stock"]
).astype(int)

# --------------------------------------------------
# REORDER POINT
# --------------------------------------------------

df["Lead_Time_Demand"] = (
    df["Average_Daily_Demand"]
    * df["Lead_Time_Days"]
)

df["Reorder_Point"] = np.ceil(
    df["Lead_Time_Demand"] + df["Safety_Stock"]
).astype(int)

# --------------------------------------------------
# INVENTORY STATUS
# --------------------------------------------------

df["Inventory_Status"] = np.where(
    df["Current_Stock"] <= df["Reorder_Point"],
    "Reorder Required",
    "Stock Available"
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

print("\n========== INVENTORY METRICS REPORT ==========")

print(
    df[
        [
            "StockCode",
            "Current_Stock",
            "Average_Daily_Demand",
            "Daily_Demand_Std_Dev",
            "Lead_Time_Days",
            "Safety_Stock",
            "Reorder_Point",
            "Inventory_Status"
        ]
    ].round(2).to_string(index=False)
)

print("\nSaved to:")
print(OUTPUT_FILE)
