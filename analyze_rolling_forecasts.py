
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error

print("Analyzing rolling forecast predictions...")

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data" / "processed" / "forecasting"

data = pd.read_csv(
    DATA_DIR / "rolling_forecast_predictions.csv",
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

# ============================================================
# 1. OVERALL MODEL PERFORMANCE
# ============================================================

print("\n========== OVERALL MODEL PERFORMANCE ==========")

for model, group in data.groupby("Model"):

    actual = group["Actual"].to_numpy()
    predicted = group["Predicted"].to_numpy()

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    bias = np.mean(predicted - actual)

    print(f"\nModel: {model}")
    print(f"MAE: {mae:.2f}")
    print(f"RMSE: {rmse:.2f}")
    print(f"Average Forecast Bias: {bias:.2f}")

# ============================================================
# 2. PRODUCT-WISE PERFORMANCE
# ============================================================

print("\n========== PRODUCT-WISE PERFORMANCE ==========")

for product in sorted(data["StockCode"].unique()):

    product_data = data[
        data["StockCode"] == product
    ]

    print(f"\nProduct: {product}")

    for model, group in product_data.groupby("Model"):

        actual = group["Actual"].to_numpy()
        predicted = group["Predicted"].to_numpy()

        mae = mean_absolute_error(
            actual,
            predicted
        )

        rmse = np.sqrt(
            mean_squared_error(
                actual,
                predicted
            )
        )

        bias = np.mean(predicted - actual)

        print(
            f"{model}: "
            f"MAE={mae:.2f}, "
            f"RMSE={rmse:.2f}, "
            f"Bias={bias:.2f}"
        )

# ============================================================
# 3. LARGEST FORECAST ERRORS
# ============================================================

print("\n========== LARGEST FORECAST ERRORS ==========")

data["Forecast_Error"] = (
    data["Predicted"] - data["Actual"]
)

data["Absolute_Error"] = (
    data["Forecast_Error"].abs()
)

largest_errors = data.nlargest(
    10,
    "Absolute_Error"
)

print(
    largest_errors[
        [
            "StockCode",
            "Month",
            "Model",
            "Actual",
            "Predicted",
            "Forecast_Error"
        ]
    ].round(2).to_string(index=False)
)

# ============================================================
# 4. OVERALL OVER/UNDER PREDICTION
# ============================================================

print("\n========== FORECAST DIRECTION ANALYSIS ==========")

for model, group in data.groupby("Model"):

    over = (
        group["Forecast_Error"] > 0
    ).sum()

    under = (
        group["Forecast_Error"] < 0
    ).sum()

    exact = (
        group["Forecast_Error"] == 0
    ).sum()

    print(f"\n{model}")
    print("Overpredictions:", over)
    print("Underpredictions:", under)
    print("Exact predictions:", exact)

# ============================================================
# 5. MONTH-WISE COMPARISON
# ============================================================

print("\n========== MONTH-WISE FORECAST COMPARISON ==========")

for product in sorted(data["StockCode"].unique()):

    product_data = data[
        data["StockCode"] == product
    ]

    actual = (
        product_data[
            ["Month", "Actual"]
        ]
        .drop_duplicates()
        .sort_values("Month")
    )

    print(f"\nProduct: {product}")

    for _, row in actual.iterrows():

        month_data = product_data[
            product_data["Month"] == row["Month"]
        ]

        print(
            f"\n{row['Month'].strftime('%b %Y')} | "
            f"Actual: {row['Actual']:.0f}"
        )

        for _, prediction in month_data.iterrows():

            print(
                f"  {prediction['Model']}: "
                f"{prediction['Predicted']:.2f}"
            )

print("\nForecast analysis completed!")
