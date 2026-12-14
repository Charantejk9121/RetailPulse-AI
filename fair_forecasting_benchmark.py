
import warnings
import numpy as np
import pandas as pd

from pathlib import Path
from statsmodels.tsa.holtwinters import (
    SimpleExpSmoothing,
    Holt,
    ExponentialSmoothing
)
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

warnings.filterwarnings("ignore")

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

OUTPUT_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
)

PREDICTION_FILE = OUTPUT_DIR / "fair_benchmark_predictions.csv"
SUMMARY_FILE = OUTPUT_DIR / "fair_benchmark_summary.csv"
PRODUCT_FILE = OUTPUT_DIR / "fair_benchmark_product_metrics.csv"

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

INITIAL_TRAIN = 15
HORIZON = 3
STEP = 3

ML_FEATURES = [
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

MODEL_NAMES = [
    "Naive",
    "Moving Average",
    "Seasonal Naive",
    "Exponential Smoothing",
    "Holt Trend",
    "Holt Damped",
    "Random Forest",
    "Gradient Boosting"
]

# --------------------------------------------------
# FEATURE CREATION FOR ML
# --------------------------------------------------

def make_features(history, target_month):
    """
    Create predictors using history available before target_month.
    history contains only prior actuals during training,
    and prior predictions during recursive forecasting.
    """

    history = list(history)

    def lag(k):
        if len(history) >= k:
            return history[-k]
        return np.nan

    month_number = target_month.month
    quarter = target_month.quarter

    features = {
        "Lag_1": lag(1),
        "Lag_2": lag(2),
        "Lag_3": lag(3),
        "Lag_6": lag(6),
        "Lag_12": lag(12),
        "Rolling_Mean_3": (
            np.mean(history[-3:])
            if len(history) >= 3 else np.nan
        ),
        "Rolling_Mean_6": (
            np.mean(history[-6:])
            if len(history) >= 6 else np.nan
        ),
        "Month_Number": month_number,
        "Quarter": quarter
    }

    return features


def build_ml_training_data(train_values, train_months):
    rows = []

    for i in range(12, len(train_values)):

        history = train_values[:i]

        features = make_features(
            history,
            train_months[i]
        )

        features["Target"] = train_values[i]

        rows.append(features)

    return pd.DataFrame(rows)


# --------------------------------------------------
# FORECAST FUNCTIONS
# --------------------------------------------------

def forecast_ml(model, train_values, train_months, future_months):

    training = build_ml_training_data(
        train_values,
        train_months
    )

    if len(training) < 3:
        return [float(train_values[-1])] * len(future_months)

    X_train = training[ML_FEATURES]
    y_train = training["Target"]

    model.fit(X_train, y_train)

    history = list(train_values)
    forecasts = []

    for month in future_months:

        feature_row = make_features(
            history,
            month
        )

        X_future = pd.DataFrame(
            [feature_row],
            columns=ML_FEATURES
        )

        prediction = max(
            0.0,
            float(model.predict(X_future)[0])
        )

        forecasts.append(prediction)

        # Recursive forecast: future predicted value
        # becomes history for subsequent horizons.
        history.append(prediction)

    return forecasts


def forecast_model(name, train_values, train_months, future_months):

    horizon = len(future_months)

    if name == "Naive":
        return [float(train_values[-1])] * horizon

    if name == "Moving Average":
        recent = np.mean(train_values[-3:])
        return [float(recent)] * horizon

    if name == "Seasonal Naive":
        forecasts = []

        for step in range(horizon):
            index = len(train_values) + step - 12

            if index >= 0:
                forecasts.append(float(train_values[index]))
            else:
                forecasts.append(float(train_values[-1]))

        return forecasts

    if name == "Exponential Smoothing":
        model = SimpleExpSmoothing(
            train_values,
            initialization_method="estimated"
        ).fit(optimized=True)

        return list(model.forecast(horizon))

    if name == "Holt Trend":
        model = Holt(
            train_values,
            initialization_method="estimated"
        ).fit(optimized=True)

        return list(model.forecast(horizon))

    if name == "Holt Damped":
        model = Holt(
            train_values,
            damped_trend=True,
            initialization_method="estimated"
        ).fit(optimized=True)

        return list(model.forecast(horizon))

    if name == "Random Forest":

        model = RandomForestRegressor(
            n_estimators=100,
            max_depth=3,
            min_samples_leaf=2,
            random_state=42
        )

        return forecast_ml(
            model,
            train_values,
            train_months,
            future_months
        )

    if name == "Gradient Boosting":

        model = GradientBoostingRegressor(
            n_estimators=50,
            max_depth=2,
            learning_rate=0.05,
            loss="squared_error",
            random_state=42
        )

        return forecast_ml(
            model,
            train_values,
            train_months,
            future_months
        )

    raise ValueError(f"Unknown model: {name}")


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading pilot forecasting dataset...")

df = pd.read_csv(
    INPUT_FILE,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

df = df.sort_values(
    ["StockCode", "Month"]
).reset_index(drop=True)

# --------------------------------------------------
# COMMON EXPANDING-WINDOW ORIGINS
# --------------------------------------------------

print("Running common-origin 3-month benchmark...")

prediction_rows = []

for product in sorted(df["StockCode"].unique()):

    product_df = (
        df[df["StockCode"] == product]
        .sort_values("Month")
        .reset_index(drop=True)
    )

    values = product_df["Monthly_Units_Sold"].astype(float).tolist()
    months = product_df["Month"].tolist()

    # Same origins for every model:
    # 15 train -> 3 test
    # 18 train -> 3 test
    # 21 train -> 3 test
    for origin in range(
        INITIAL_TRAIN,
        len(values) - HORIZON + 1,
        STEP
    ):

        train_values = values[:origin]
        train_months = months[:origin]

        actual_values = values[
            origin:origin + HORIZON
        ]

        future_months = months[
            origin:origin + HORIZON
        ]

        for model_name in MODEL_NAMES:

            try:

                predictions = forecast_model(
                    model_name,
                    train_values,
                    train_months,
                    future_months
                )

            except Exception as error:

                print(
                    f"Model failed: {model_name}, "
                    f"product {product}, origin {origin}: {error}"
                )

                continue

            for step in range(HORIZON):

                prediction_rows.append({
                    "StockCode": product,
                    "Origin_Train_Size": origin,
                    "Forecast_Horizon": step + 1,
                    "Month": future_months[step],
                    "Model": model_name,
                    "Actual": actual_values[step],
                    "Predicted": max(
                        0.0,
                        float(predictions[step])
                    )
                })

# --------------------------------------------------
# SAVE PREDICTIONS
# --------------------------------------------------

pred_df = pd.DataFrame(prediction_rows)

pred_df.to_csv(
    PREDICTION_FILE,
    index=False
)

# --------------------------------------------------
# POOLED METRICS
# --------------------------------------------------

def calculate_metrics(group):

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

    mape = np.mean(
        np.abs(
            (actual - predicted)
            / np.maximum(np.abs(actual), 1e-8)
        )
    ) * 100

    bias = np.mean(
        predicted - actual
    )

    return pd.Series({
        "Forecast_Count": len(group),
        "MAE": mae,
        "RMSE": rmse,
        "MAPE": mape,
        "Bias": bias
    })


summary = (
    pred_df.groupby("Model")
    .apply(calculate_metrics)
    .reset_index()
)

summary = summary.sort_values("MAE")

summary.to_csv(
    SUMMARY_FILE,
    index=False
)

# --------------------------------------------------
# PRODUCT-LEVEL METRICS
# --------------------------------------------------

product_summary = (
    pred_df.groupby(
        ["StockCode", "Model"]
    )
    .apply(calculate_metrics)
    .reset_index()
)

product_summary.to_csv(
    PRODUCT_FILE,
    index=False
)

# --------------------------------------------------
# REPORT
# --------------------------------------------------

print("\n========== FAIR BENCHMARK SUMMARY ==========")

print(
    summary.round(2).to_string(index=False)
)

print("\n========== PRODUCT-LEVEL MAE ==========")

print(
    product_summary[
        ["StockCode", "Model", "Forecast_Count", "MAE"]
    ]
    .sort_values(["StockCode", "MAE"])
    .round(2)
    .to_string(index=False)
)

print("\nTotal predictions:", len(pred_df))

print("\nSaved files:")
print(SUMMARY_FILE)
print(PRODUCT_FILE)
print(PREDICTION_FILE)
