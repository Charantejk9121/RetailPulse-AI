
import pandas as pd

file_path = "data/raw/online_retail_II.xlsx"

print("Loading retail data...")

df1 = pd.read_excel(file_path, sheet_name="Year 2009-2010")
df2 = pd.read_excel(file_path, sheet_name="Year 2010-2011")

df = pd.concat([df1, df2], ignore_index=True)

# Convert invoice identifiers to strings
df["Invoice"] = df["Invoice"].astype(str)

# Identify cancellation invoices
df["IsCancellation"] = df["Invoice"].str.startswith("C")

print("\n========== CANCELLATION ANALYSIS ==========")

print("Cancellation invoices:",
      df["IsCancellation"].sum())

print("\nNegative quantity records by invoice type:")

print(pd.crosstab(
    df["IsCancellation"],
    df["Quantity"] < 0
))

print("\nSample cancellation records:")

print(
    df[df["IsCancellation"]]
    [["Invoice", "StockCode", "Description",
      "Quantity", "Price"]]
    .head(10).to_string(index=False)
)

print("\n========== NEGATIVE PRICE ANALYSIS ==========")

negative_prices = df[df["Price"] < 0]

print("Negative price records:", len(negative_prices))

print(negative_prices[
    ["Invoice", "StockCode", "Description",
     "Quantity", "Price", "Country"]
].to_string(index=False))

print("\n========== ZERO PRICE ANALYSIS ==========")

zero_prices = df[df["Price"] == 0]

print("Zero price records:", len(zero_prices))

print("\nMost common zero-price descriptions:")

print(
    zero_prices["Description"]
    .value_counts()
    .head(15)
)

print("\n========== DUPLICATE ANALYSIS ==========")

duplicates = df[df.duplicated(keep=False)]

print("Rows involved in exact duplicates:", len(duplicates))

print("\nSample duplicate records:")

print(
    duplicates.sort_values(
        ["Invoice", "StockCode"]
    ).head(20).to_string(index=False)
)

print("\n========== DATA QUALITY INVESTIGATION COMPLETE ==========")
