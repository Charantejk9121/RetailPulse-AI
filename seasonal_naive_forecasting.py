
import pandas as pd
import numpy as np
from pathlib import Path

print("Running seasonal naive forecasting...")

base = Path("data/processed/forecasting")

train = pd.read_csv(
    base / "train_data.csv",
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

test = pd.read_csv(
    base / "test_data.csv",
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

results = []

for product in train["StockCode"].unique():

    product_train = train[
        train["StockCode"] == product
    ].copy()

    product_test = test[
        test["StockCode"] == product
    ].copy()

    # Create a lookup of historical monthly demand
    historical_demand = dict(
        zip(
            product_train["Month"],
            product_train["Monthly_Units_Sold"]
        )
    )

    predictions = []

    for month in product_test["Month"]:

        # Look up the same month from the previous year
        previous_year_month = (
            month - pd.DateOffset(years=1)
        )

        prediction = historical_demand.get(
            previous_year_month,
            np.nan
        )

        predictions.append(prediction)

    product_test["Predicted_Demand"] = predictions

    results.append(product_test)

forecast = pd.concat(results, ignore_index=True)

if forecast["Predicted_Demand"].isna().any():
    raise ValueError("Missing seasonal predictions detected.")

# Calculate evaluation metrics
forecast["Error"] = (
    forecast["Monthly_Units_Sold"]
    - forecast["Predicted_Demand"]
)

forecast["Absolute_Error"] = forecast["Error"].abs()

forecast["Squared_Error"] = forecast["Error"] ** 2

forecast["Absolute_Percentage_Error"] = (
    forecast["Absolute_Error"]
    / forecast["Monthly_Units_Sold"].replace(0, np.nan)
) * 100

mae = forecast["Absolute_Error"].mean()

rmse = np.sqrt(forecast["Squared_Error"].mean())

mape = forecast["Absolute_Percentage_Error"].mean()

print("\n========== SEASONAL NAIVE RESULTS ==========")

print(f"MAE:  {mae:.2f}")
print(f"RMSE: {rmse:.2f}")
print(f"MAPE: {mape:.2f}%")

print("\nProduct-level results:")

for product, group in forecast.groupby("StockCode"):

    print(f"\nProduct: {product}")
    print(f"MAE: {group['Absolute_Error'].mean():.2f}")

    print(
        f"RMSE: {np.sqrt(group['Squared_Error'].mean()):.2f}"
    )

    print(
        f"MAPE: {group['Absolute_Percentage_Error'].mean():.2f}%"
    )

output_file = base / "seasonal_naive_results.csv"

forecast.to_csv(output_file, index=False)

print("\nSeasonal naive forecasting completed!")
print("Saved:", output_file)
