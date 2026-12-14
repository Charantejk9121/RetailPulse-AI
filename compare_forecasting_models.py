
import pandas as pd
import numpy as np
from pathlib import Path

print("Building updated forecasting comparison...")

base = Path("data/processed/forecasting")

model_files = {
    "Naive": "baseline_forecast_results.csv",
    "Moving Average": "moving_average_results.csv",
    "Seasonal Naive": "seasonal_naive_results.csv",
    "Exponential Smoothing": "exponential_smoothing_results.csv",
    "Holt Trend": "holt_trend_results.csv",
    "Holt Damped": "holt_damped_results.csv"
}

overall_results = []
product_results = []

for model_name, filename in model_files.items():

    df = pd.read_csv(
        base / filename,
        dtype={"StockCode": str}
    )

    actual = df["Monthly_Units_Sold"]
    predicted = df["Predicted_Demand"]

    error = actual - predicted

    # Pooled metrics across all test observations
    mae = error.abs().mean()
    rmse = np.sqrt((error ** 2).mean())

    mape = (
        error.abs() / actual.replace(0, np.nan)
    ).mean() * 100

    overall_results.append({
        "Model": model_name,
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape
    })

    # Product-level metrics
    for product, group in df.groupby("StockCode"):

        product_error = (
            group["Monthly_Units_Sold"]
            - group["Predicted_Demand"]
        )

        product_actual = group["Monthly_Units_Sold"]

        product_mape = (
            product_error.abs()
            / product_actual.replace(0, np.nan)
        ).mean() * 100

        product_results.append({
            "Model": model_name,
            "StockCode": product,
            "MAE": product_error.abs().mean(),
            "RMSE": np.sqrt(
                (product_error ** 2).mean()
            ),
            "MAPE": product_mape
        })

overall = pd.DataFrame(overall_results)
products = pd.DataFrame(product_results)

overall = overall.sort_values("MAE")

overall.to_csv(
    base / "overall_model_comparison.csv",
    index=False
)

products.to_csv(
    base / "product_model_comparison.csv",
    index=False
)

print("\n========== OVERALL MODEL RANKING ==========")
print(overall.round(2).to_string(index=False))

print("\n========== PRODUCT-LEVEL COMPARISON ==========")
print(
    products.sort_values(
        ["StockCode", "MAE"]
    ).round(2).to_string(index=False)
)

print("\nBest overall model:", overall.iloc[0]["Model"])

print("\nComparison reports saved successfully!")
