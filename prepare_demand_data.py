
import pandas as pd
from pathlib import Path

print("Loading cleaned retail sales data...")

input_file = Path("data/processed/clean_sales.csv")
output_dir = Path("data/processed/forecasting")
output_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    input_file,
    dtype={"Invoice": str, "StockCode": str},
    parse_dates=["InvoiceDate"]
)

# Remove records without essential forecasting fields
df = df.dropna(
    subset=["StockCode", "InvoiceDate", "Quantity"]
)

# Extract month
df["Month"] = (
    df["InvoiceDate"]
    .dt.to_period("M")
    .dt.to_timestamp()
)

# Aggregate monthly demand for each product
monthly_demand = (
    df.groupby(["StockCode", "Month"])
    .agg(
        Monthly_Units_Sold=("Quantity", "sum"),
        Transaction_Lines=("Quantity", "size"),
        Unique_Orders=("Invoice", "nunique")
    )
    .reset_index()
)

# Sort records
monthly_demand = monthly_demand.sort_values(
    ["StockCode", "Month"]
)

# Save dataset
output_file = output_dir / "monthly_product_demand.csv"

monthly_demand.to_csv(output_file, index=False)

print("\n========== MONTHLY DEMAND SUMMARY ==========")
print("Products:", monthly_demand["StockCode"].nunique())
print("Product-month records:", len(monthly_demand))
print("Months:", monthly_demand["Month"].nunique())
print("Date range:",
      monthly_demand["Month"].min(),
      "to",
      monthly_demand["Month"].max())

print("\nSample records:")
print(monthly_demand.head(10).to_string(index=False))

print("\nMonthly demand dataset saved!")
print("Output:", output_file)
