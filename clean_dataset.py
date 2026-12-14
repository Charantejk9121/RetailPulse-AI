
import pandas as pd
import os

# ==========================================
# 1. LOAD ORIGINAL DATA
# ==========================================

file_path = "data/raw/online_retail_II.xlsx"

print("Loading original retail dataset...")

df1 = pd.read_excel(
    file_path,
    sheet_name="Year 2009-2010"
)

df2 = pd.read_excel(
    file_path,
    sheet_name="Year 2010-2011"
)

df = pd.concat([df1, df2], ignore_index=True)

original_rows = len(df)

print("Original records:", original_rows)

# ==========================================
# 2. STANDARDIZE DATA TYPES
# ==========================================

df["Invoice"] = df["Invoice"].astype(str)
df["StockCode"] = df["StockCode"].astype(str)
df["Country"] = df["Country"].astype(str)

# ==========================================
# 3. CREATE BUSINESS FLAGS
# ==========================================

df["IsCancellation"] = df["Invoice"].str.startswith("C")

df["IsDuplicate"] = df.duplicated(keep="first")

df["HasNegativeQuantity"] = df["Quantity"] < 0

df["HasInvalidPrice"] = df["Price"] <= 0

df["HasMissingCustomer"] = df["Customer ID"].isnull()

df["HasMissingDescription"] = df["Description"].isnull()

# Calculate transaction revenue
df["Revenue"] = df["Quantity"] * df["Price"]

# ==========================================
# 4. IDENTIFY EXCLUDED RECORDS
# ==========================================

conditions = [
    df["IsDuplicate"],
    df["IsCancellation"],
    df["HasNegativeQuantity"],
    df["HasInvalidPrice"]
]

reasons = [
    "Exact duplicate",
    "Cancellation invoice",
    "Negative quantity",
    "Zero or negative price"
]

df["ExclusionReason"] = ""

for condition, reason in zip(conditions, reasons):

    df.loc[
        condition,
        "ExclusionReason"
    ] = df.loc[
        condition,
        "ExclusionReason"
    ].apply(
        lambda x: x + "; " + reason if x else reason
    )

# ==========================================
# 5. SPLIT CLEAN AND EXCLUDED DATA
# ==========================================

exclude_mask = (
    df["IsDuplicate"]
    | df["IsCancellation"]
    | df["HasNegativeQuantity"]
    | df["HasInvalidPrice"]
)

clean_sales = df[~exclude_mask].copy()

excluded_records = df[exclude_mask].copy()

# ==========================================
# 6. CREATE OUTPUT FOLDER
# ==========================================

os.makedirs("data/processed", exist_ok=True)

# ==========================================
# 7. SAVE OUTPUT FILES
# ==========================================

clean_sales.to_csv(
    "data/processed/clean_sales.csv",
    index=False
)

excluded_records.to_csv(
    "data/processed/excluded_records.csv",
    index=False
)

df.to_csv(
    "data/processed/transactions_audited.csv",
    index=False
)

# ==========================================
# 8. GENERATE DATA QUALITY REPORT
# ==========================================

summary = {
    "Metric": [
        "Original records",
        "Exact duplicate rows removed",
        "Cancellation records",
        "Negative quantity records",
        "Zero or negative price records",
        "Total excluded records",
        "Final clean sales records",
        "Missing customer IDs in clean data",
        "Missing descriptions in clean data"
    ],

    "Count": [
        original_rows,
        int(df["IsDuplicate"].sum()),
        int(df["IsCancellation"].sum()),
        int(df["HasNegativeQuantity"].sum()),
        int(df["HasInvalidPrice"].sum()),
        len(excluded_records),
        len(clean_sales),
        int(clean_sales["Customer ID"].isnull().sum()),
        int(clean_sales["Description"].isnull().sum())
    ]
}

report = pd.DataFrame(summary)

report.to_csv(
    "data/processed/data_quality_report.csv",
    index=False
)

# ==========================================
# 9. FINAL RESULTS
# ==========================================

print("\n========== CLEANING RESULTS ==========")

print(report.to_string(index=False))

print("\n========== FINAL VALIDATION ==========")

print("Remaining duplicates:", clean_sales.duplicated().sum())

print("Remaining cancellation invoices:",
      clean_sales["IsCancellation"].sum())

print("Remaining negative quantities:",
      (clean_sales["Quantity"] < 0).sum())

print("Remaining non-positive prices:",
      (clean_sales["Price"] <= 0).sum())

print("\nClean dataset shape:", clean_sales.shape)

print("\nDataset cleaning completed successfully!")

print("\nGenerated files:")
print("1. clean_sales.csv")
print("2. excluded_records.csv")
print("3. transactions_audited.csv")
print("4. data_quality_report.csv")
