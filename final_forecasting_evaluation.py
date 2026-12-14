
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
)

OUTPUT_FILE = FORECAST_DIR / "final_forecasting_evaluation.csv"

# --------------------------------------------------
# LOAD RESULTS
# --------------------------------------------------

print("Loading forecasting evaluation results...")

# Single chronological holdout results
holdout_files = {
    "Naive": "baseline_forecast_results.csv",
    "Moving Average": "moving_average_results.csv",
    "Seasonal Naive": "seasonal_naive_results.csv",
    "Exponential Smoothing": "exponential_smoothing_results.csv",
    "Holt Trend": "holt_trend_results.csv",
    "Holt Damped": "holt_damped_results.csv",
}

holdout_results = []

for model_name, filename in holdout_files.items():

    file_path = FORECAST_DIR / filename

    if not file_path.exists():
        print("Skipping missing file:", filename)
        continue

    df = pd.read_csv(file_path)

    # Overall row is identified by Overall or pooled naming.
    overall = df[
        df.astype(str).apply(
            lambda row: row.str.contains(
                "overall|pooled",
                case=False,
                regex=True
            ).any(),
            axis=1
        )
    ]

    if len(overall) == 0:
        # These result files may contain only product rows.
        # Calculate pooled metrics from product-level actual/predictions
        # only if prediction-level data is available elsewhere.
        print(
            "No explicit pooled row found in:",
            filename
        )
        continue

    row = overall.iloc[0]

    holdout_results.append({
        "Model": model_name,
        "Validation": "Single 6-month holdout",
        "MAE": row["MAE"],
        "RMSE": row["RMSE"],
        "MAPE": row["MAPE"]
    })

holdout_df = pd.DataFrame(holdout_results)

# --------------------------------------------------
# ROLLING VALIDATION
# --------------------------------------------------

rolling_file = (
    FORECAST_DIR
    / "rolling_pooled_model_comparison.csv"
)

rolling_results = []

if rolling_file.exists():

    rolling_df = pd.read_csv(rolling_file)

    for _, row in rolling_df.iterrows():

        rolling_results.append({
            "Model": row["Model"],
            "Validation": "Expanding 3-month rolling-origin",
            "MAE": row["MAE"],
            "RMSE": row["RMSE"],
            "MAPE": row["MAPE"]
        })

rolling_results_df = pd.DataFrame(
    rolling_results
)

# --------------------------------------------------
# ML VALIDATION
# --------------------------------------------------

ml_file = FORECAST_DIR / "ml_model_comparison.csv"

ml_results = []

if ml_file.exists():

    ml_df = pd.read_csv(ml_file)

    for _, row in ml_df.iterrows():

        ml_results.append({
            "Model": row["Model"],
            "Validation": "Expanding rolling 1-step ML validation",
            "MAE": row["MAE"],
            "RMSE": row["RMSE"],
            "MAPE": row["MAPE"]
        })

ml_results_df = pd.DataFrame(
    ml_results
)

# --------------------------------------------------
# COMBINE WITHOUT MIXING VALIDATION METHODS
# --------------------------------------------------

all_results = pd.concat(
    [
        holdout_df,
        rolling_results_df,
        ml_results_df
    ],
    ignore_index=True
)

if all_results.empty:

    print(
        "No evaluation rows found. "
        "Check the source CSV column names."
    )

else:

    all_results["MAE"] = pd.to_numeric(
        all_results["MAE"],
        errors="coerce"
    )

    all_results["RMSE"] = pd.to_numeric(
        all_results["RMSE"],
        errors="coerce"
    )

    all_results["MAPE"] = pd.to_numeric(
        all_results["MAPE"],
        errors="coerce"
    )

    all_results = all_results.dropna(
        subset=["MAE", "RMSE", "MAPE"]
    )

    all_results.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print(
        "\n========== CONSOLIDATED EVALUATION =========="
    )

    print(
        all_results.sort_values(
            ["Validation", "MAE"]
        ).to_string(index=False)
    )

    print("\nSaved report:")
    print(OUTPUT_FILE)
