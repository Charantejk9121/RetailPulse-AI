
import pandas as pd

print("Loading original cleaned sales and anomaly report...")

sales = pd.read_csv(
    "data/processed/clean_sales.csv",
    dtype={"Invoice": "string", "StockCode": "string"},
    low_memory=False
)

anomalies = pd.read_csv(
    "data/processed/product_quality/transaction_anomalies.csv",
    dtype={"Invoice": "string", "StockCode": "string"},
    low_memory=False
)

# Total sales by product
total_sales = (
    sales.groupby("StockCode")
    .agg(
        Description=("Description", "first"),
        Total_Units=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum"),
        Total_Transactions=("Invoice", "nunique")
    )
    .reset_index()
)

# Flagged sales by product
bulk_sales = (
    anomalies.groupby("StockCode")
    .agg(
        Bulk_Units=("Quantity", "sum"),
        Bulk_Revenue=("Revenue", "sum"),
        Bulk_Transactions=("Invoice", "nunique")
    )
    .reset_index()
)

# Combine both summaries
impact = total_sales.merge(
    bulk_sales,
    on="StockCode",
    how="left"
)

impact[["Bulk_Units", "Bulk_Revenue", "Bulk_Transactions"]] = (
    impact[["Bulk_Units", "Bulk_Revenue", "Bulk_Transactions"]]
    .fillna(0)
)

# Calculate the share of units from flagged transactions
impact["Bulk_Unit_Percentage"] = (
    impact["Bulk_Units"] / impact["Total_Units"] * 100
)

impact = impact.sort_values(
    "Bulk_Units",
    ascending=False
)

output_path = (
    "data/processed/product_quality/"
    "bulk_product_impact.csv"
)

impact.to_csv(output_path, index=False)

print("\n========== TOP 20 PRODUCTS BY BULK UNITS ==========")

print(
    impact[
        [
            "StockCode",
            "Description",
            "Total_Units",
            "Bulk_Units",
            "Bulk_Unit_Percentage",
            "Bulk_Transactions"
        ]
    ].head(20).to_string(index=False)
)

print("\n========== OVERALL IMPACT ==========")

print("Total product codes:", len(impact))
print("Products with flagged transactions:", (impact["Bulk_Units"] > 0).sum())
print("Total units in clean dataset:", sales["Quantity"].sum())
print("Total flagged units:", anomalies["Quantity"].sum())

print("\nReport saved to:", output_path)
print("\nBulk product impact analysis completed!")
