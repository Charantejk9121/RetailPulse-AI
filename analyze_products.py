
import pandas as pd
import os

# ---------------------------------------
# 1. LOAD CLEANED SALES DATA
# ---------------------------------------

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

print("Records loaded:", len(df))

# ---------------------------------------
# 2. PRODUCT SUMMARY
# ---------------------------------------

product_summary = (
    df.groupby(["StockCode", "Description"], dropna=False)
    .agg(
        Total_Units=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum"),
        Transaction_Lines=("Invoice", "count"),
        Unique_Orders=("Invoice", "nunique"),
        Max_Single_Quantity=("Quantity", "max")
    )
    .reset_index()
)

product_summary = product_summary.sort_values(
    "Total_Revenue", ascending=False
)

# ---------------------------------------
# 3. IDENTIFY POSSIBLE SPECIAL ITEMS
# ---------------------------------------

keywords = [
    "POST", "MANUAL", "ADJUST", "FEE",
    "BANK", "DOT", "CARRIAGE", "DISCOUNT",
    "DAMAGE", "AMAZON", "SAMPLE"
]

description_text = df["Description"].fillna("").str.upper()

special_mask = description_text.apply(
    lambda description: any(
        keyword in description for keyword in keywords
    )
)

special_items = (
    df[special_mask]
    .groupby(["StockCode", "Description"], dropna=False)
    .agg(
        Total_Units=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum"),
        Transaction_Lines=("Invoice", "count"),
        Unique_Orders=("Invoice", "nunique")
    )
    .reset_index()
    .sort_values("Total_Revenue", ascending=False)
)

# ---------------------------------------
# 4. INVESTIGATE UNUSUALLY LARGE QUANTITIES
# ---------------------------------------

unusual_sales = df.nlargest(
    20, "Quantity"
)[[
    "Invoice",
    "StockCode",
    "Description",
    "Quantity",
    "Price",
    "InvoiceDate",
    "Country"
]]

# ---------------------------------------
# 5. TOP PRODUCTS BY TOTAL UNITS
# ---------------------------------------

top_units = product_summary.nlargest(
    20, "Total_Units"
)

# ---------------------------------------
# 6. SAVE REPORTS
# ---------------------------------------

output_dir = "data/processed/product_quality"
os.makedirs(output_dir, exist_ok=True)

product_summary.to_csv(
    f"{output_dir}/product_summary.csv", index=False
)

special_items.to_csv(
    f"{output_dir}/possible_special_items.csv", index=False
)

unusual_sales.to_csv(
    f"{output_dir}/unusual_sales_records.csv", index=False
)

top_units.to_csv(
    f"{output_dir}/top_products_by_units.csv", index=False
)

# ---------------------------------------
# 7. DISPLAY RESULTS
# ---------------------------------------

print("\n========== PRODUCT QUALITY OVERVIEW ==========")

print("Unique product codes:", df["StockCode"].nunique())
print("Unique product descriptions:", df["Description"].nunique())
print("Possible special item codes:", special_items["StockCode"].nunique())

print("\n========== TOP 20 PRODUCTS BY UNITS ==========")
print(top_units.to_string(index=False))

print("\n========== POSSIBLE SPECIAL ITEMS ==========")
print(special_items.head(30).to_string(index=False))

print("\n========== TOP 20 UNUSUAL QUANTITY RECORDS ==========")
print(unusual_sales.to_string(index=False))

print("\nProduct quality analysis completed!")

print("\nGenerated files:")
print("1. product_summary.csv")
print("2. possible_special_items.csv")
print("3. unusual_sales_records.csv")
print("4. top_products_by_units.csv")
print("\nOutput folder:", output_dir)
