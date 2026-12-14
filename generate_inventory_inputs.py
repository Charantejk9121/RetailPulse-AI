
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR / "data" / "processed" / "forecasting"
)

FORECAST_FILE = (
    FORECAST_DIR / "corrected_demand_forecasts.csv"
)

OUTPUT_FILE = (
    FORECAST_DIR / "simulated_inventory_inputs.csv"
)

# --------------------------------------------------
# LOAD FORECAST PRODUCTS
# --------------------------------------------------

print("Loading forecast products...")

forecasts = pd.read_csv(
    FORECAST_FILE,
    dtype={"StockCode": str}
)

products = sorted(
    forecasts["StockCode"].unique()
)

# --------------------------------------------------
# SIMULATED INVENTORY ASSUMPTIONS
# --------------------------------------------------

# These values are fictional and created only
# for demonstrating inventory planning.

inventory_assumptions = {

    "21212": {
        "Current_Stock": 1800,
        "Lead_Time_Days": 14,
        "Service_Level": 0.95,
        "Minimum_Order_Quantity": 500,
        "Supplier": "Simulated Supplier A"
    },

    "84077": {
        "Current_Stock": 2500,
        "Lead_Time_Days": 21,
        "Service_Level": 0.95,
        "Minimum_Order_Quantity": 300,
        "Supplier": "Simulated Supplier B"
    },

    "85099B": {
        "Current_Stock": 4200,
        "Lead_Time_Days": 10,
        "Service_Level": 0.95,
        "Minimum_Order_Quantity": 400,
        "Supplier": "Simulated Supplier C"
    }

}

# --------------------------------------------------
# BUILD INVENTORY DATASET
# --------------------------------------------------

inventory_rows = []

for product in products:

    if product not in inventory_assumptions:
        print(f"Missing assumptions for product: {product}")
        continue

    row = {
        "StockCode": product,
        **inventory_assumptions[product]
    }

    inventory_rows.append(row)

inventory_df = pd.DataFrame(
    inventory_rows
)

inventory_df["Data_Source"] = "Simulated"

# --------------------------------------------------
# VALIDATE
# --------------------------------------------------

assert inventory_df["StockCode"].is_unique

assert (
    inventory_df["Current_Stock"] >= 0
).all()

assert (
    inventory_df["Lead_Time_Days"] > 0
).all()

assert (
    inventory_df["Service_Level"].between(0, 1)
).all()

# --------------------------------------------------
# SAVE
# --------------------------------------------------

inventory_df.to_csv(
    OUTPUT_FILE,
    index=False
)

print("\n========== SIMULATED INVENTORY INPUTS ==========")

print(
    inventory_df.to_string(index=False)
)

print("\nProducts:", len(inventory_df))

print("\nSaved to:")
print(OUTPUT_FILE)
