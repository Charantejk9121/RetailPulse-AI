
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.metrics import mean_absolute_error, mean_squared_error
from statsmodels.tsa.holtwinters import SimpleExpSmoothing, Holt

# ============================================================
# 1. CONFIGURATION
# ============================================================

print("Starting rolling-origin validation...")

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data" / "processed" / "forecasting"

INPUT_FILE = DATA_DIR / "sample_forecasting_dataset.csv"

FORECAST_HORIZON = 3
VALIDATION_WINDOWS = 3
INITIAL_TRAIN_MONTHS = 15

# ============================================================
# 2. LOAD DATA
# ============================================================

data = pd.read_csv(
    INPUT_FILE,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

data = data.sort_values(
    ["StockCode", "Month"]
)

print("\nDataset loaded successfully!")
print("Products:", data["StockCode"].nunique())
print("Total records:", len(data))

# ============================================================
# 3. INITIALIZE RESULT STORAGE
# ============================================================

results = []
prediction_records = []

# ============================================================
# 4. ROLLING-ORIGIN VALIDATION
# ============================================================

for product in data["StockCode"].unique():

    product_data = data[
        data["StockCode"] == product
    ].sort_values("Month")

    values = product_data[
        "Monthly_Units_Sold"
    ].to_numpy(dtype=float)

    months = product_data["Month"].to_numpy()

    print(f"\nProduct: {product}")

    for window in range(VALIDATION_WINDOWS):

        train_end = (
            INITIAL_TRAIN_MONTHS
            + window * FORECAST_HORIZON
        )

        train_values = values[:train_end]

        test_values = values[
            train_end:train_end + FORECAST_HORIZON
        ]

        test_months = months[
            train_end:train_end + FORECAST_HORIZON
        ]

        if len(test_values) != FORECAST_HORIZON:
            continue

        # ----------------------------------------------------
        # MODEL 1: NAIVE
        # ----------------------------------------------------

        naive_predictions = np.repeat(
            train_values[-1],
            FORECAST_HORIZON
        )

        # ----------------------------------------------------
        # MODEL 2: SIMPLE EXPONENTIAL SMOOTHING
        # ----------------------------------------------------

        ses_model = SimpleExpSmoothing(
            train_values,
            initialization_method="estimated"
        )

        ses_fit = ses_model.fit(
            optimized=True
        )

        ses_predictions = np.asarray(
            ses_fit.forecast(FORECAST_HORIZON)
        )

        # ----------------------------------------------------
        # MODEL 3: HOLT LINEAR TREND
        # ----------------------------------------------------

        holt_model = Holt(
            train_values,
            initialization_method="estimated"
        )

        holt_fit = holt_model.fit(
            optimized=True
        )

        holt_predictions = np.asarray(
            holt_fit.forecast(FORECAST_HORIZON)
        )

        # ----------------------------------------------------
        # 5. COLLECT MODEL PREDICTIONS
        # ----------------------------------------------------

        model_predictions = {
            "Naive": naive_predictions,
            "Exponential Smoothing": ses_predictions,
            "Holt Trend": holt_predictions
        }

        for model_name, predictions in model_predictions.items():

            # Window-level metrics
            mae = mean_absolute_error(
                test_values,
                predictions
            )

            rmse = np.sqrt(
                mean_squared_error(
                    test_values,
                    predictions
                )
            )

            mape = np.mean(
                np.abs(
                    (test_values - predictions) / test_values
                )
            ) * 100

            results.append({
                "StockCode": product,
                "Window": window + 1,
                "Train_Months": train_end,
                "Test_Start": pd.Timestamp(test_months[0]),
                "Test_End": pd.Timestamp(test_months[-1]),
                "Model": model_name,
                "MAE": mae,
                "RMSE": rmse,
                "MAPE": mape
            })

            # Save every individual forecast
            for i in range(FORECAST_HORIZON):

                prediction_records.append({
                    "StockCode": product,
                    "Window": window + 1,
                    "Month": pd.Timestamp(test_months[i]),
                    "Model": model_name,
                    "Actual": test_values[i],
                    "Predicted": predictions[i]
                })

            print(
                f"Window {window + 1} | "
                f"{model_name} | "
                f"MAE: {mae:.2f} | "
                f"RMSE: {rmse:.2f} | "
                f"MAPE: {mape:.2f}%"
            )

# ============================================================
# 6. SAVE WINDOW-LEVEL RESULTS
# ============================================================

results_df = pd.DataFrame(results)

results_df.to_csv(
    DATA_DIR / "rolling_validation_results.csv",
    index=False
)

# ============================================================
# 7. SAVE INDIVIDUAL PREDICTIONS
# ============================================================

predictions_df = pd.DataFrame(
    prediction_records
)

predictions_df.to_csv(
    DATA_DIR / "rolling_forecast_predictions.csv",
    index=False
)

# ============================================================
# 8. WINDOW-LEVEL SUMMARY
# ============================================================

print("\n========== ROLLING VALIDATION SUMMARY ==========")

summary = (
    results_df
    .groupby("Model")
    .agg(
        Average_MAE=("MAE", "mean"),
        Average_RMSE=("RMSE", "mean"),
        Average_MAPE=("MAPE", "mean")
    )
    .sort_values("Average_MAE")
)

print(summary.round(2))

# ============================================================
# 9. PRODUCT-LEVEL SUMMARY
# ============================================================

print("\n========== PRODUCT-LEVEL SUMMARY ==========")

product_summary = (
    results_df
    .groupby(["StockCode", "Model"])
    .agg(
        Average_MAE=("MAE", "mean"),
        Average_RMSE=("RMSE", "mean"),
        Average_MAPE=("MAPE", "mean")
    )
    .reset_index()
    .sort_values(
        ["StockCode", "Average_MAE"]
    )
)

print(
    product_summary.round(2).to_string(index=False)
)

product_summary.to_csv(
    DATA_DIR / "rolling_product_model_comparison.csv",
    index=False
)

# ============================================================
# 10. POOLED VALIDATION METRICS
# ============================================================

print("\n========== POOLED VALIDATION METRICS ==========")

pooled_results = []

for model_name, group in predictions_df.groupby("Model"):

    actual = group["Actual"].to_numpy(dtype=float)

    predicted = group["Predicted"].to_numpy(dtype=float)

    pooled_mae = mean_absolute_error(
        actual,
        predicted
    )

    pooled_rmse = np.sqrt(
        mean_squared_error(
            actual,
            predicted
        )
    )

    pooled_mape = np.mean(
        np.abs(
            (actual - predicted) / actual
        )
    ) * 100

    pooled_results.append({
        "Model": model_name,
        "Forecast_Count": len(group),
        "MAE": pooled_mae,
        "RMSE": pooled_rmse,
        "MAPE": pooled_mape
    })

pooled_df = (
    pd.DataFrame(pooled_results)
    .sort_values("MAE")
)

print(
    pooled_df.round(2).to_string(index=False)
)

pooled_df.to_csv(
    DATA_DIR / "rolling_pooled_model_comparison.csv",
    index=False
)

# ============================================================
# 11. FINAL SUMMARY
# ============================================================

print("\n========== VALIDATION DATA SUMMARY ==========")

print(
    "Individual forecasts:",
    len(predictions_df)
)

print(
    "Window-level evaluations:",
    len(results_df)
)

print(
    "Products evaluated:",
    predictions_df["StockCode"].nunique()
)

print(
    "Models evaluated:",
    predictions_df["Model"].nunique()
)

print(
    "\nBest model by pooled MAE:",
    pooled_df.iloc[0]["Model"]
)

print("\nRolling-origin validation completed!")

print("\nGenerated files:")
print("1. rolling_validation_results.csv")
print("2. rolling_forecast_predictions.csv")
print("3. rolling_product_model_comparison.csv")
print("4. rolling_pooled_model_comparison.csv")
