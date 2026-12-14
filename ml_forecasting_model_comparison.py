
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
    / "ml_forecasting_features.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
)

RESULT_FILE = OUTPUT_DIR / "ml_model_comparison.csv"
PREDICTION_FILE = OUTPUT_DIR / "ml_forecast_predictions.csv"

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading ML forecasting features...")

df = pd.read_csv(
    INPUT_FILE,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

df = df.sort_values(
    ["StockCode", "Month"]
).reset_index(drop=True)

FEATURES = [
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

TARGET = "Target"

# --------------------------------------------------
# EXPANDING-WINDOW VALIDATION
# --------------------------------------------------

print("Running chronological validation...")

all_predictions = []

products = df["StockCode"].unique()

for product in products:

    product_df = (
        df[df["StockCode"] == product]
        .sort_values("Month")
        .reset_index(drop=True)
    )

    # 12 usable observations per product.
    # First 8 train, next 2 validate; expand by 2 each fold.
    initial_train_size = 8
    validation_size = 2

    for start in range(
        initial_train_size,
        len(product_df),
        validation_size
    ):

        train_df = product_df.iloc[:start]

        test_df = product_df.iloc[
            start:start + validation_size
        ]

        if len(test_df) == 0:
            continue

        X_train = train_df[FEATURES]
        y_train = train_df[TARGET]

        X_test = test_df[FEATURES]
        y_test = test_df[TARGET]

        models = {
            "Random Forest": RandomForestRegressor(
                n_estimators=100,
                max_depth=3,
                min_samples_leaf=2,
                random_state=42
            ),

            "Gradient Boosting": GradientBoostingRegressor(
                n_estimators=50,
                max_depth=2,
                learning_rate=0.05,
                loss="squared_error",
                random_state=42
            )
        }

        for model_name, model in models.items():

            model.fit(X_train, y_train)

            predictions = model.predict(X_test)

            for i, (_, row) in enumerate(test_df.iterrows()):

                all_predictions.append({
                    "StockCode": product,
                    "Month": row["Month"],
                    "Model": model_name,
                    "Actual": row[TARGET],
                    "Predicted": max(0, predictions[i]),
                    "Train_Size": len(train_df)
                })

        # Naive baseline: predict from prior month's actual sales
        naive_predictions = test_df["Lag_1"].values

        for i, (_, row) in enumerate(test_df.iterrows()):

            all_predictions.append({
                "StockCode": product,
                "Month": row["Month"],
                "Model": "Naive",
                "Actual": row[TARGET],
                "Predicted": max(0, naive_predictions[i]),
                "Train_Size": len(train_df)
            })

# --------------------------------------------------
# PREDICTION DATAFRAME
# --------------------------------------------------

pred_df = pd.DataFrame(all_predictions)

pred_df.to_csv(
    PREDICTION_FILE,
    index=False
)

# --------------------------------------------------
# METRICS
# --------------------------------------------------

results = []

for model_name, group in pred_df.groupby("Model"):

    actual = group["Actual"]
    predicted = group["Predicted"]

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

    mape = (
        np.abs(
            (actual - predicted) / actual
        ).mean()
        * 100
    )

    bias = (
        predicted - actual
    ).mean()

    results.append({
        "Model": model_name,
        "Forecast_Count": len(group),
        "MAE": round(mae, 2),
        "RMSE": round(rmse, 2),
        "MAPE": round(mape, 2),
        "Bias": round(bias, 2)
    })

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    "MAE"
)

results_df.to_csv(
    RESULT_FILE,
    index=False
)

# --------------------------------------------------
# DISPLAY
# --------------------------------------------------

print("\n========== ML MODEL COMPARISON ==========")

print(
    results_df.to_string(index=False)
)

print("\n========== PRODUCT-LEVEL MAE ==========")

product_metrics = (
    pred_df.groupby(
        ["StockCode", "Model"]
    )
    .apply(
        lambda group: mean_absolute_error(
            group["Actual"],
            group["Predicted"]
        ),
        include_groups=False
    )
    .reset_index(name="MAE")
)

print(
    product_metrics.to_string(index=False)
)

print("\nSaved comparison:")
print(RESULT_FILE)

print("\nSaved predictions:")
print(PREDICTION_FILE)
