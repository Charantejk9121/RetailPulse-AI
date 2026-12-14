
import pandas as pd
import numpy as np
from pathlib import Path

print("Running naive baseline forecasting...")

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
    ].sort_values("Month")

    product_test = test[
        test["StockCode"] == product
    ].sort_values("Month")

    # Last training month's demand
    last_train_demand = product_train[
        "Monthly_Units_Sold"
    ].iloc[-1]

    # Naive forecast: same prediction for all six test months
    product_test = product_test.copy()

    product_test["Predicted_Demand"] = last_train_demand

    results.append(product_test)

forecast = pd.concat(results, ignore_index=True)

# Evaluation metrics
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

print("\n========== BASELINE RESULTS ==========")

print(f"MAE:  {mae:.2f}")
print(f"RMSE: {rmse:.2f}")
print(f"MAPE: {mape:.2f}%")

print("\nProduct-level results:")

for product, group in forecast.groupby("StockCode"):

    product_mae = group["Absolute_Error"].mean()

    product_rmse = np.sqrt(
        group["Squared_Error"].mean()
    )

    product_mape = group[
        "Absolute_Percentage_Error"
    ].mean()

    print(f"\nProduct: {product}")
    print(f"MAE: {product_mae:.2f}")
    print(f"RMSE: {product_rmse:.2f}")
    print(f"MAPE: {product_mape:.2f}%")

# Save predictions
output_file = base / "baseline_forecast_results.csv"

forecast.to_csv(output_file, index=False)

print("\nBaseline forecasting completed!")
print("Saved:", output_file)
