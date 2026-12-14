
import pandas as pd

print("Analyzing product demand coverage...")

df = pd.read_csv(
    "data/processed/forecasting/monthly_product_demand.csv",
    parse_dates=["Month"],
    dtype={"StockCode": str}
)

# Overall dataset coverage
total_products = df["StockCode"].nunique()
total_months = df["Month"].nunique()

coverage = (
    df.groupby("StockCode")
    .agg(
        Active_Months=("Month", "nunique"),
        Total_Units=("Monthly_Units_Sold", "sum"),
        Average_Monthly_Units=("Monthly_Units_Sold", "mean"),
        First_Sale=("Month", "min"),
        Last_Sale=("Month", "max")
    )
    .reset_index()
)

coverage["Coverage_Percentage"] = (
    coverage["Active_Months"] / total_months * 100
)

# Categorize products by observed sales months
def classify_coverage(months):
    if months >= 20:
        return "High Coverage"
    elif months >= 10:
        return "Medium Coverage"
    else:
        return "Low Coverage"

coverage["Coverage_Category"] = (
    coverage["Active_Months"].apply(classify_coverage)
)

print("\n========== DEMAND COVERAGE SUMMARY ==========")
print("Total Products:", total_products)
print("Observed Months:", total_months)

print("\nCoverage Categories:")
print(
    coverage["Coverage_Category"]
    .value_counts()
    .to_string()
)

print("\nTop 10 Products by Observed Sales Months:")
print(
    coverage.sort_values(
        "Active_Months", ascending=False
    ).head(10).to_string(index=False)
)

print("\nProducts with lowest coverage:")
print(
    coverage.sort_values(
        "Active_Months"
    ).head(10).to_string(index=False)
)

coverage.to_csv(
    "data/processed/forecasting/product_demand_coverage.csv",
    index=False
)

print("\nCoverage report saved successfully!")
