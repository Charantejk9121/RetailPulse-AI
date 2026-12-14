
import pandas as pd
import os

file_path = "data/raw/online_retail_II.xlsx"

print("Loading complete retail dataset...")

# Load both sheets
df_2009 = pd.read_excel(
    file_path,
    sheet_name="Year 2009-2010"
)

df_2010 = pd.read_excel(
    file_path,
    sheet_name="Year 2010-2011"
)

# Combine both years
df = pd.concat(
    [df_2009, df_2010],
    ignore_index=True
)

print("\n========== DATASET OVERVIEW ==========")

print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

print("\nColumn Names:")
print(df.columns.tolist())

print("\nData Types:")
print(df.dtypes)

print("\n========== MISSING VALUES ==========")

print(df.isnull().sum())

print("\nMissing Value Percentage:")
print((df.isnull().mean() * 100).round(2))

print("\n========== DUPLICATE RECORDS ==========")

print("Total Duplicates:", df.duplicated().sum())

print("\n========== NUMERICAL SUMMARY ==========")

print(df[["Quantity", "Price"]].describe())

print("\n========== BUSINESS DATA CHECKS ==========")

print("Negative Quantity Records:", (df["Quantity"] < 0).sum())

print("Zero Quantity Records:", (df["Quantity"] == 0).sum())

print("Zero Price Records:", (df["Price"] == 0).sum())

print("Negative Price Records:", (df["Price"] < 0).sum())

print("\n========== CUSTOMER ANALYSIS ==========")

print("Unique Customers:", df["Customer ID"].nunique())

print("Missing Customer IDs:", df["Customer ID"].isnull().sum())

print("\n========== PRODUCT ANALYSIS ==========")

print("Unique Products:", df["StockCode"].nunique())

print("Missing Product Descriptions:", df["Description"].isnull().sum())

print("\n========== COUNTRY ANALYSIS ==========")

print("Unique Countries:", df["Country"].nunique())

print("\nTop 10 Countries by Transaction Rows:")

print(df["Country"].value_counts().head(10))

print("\n========== DATE RANGE ==========")

print("Start Date:", df["InvoiceDate"].min())

print("End Date:", df["InvoiceDate"].max())

print("\nDataset profiling completed successfully!")
