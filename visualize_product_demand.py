
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

print("Visualizing selected product demand patterns...")

data_file = Path(
    "data/processed/forecasting/monthly_product_demand.csv"
)

output_dir = Path(
    "reports/visualizations/forecasting"
)
output_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    data_file,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

selected_products = ["84077", "85099B", "21212"]

sns.set_theme(style="whitegrid")

for product in selected_products:

    product_data = df[
        df["StockCode"] == product
    ].sort_values("Month")

    if product_data.empty:
        print(f"Product {product} not found.")
        continue

    plt.figure(figsize=(12, 6))

    sns.lineplot(
        data=product_data,
        x="Month",
        y="Monthly_Units_Sold",
        marker="o"
    )

    plt.title(f"Monthly Demand Pattern - Product {product}")
    plt.xlabel("Month")
    plt.ylabel("Units Sold")
    plt.xticks(rotation=45)
    plt.tight_layout()

    plt.savefig(
        output_dir / f"demand_{product}.png",
        dpi=300
    )

    plt.close()

    print(
        f"Generated chart for {product} "
        f"({len(product_data)} observed months)"
    )

print("\nAll selected product demand charts generated!")
print("Output directory:", output_dir)
