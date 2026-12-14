
import os
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------
# 1. SETUP
# ---------------------------------------

print("Loading sales analysis files...")

output_dir = "reports/visualizations"
os.makedirs(output_dir, exist_ok=True)

monthly = pd.read_csv("data/processed/analysis/monthly_sales.csv")
products = pd.read_csv("data/processed/analysis/top_products.csv")
countries = pd.read_csv("data/processed/analysis/country_sales.csv")

monthly["Month"] = pd.to_datetime(monthly["Month"])
monthly = monthly.sort_values("Month")

print("Sales files loaded successfully!")

# ---------------------------------------
# 2. MONTHLY REVENUE TREND
# ---------------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["Month"],
    monthly["Revenue"],
    marker="o",
    linewidth=2
)

plt.title("Monthly Revenue Trend", fontsize=16)
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    f"{output_dir}/monthly_revenue.png",
    dpi=300
)
plt.close()

# ---------------------------------------
# 3. MONTHLY UNITS SOLD
# ---------------------------------------

plt.figure(figsize=(12, 6))

plt.bar(
    monthly["Month"].dt.strftime("%b %Y"),
    monthly["Units_Sold"]
)

plt.title("Monthly Units Sold", fontsize=16)
plt.xlabel("Month")
plt.ylabel("Units Sold")
plt.xticks(rotation=60)
plt.tight_layout()

plt.savefig(
    f"{output_dir}/monthly_units_sold.png",
    dpi=300
)
plt.close()

# ---------------------------------------
# 4. TOP 10 PRODUCTS BY REVENUE
# ---------------------------------------

top_products = products.nlargest(10, "Revenue")
top_products = top_products.sort_values("Revenue")

plt.figure(figsize=(12, 7))

plt.barh(
    top_products["Description"],
    top_products["Revenue"]
)

plt.title("Top 10 Products by Revenue", fontsize=16)
plt.xlabel("Revenue")
plt.ylabel("Product")
plt.tight_layout()

plt.savefig(
    f"{output_dir}/top_products.png",
    dpi=300
)
plt.close()

# ---------------------------------------
# 5. TOP 10 COUNTRIES BY REVENUE
# ---------------------------------------

top_countries = countries.nlargest(10, "Revenue")
top_countries = top_countries.sort_values("Revenue")

plt.figure(figsize=(12, 7))

plt.barh(
    top_countries["Country"],
    top_countries["Revenue"]
)

plt.title("Top 10 Countries by Revenue", fontsize=16)
plt.xlabel("Revenue")
plt.ylabel("Country")
plt.tight_layout()

plt.savefig(
    f"{output_dir}/country_revenue.png",
    dpi=300
)
plt.close()

# ---------------------------------------
# 6. MONTHLY ORDER TREND
# ---------------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["Month"],
    monthly["Orders"],
    marker="o",
    linewidth=2
)

plt.title("Monthly Order Trend", fontsize=16)
plt.xlabel("Month")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    f"{output_dir}/monthly_orders.png",
    dpi=300
)
plt.close()

# ---------------------------------------
# 7. MONTHLY AVERAGE ORDER VALUE
# ---------------------------------------

plt.figure(figsize=(12, 6))

plt.plot(
    monthly["Month"],
    monthly["Average_Order_Value"],
    marker="o",
    linewidth=2
)

plt.title("Monthly Average Order Value", fontsize=16)
plt.xlabel("Month")
plt.ylabel("Average Order Value")
plt.xticks(rotation=45)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    f"{output_dir}/monthly_aov.png",
    dpi=300
)
plt.close()

# ---------------------------------------
# 8. COMPLETION
# ---------------------------------------

print("\n========== VISUALIZATION RESULTS ==========")

charts = [
    "monthly_revenue.png",
    "monthly_units_sold.png",
    "top_products.png",
    "country_revenue.png",
    "monthly_orders.png",
    "monthly_aov.png"
]

for chart in charts:
    print("Generated:", chart)

print("\nAll six visualizations created successfully!")
print("Output folder:", output_dir)