
import pandas as pd

print("Loading anomaly report...")

df = pd.read_csv(
    "data/processed/product_quality/transaction_anomalies.csv",
    dtype={
        "Invoice": "string",
        "StockCode": "string"
    },
    low_memory=False
)

# Summarize flagged transactions by customer
customer_summary = (
    df.groupby("Customer ID", dropna=False)
    .agg(
        Anomaly_Transactions=("Invoice", "nunique"),
        Total_Anomaly_Units=("Quantity", "sum"),
        Total_Anomaly_Revenue=("Revenue", "sum"),
        Unique_Products=("StockCode", "nunique")
    )
    .reset_index()
    .sort_values("Total_Anomaly_Units", ascending=False)
)

print("\n========== TOP 15 CUSTOMERS ==========")

print(customer_summary.head(15).to_string(index=False))

# Summarize flagged transactions by country
country_summary = (
    df.groupby("Country")
    .agg(
        Anomaly_Transactions=("Invoice", "nunique"),
        Total_Anomaly_Units=("Quantity", "sum"),
        Total_Anomaly_Revenue=("Revenue", "sum")
    )
    .reset_index()
    .sort_values("Total_Anomaly_Units", ascending=False)
)

print("\n========== TOP 10 COUNTRIES ==========")

print(country_summary.head(10).to_string(index=False))

# Save both reports
customer_summary.to_csv(
    "data/processed/product_quality/anomalies_by_customer.csv",
    index=False
)

country_summary.to_csv(
    "data/processed/product_quality/anomalies_by_country.csv",
    index=False
)

print("\nReports saved successfully!")
