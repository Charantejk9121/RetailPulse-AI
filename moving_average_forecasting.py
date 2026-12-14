
import pandas as pd
import numpy as np
from pathlib import Path

print("Running moving average forecasting...")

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

    # Start with training observations only
    history = product_train[
        "Monthly_Units_Sold"
    ].astype(float).tolist()

    predictions = []

    for actual_demand in product_test[
        "Monthly_Units_Sold"
    ]:

        # Average of the previous three values
        prediction = np.mean(history[-3:])

        predictions.append(prediction)

        # Use prediction, not actual test demand,
        # to forecast the next month
        history.append(prediction)

    product_test = product_test.copy()

    product_test["Predicted_Demand"] = predictions

    results.append(product_test)

forecast = pd.concat(results, ignore_index=True)

# Calculate errors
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

print("\n========== MOVING AVERAGE RESULTS ==========")

print(f"MAE:  {mae:.2f}")
print(f"RMSE: {rmse:.2f}")
print(f"MAPE: {mape:.2f}%")

print("\nProduct-level results:")

for product, group in forecast.groupby("StockCode"):

    print(f"\nProduct: {product}")

    print(
        f"MAE: {group['Absolute_Error'].mean():.2f}"
    )

    print(
        f"RMSE: {np.sqrt(group['Squared_Error'].mean()):.2f}"
    )

    print(
        f"MAPE: {group['Absolute_Percentage_Error'].mean():.2f}%"
    )

output_file = base / "moving_average_results.csv"

forecast.to_csv(output_file, index=False)

print("\nMoving average forecasting completed!")
print("Saved:", output_file)
