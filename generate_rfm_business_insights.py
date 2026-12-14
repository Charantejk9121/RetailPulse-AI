
import pandas as pd
from pathlib import Path

print("Loading RFM customer data...")

input_file = Path("data/processed/analysis/customer_rfm.csv")
output_dir = Path("data/processed/analysis")
output_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(input_file)

total_customers = len(df)
total_revenue = df["Monetary"].sum()

# Aggregate customer metrics by segment
summary = (
    df.groupby("Segment")
    .agg(
        Customers=("Customer ID", "count"),
        Average_Recency=("Recency", "mean"),
        Average_Frequency=("Frequency", "mean"),
        Average_Monetary=("Monetary", "mean"),
        Total_Revenue=("Monetary", "sum")
    )
    .reset_index()
)

# Calculate business contribution percentages
summary["Customer_Percentage"] = (
    summary["Customers"] / total_customers * 100
)

summary["Revenue_Percentage"] = (
    summary["Total_Revenue"] / total_revenue * 100
)

# Sort by revenue contribution
summary = summary.sort_values(
    by="Total_Revenue",
    ascending=False
)

# Round numerical values
summary = summary.round(2)

output_file = output_dir / "rfm_business_insights.csv"
summary.to_csv(output_file, index=False)

print("\n========== RFM BUSINESS INSIGHTS ==========")
print(f"Total Customers: {total_customers}")
print(f"Known Customer Revenue: {total_revenue:,.2f}")

print("\nSegment Performance:")
print(summary.to_string(index=False))

print("\nReport saved successfully!")
print("Output:", output_file)
