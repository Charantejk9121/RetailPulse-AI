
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

# Exclude customers with missing IDs for customer segmentation
df = df.dropna(subset=["Customer ID"]).copy()

# Use the day after the latest transaction as the reference date
reference_date = df["InvoiceDate"].max().normalize() + pd.Timedelta(days=1)

print("Reference date:", reference_date.date())

# Calculate customer-level RFM metrics
rfm = (
    df.groupby("Customer ID")
    .agg(
        Last_Purchase=("InvoiceDate", "max"),
        Frequency=("Invoice", "nunique"),
        Monetary=("Revenue", "sum")
    )
    .reset_index()
)

# Recency = days since last purchase
rfm["Recency"] = (
    reference_date - rfm["Last_Purchase"].dt.normalize()
).dt.days

# Score each metric from 1 to 5
# Higher recency score means more recent purchase
rfm["R_Score"] = pd.qcut(
    rfm["Recency"].rank(method="first"),
    5,
    labels=[5, 4, 3, 2, 1]
).astype(int)

rfm["F_Score"] = pd.qcut(
    rfm["Frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["M_Score"] = pd.qcut(
    rfm["Monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

# Combined RFM score
rfm["RFM_Score"] = (
    rfm["R_Score"].astype(str)
    + rfm["F_Score"].astype(str)
    + rfm["M_Score"].astype(str)
)

# Simple interpretable customer segmentation
def segment_customer(row):
    if row["R_Score"] >= 4 and row["F_Score"] >= 4 and row["M_Score"] >= 4:
        return "Champions"

    elif row["R_Score"] >= 3 and row["F_Score"] >= 4:
        return "Loyal Customers"

    elif row["R_Score"] >= 4 and row["F_Score"] <= 2:
        return "Recent Customers"

    elif row["R_Score"] <= 2 and row["F_Score"] >= 3:
        return "At Risk"

    elif row["R_Score"] <= 2 and row["F_Score"] <= 2:
        return "Hibernating"

    else:
        return "Potential Loyalists"


rfm["Segment"] = rfm.apply(segment_customer, axis=1)

# Save detailed customer segmentation
output_path = "data/processed/analysis/customer_rfm.csv"
rfm.to_csv(output_path, index=False)

# Segment summary
segment_summary = (
    rfm.groupby("Segment")
    .agg(
        Customers=("Customer ID", "count"),
        Average_Recency=("Recency", "mean"),
        Average_Frequency=("Frequency", "mean"),
        Average_Monetary=("Monetary", "mean"),
        Total_Revenue=("Monetary", "sum")
    )
    .reset_index()
    .sort_values("Total_Revenue", ascending=False)
)

segment_summary.to_csv(
    "data/processed/analysis/customer_segments.csv",
    index=False
)

print("\n========== RFM SUMMARY ==========")
print("Customers analyzed:", len(rfm))
print("Total customer revenue:", round(rfm["Monetary"].sum(), 2))

print("\n========== CUSTOMER SEGMENTS ==========")
print(segment_summary.round(2).to_string(index=False))

print("\nSaved:")
print(output_path)
print("data/processed/analysis/customer_segments.csv")

print("\nCustomer RFM analysis completed!")
