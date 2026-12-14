
import pandas as pd
import numpy as np
from pathlib import Path
from statsmodels.tsa.holtwinters import SimpleExpSmoothing

print("Running exponential smoothing forecasting...")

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

    train_values = product_train[
        "Monthly_Units_Sold"
    ].astype(float).values

    # Fit Simple Exponential Smoothing
    model = SimpleExpSmoothing(
        train_values,
        initialization_method="estimated"
    )

    fitted_model = model.fit(
        optimized=True
    )

    # Forecast six future months
    predictions = fitted_model.forecast(
        len(product_test)
    )

    product_test = product_test.copy()

    product_test["Predicted_Demand"] = predictions

    results.append(product_test)

forecast = pd.concat(results, ignore_index=True)

# Calculate pooled evaluation metrics
actual = forecast["Monthly_Units_Sold"]

predicted = forecast["Predicted_Demand"]

error = actual - predicted

mae = error.abs().mean()

rmse = np.sqrt((error ** 2).mean())

mape = (
    error.abs()
    / actual.replace(0, np.nan)
).mean() * 100

print("\n========== EXPONENTIAL SMOOTHING RESULTS ==========")

print(f"MAE:  {mae:.2f}")
print(f"RMSE: {rmse:.2f}")
print(f"MAPE: {mape:.2f}%")

print("\nProduct-level results:")

for product, group in forecast.groupby("StockCode"):

    actual = group["Monthly_Units_Sold"]
    predicted = group["Predicted_Demand"]

    error = actual - predicted

    print(f"\nProduct: {product}")
    print(f"MAE: {error.abs().mean():.2f}")
    print(f"RMSE: {np.sqrt((error ** 2).mean()):.2f}")

    product_mape = (
        error.abs()
        / actual.replace(0, np.nan)
    ).mean() * 100

    print(f"MAPE: {product_mape:.2f}%")

output_file = base / "exponential_smoothing_results.csv"

forecast.to_csv(
    output_file,
    index=False
)

print("\nExponential smoothing completed!")
print("Saved:", output_file)
