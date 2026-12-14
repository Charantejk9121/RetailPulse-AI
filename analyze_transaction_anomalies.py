
import pandas as pd

print("Loading cleaned retail dataset...")

df = pd.read_csv(
    "data/processed/clean_sales.csv",
    dtype={
        "Invoice": "string",
        "StockCode": "string"
    },
    parse_dates=["InvoiceDate"],
    low_memory=False
)

print("Dataset loaded:", len(df), "records")

# Calculate the 99th percentile quantity for each product
product_thresholds = (
    df.groupby("StockCode")["Quantity"]
    .quantile(0.99)
    .reset_index()
)

product_thresholds.rename(
    columns={"Quantity": "Quantity_99th_Percentile"},
    inplace=True
)

# Attach each product's threshold to its transactions
df = df.merge(
    product_thresholds,
    on="StockCode",
    how="left"
)

# Flag transactions above the product-specific threshold
df["IsQuantityAnomaly"] = (
    df["Quantity"] > df["Quantity_99th_Percentile"]
)

anomalies = df[df["IsQuantityAnomaly"]].copy()

# Sort largest transactions first
anomalies = anomalies.sort_values(
    "Quantity",
    ascending=False
)

# Save the report
output_path = (
    "data/processed/product_quality/"
    "transaction_anomalies.csv"
)

anomalies.to_csv(output_path, index=False)

print("\n========== ANOMALY ANALYSIS ==========")
print("Total transactions:", len(df))
print("Flagged transactions:", len(anomalies))
print(
    "Percentage flagged:",
    round(len(anomalies) / len(df) * 100, 2),
    "%"
)

print("\nTop 20 flagged transactions:")

print(
    anomalies[
        [
            "Invoice",
            "StockCode",
            "Description",
            "Quantity",
            "Quantity_99th_Percentile",
            "Price",
            "Revenue",
            "InvoiceDate",
            "Country"
        ]
    ].head(20).to_string(index=False)
)

print("\nReport saved to:", output_path)
print("\nAnomaly analysis completed!")
