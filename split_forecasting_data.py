
import pandas as pd
from pathlib import Path

print("Creating chronological train/test split...")

base = Path("data/processed/forecasting")

df = pd.read_csv(
    base / "sample_forecasting_dataset.csv",
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

# Only use observed sales records
df = df[df["Sales_Observed"] == 1].copy()

train_parts = []
test_parts = []

for product, group in df.groupby("StockCode"):

    group = group.sort_values("Month").copy()

    if len(group) != 24:
        print(f"Skipping {product}: expected 24 observations.")
        continue

    train = group.iloc[:18].copy()
    test = group.iloc[18:].copy()

    train["Dataset"] = "Train"
    test["Dataset"] = "Test"

    train_parts.append(train)
    test_parts.append(test)

train_df = pd.concat(train_parts, ignore_index=True)
test_df = pd.concat(test_parts, ignore_index=True)

train_df.to_csv(
    base / "train_data.csv",
    index=False
)

test_df.to_csv(
    base / "test_data.csv",
    index=False
)

print("\n========== TRAIN/TEST SUMMARY ==========")

print("Training records:", len(train_df))
print("Testing records:", len(test_df))

print("\nTraining period:")
print(train_df["Month"].min(), "to", train_df["Month"].max())

print("\nTesting period:")
print(test_df["Month"].min(), "to", test_df["Month"].max())

print("\nProducts in training:", train_df["StockCode"].nunique())
print("Products in testing:", test_df["StockCode"].nunique())

print("\nTrain/test split completed!")
