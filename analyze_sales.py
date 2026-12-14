
import pandas as pd
import os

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
# -------------------------------
# 1. Overall business KPIs
# -------------------------------

total_revenue = df["Revenue"].sum()
total_units = df["Quantity"].sum()
total_orders = df["Invoice"].nunique()
total_customers = df["Customer ID"].nunique()
total_products = df["StockCode"].nunique()

average_order_value = total_revenue / total_orders

print("\n========== BUSINESS OVERVIEW ==========")
print(f"Total Revenue:       {total_revenue:,.2f}")
print(f"Total Units Sold:    {total_units:,.0f}")
print(f"Total Orders:        {total_orders:,}")
print(f"Unique Customers:    {total_customers:,}")
print(f"Unique Products:     {total_products:,}")
print(f"Average Order Value: {average_order_value:,.2f}")

# -------------------------------
# 2. Monthly sales analysis
# -------------------------------

df["Month"] = df["InvoiceDate"].dt.to_period("M").astype(str)

monthly_sales = (
    df.groupby("Month")
    .agg(
        Revenue=("Revenue", "sum"),
        Units_Sold=("Quantity", "sum"),
        Orders=("Invoice", "nunique"),
        Unique_Customers=("Customer ID", "nunique")
    )
    .reset_index()
)

monthly_sales["Average_Order_Value"] = (
    monthly_sales["Revenue"] / monthly_sales["Orders"]
)

# -------------------------------
# 3. Top 10 products
# -------------------------------

top_products = (
    df.groupby(["StockCode", "Description"])
    .agg(
        Revenue=("Revenue", "sum"),
        Units_Sold=("Quantity", "sum"),
        Orders=("Invoice", "nunique")
    )
    .reset_index()
    .sort_values("Revenue", ascending=False)
    .head(10)
)

# -------------------------------
# 4. Top 10 countries
# -------------------------------

country_sales = (
    df.groupby("Country")
    .agg(
        Revenue=("Revenue", "sum"),
        Units_Sold=("Quantity", "sum"),
        Orders=("Invoice", "nunique"),
        Unique_Customers=("Customer ID", "nunique")
    )
    .reset_index()
    .sort_values("Revenue", ascending=False)
    .head(10)
)

# -------------------------------
# 5. Save analysis outputs
# -------------------------------

os.makedirs("data/processed/analysis", exist_ok=True)

monthly_sales.to_csv(
    "data/processed/analysis/monthly_sales.csv",
    index=False
)

top_products.to_csv(
    "data/processed/analysis/top_products.csv",
    index=False
)

country_sales.to_csv(
    "data/processed/analysis/country_sales.csv",
    index=False
)

kpi_summary = pd.DataFrame({
    "Metric": [
        "Total Revenue",
        "Total Units Sold",
        "Total Orders",
        "Unique Customers",
        "Unique Products",
        "Average Order Value"
    ],
    "Value": [
        total_revenue,
        total_units,
        total_orders,
        total_customers,
        total_products,
        average_order_value
    ]
})

kpi_summary.to_csv(
    "data/processed/analysis/business_kpis.csv",
    index=False
)

# -------------------------------
# 6. Display results
# -------------------------------

print("\n========== TOP 10 PRODUCTS ==========")
print(top_products.to_string(index=False))

print("\n========== TOP 10 COUNTRIES ==========")
print(country_sales.to_string(index=False))

print("\n========== MONTHLY SALES ==========")
print(monthly_sales.to_string(index=False))

print("\nSales analysis completed successfully!")

print("\nGenerated files:")
print("1. monthly_sales.csv")
print("2. top_products.csv")
print("3. country_sales.csv")
print("4. business_kpis.csv")
