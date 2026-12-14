
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
    / "sample_forecasting_dataset.csv"
)

OUTPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
    / "ml_forecasting_features.csv"
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading forecasting dataset...")

df = pd.read_csv(
    INPUT_FILE,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

df = df.sort_values(
    ["StockCode", "Month"]
).reset_index(drop=True)

# --------------------------------------------------
# LAG FEATURES
# --------------------------------------------------

print("Creating historical lag features...")

for lag in [1, 2, 3, 6, 12]:

    df[f"Lag_{lag}"] = (
        df.groupby("StockCode")["Monthly_Units_Sold"]
        .shift(lag)
    )

# --------------------------------------------------
# ROLLING FEATURES
# --------------------------------------------------

print("Creating rolling average features...")

for window in [3, 6]:

    df[f"Rolling_Mean_{window}"] = (
        df.groupby("StockCode")["Monthly_Units_Sold"]
        .transform(
            lambda series:
                series.shift(1)
                .rolling(window=window, min_periods=window)
                .mean()
        )
    )

# --------------------------------------------------
# CALENDAR FEATURES
# --------------------------------------------------

df["Month_Number"] = df["Month"].dt.month

df["Quarter"] = df["Month"].dt.quarter

# --------------------------------------------------
# TARGET
# --------------------------------------------------

df["Target"] = df["Monthly_Units_Sold"]

# --------------------------------------------------
# REMOVE ROWS WITHOUT SUFFICIENT HISTORY
# --------------------------------------------------

feature_columns = [
    "Lag_1",
    "Lag_2",
    "Lag_3",
    "Lag_6",
    "Lag_12",
    "Rolling_Mean_3",
    "Rolling_Mean_6",
    "Month_Number",
    "Quarter"
]

df_ml = df.dropna(
    subset=feature_columns
).copy()

# --------------------------------------------------
# SAVE
# --------------------------------------------------

df_ml.to_csv(
    OUTPUT_FILE,
    index=False
)

# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\n========== ML FEATURE DATASET SUMMARY ==========")

print("Original records:", len(df))
print("Usable ML records:", len(df_ml))
print("Products:", df_ml["StockCode"].nunique())

print("\nFeature columns:")
print(feature_columns)

print("\nRecords per product:")
print(
    df_ml.groupby("StockCode").size()
)

print("\nMissing values in features:")
print(
    df_ml[feature_columns].isnull().sum()
)

print("\nSample:")
print(
    df_ml[
        ["StockCode", "Month"]
        + feature_columns
        + ["Target"]
    ].head(10).to_string(index=False)
)

print("\nSaved to:")
print(OUTPUT_FILE)
