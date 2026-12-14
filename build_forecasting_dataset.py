
import pandas as pd
from pathlib import Path

print("Building forecasting time series dataset...")

base = Path("data/processed/forecasting")

input_file = base / "monthly_product_demand.csv"

df = pd.read_csv(
    input_file,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

# Start with three sample products
selected_products = ["84077", "85099B", "21212"]

# Exclude incomplete December 2011
df = df[
    df["Month"] < pd.Timestamp("2011-12-01")
].copy()

all_series = []

for product in selected_products:

    product_data = df[
        df["StockCode"] == product
    ].copy()

    if product_data.empty:
        print(f"Product {product} not found. Skipping.")
        continue

    # Calendar between first and last observed sales
    calendar = pd.date_range(
        start=product_data["Month"].min(),
        end=product_data["Month"].max(),
        freq="MS"
    )

    # Build complete monthly index
    product_calendar = pd.DataFrame({
        "Month": calendar
    })

    # Merge actual sales with calendar
    product_calendar = product_calendar.merge(
        product_data,
        on="Month",
        how="left"
    )

    product_calendar["StockCode"] = product

    # Identify observed and unobserved months
    product_calendar["Sales_Observed"] = (
        product_calendar["Monthly_Units_Sold"]
        .notna()
        .astype(int)
    )

    product_calendar["Observation_Status"] = (
        product_calendar["Sales_Observed"]
        .map({
            1: "Observed Sales",
            0: "Missing Observation"
        })
    )

    all_series.append(product_calendar)

# Combine all products
forecasting_data = pd.concat(
    all_series,
    ignore_index=True
)

forecasting_data = forecasting_data[
    [
        "StockCode",
        "Month",
        "Monthly_Units_Sold",
        "Transaction_Lines",
        "Unique_Orders",
        "Sales_Observed",
        "Observation_Status"
    ]
]

forecasting_data = forecasting_data.sort_values(
    ["StockCode", "Month"]
)

# Save dataset
output_file = base / "sample_forecasting_dataset.csv"

forecasting_data.to_csv(
    output_file,
    index=False
)

# Summary
print("\n========== FORECASTING DATASET SUMMARY ==========")

print("Products:", forecasting_data["StockCode"].nunique())
print("Total calendar records:", len(forecasting_data))

print("\nObservation status:")
print(
    forecasting_data["Observation_Status"]
    .value_counts()
    .to_string()
)

print("\nProduct-level summary:")

for product, group in forecasting_data.groupby("StockCode"):

    print(f"\nProduct: {product}")
    print("Calendar months:", len(group))
    print("Observed months:", group["Sales_Observed"].sum())
    print(
        "Missing observations:",
        (group["Sales_Observed"] == 0).sum()
    )

print("\nSample records:")
print(forecasting_data.head(15).to_string(index=False))

print("\nForecasting dataset saved!")
print("Output:", output_file)
