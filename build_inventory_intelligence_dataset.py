
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR / "data" / "processed" / "forecasting"
)

FILES = {
    "inventory": "inventory_metrics.csv",
    "replenishment": "replenishment_recommendations.csv",
    "risk": "inventory_risk_report.csv",
    "actions": "inventory_action_report.csv"
}

OUTPUT_FILE = (
    FORECAST_DIR / "inventory_intelligence.csv"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading inventory intelligence components...")

dataframes = {}

for name, filename in FILES.items():

    filepath = FORECAST_DIR / filename

    dataframes[name] = pd.read_csv(
        filepath,
        dtype={"StockCode": str}
    )

    print(
        f"{name}: {len(dataframes[name])} records"
    )

# --------------------------------------------------
# SELECT REQUIRED COLUMNS
# --------------------------------------------------

inventory = dataframes["inventory"][
    [
        "StockCode",
        "Current_Stock",
        "Average_Daily_Demand",
        "Safety_Stock",
        "Reorder_Point"
    ]
]

replenishment = dataframes["replenishment"][
    [
        "StockCode",
        "Target_Stock_Level",
        "Recommended_Order_Quantity",
        "Projected_Stock_After_Order"
    ]
]

risk = dataframes["risk"][
    [
        "StockCode",
        "Days_of_Inventory_Cover",
        "Stockout_Risk",
        "Inventory_Risk_Status"
    ]
]

actions = dataframes["actions"][
    [
        "StockCode",
        "Lead_Time_Stock_Deficit",
        "Action_Priority",
        "Recommended_Action"
    ]
]

# --------------------------------------------------
# MERGE
# --------------------------------------------------

print("\nMerging inventory intelligence...")

merged = inventory.merge(
    replenishment,
    on="StockCode",
    validate="one_to_one"
)

merged = merged.merge(
    risk,
    on="StockCode",
    validate="one_to_one"
)

merged = merged.merge(
    actions,
    on="StockCode",
    validate="one_to_one"
)

# --------------------------------------------------
# DATA QUALITY CHECKS
# --------------------------------------------------

assert merged["StockCode"].is_unique

assert not merged.isna().any().any()

# --------------------------------------------------
# SAVE
# --------------------------------------------------

merged.to_csv(
    OUTPUT_FILE,
    index=False
)

# --------------------------------------------------
# REPORT
# --------------------------------------------------

print("\n========== INVENTORY INTELLIGENCE DATASET ==========")

print(
    merged.to_string(index=False)
)

print("\nProducts:", len(merged))

print("\nColumns:", len(merged.columns))

print("\nSaved to:")
print(OUTPUT_FILE)
