
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

print("Loading customer segmentation data...")

project_dir = Path(__file__).resolve().parent

df = pd.read_csv(
    project_dir / "data" / "processed" / "analysis" / "customer_rfm.csv"
)

output_dir = project_dir / "reports" / "visualizations" / "customer_segments"
output_dir.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

# 1. Customer distribution by segment
segment_counts = df["Segment"].value_counts()

plt.figure(figsize=(10, 6))
sns.barplot(
    x=segment_counts.values,
    y=segment_counts.index
)
plt.title("Customer Distribution by Segment")
plt.xlabel("Number of Customers")
plt.ylabel("Customer Segment")
plt.tight_layout()
plt.savefig(output_dir / "customer_distribution.png", dpi=300)
plt.close()

# 2. Revenue by segment
revenue = (
    df.groupby("Segment")["Monetary"]
    .sum()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))
sns.barplot(
    x=revenue.values,
    y=revenue.index
)
plt.title("Total Revenue by Customer Segment")
plt.xlabel("Revenue")
plt.ylabel("Customer Segment")
plt.tight_layout()
plt.savefig(output_dir / "revenue_by_segment.png", dpi=300)
plt.close()

# 3. Average monetary value by segment
avg_monetary = (
    df.groupby("Segment")["Monetary"]
    .mean()
    .sort_values(ascending=False)
)

plt.figure(figsize=(10, 6))
sns.barplot(
    x=avg_monetary.values,
    y=avg_monetary.index
)
plt.title("Average Customer Monetary Value by Segment")
plt.xlabel("Average Revenue per Customer")
plt.ylabel("Customer Segment")
plt.tight_layout()
plt.savefig(output_dir / "average_monetary_by_segment.png", dpi=300)
plt.close()

# 4. Recency vs Frequency
plt.figure(figsize=(10, 7))
sns.scatterplot(
    data=df,
    x="Recency",
    y="Frequency",
    hue="Segment",
    alpha=0.7
)
plt.title("Customer Recency vs Frequency")
plt.xlabel("Days Since Last Purchase")
plt.ylabel("Number of Orders")
plt.tight_layout()
plt.savefig(output_dir / "recency_vs_frequency.png", dpi=300)
plt.close()

print("\nAll customer segmentation charts generated!")
print("Output directory:", output_dir)
