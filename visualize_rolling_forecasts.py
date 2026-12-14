
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

# ============================================================
# 1. CONFIGURATION
# ============================================================

print("Generating rolling forecast visualizations...")

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data" / "processed" / "forecasting"

OUTPUT_DIR = (
    BASE_DIR
    / "reports"
    / "visualizations"
    / "forecasting"
    / "rolling_validation"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# ============================================================
# 2. LOAD PREDICTIONS
# ============================================================

data = pd.read_csv(
    DATA_DIR / "rolling_forecast_predictions.csv",
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

print("\nPrediction data loaded!")
print("Total records:", len(data))

# ============================================================
# 3. GENERATE PRODUCT-WISE CHARTS
# ============================================================

products = data["StockCode"].unique()

for product in products:

    product_data = data[
        data["StockCode"] == product
    ].copy()

    # Each month appears once per model.
    # Actual demand is therefore identical across models.
    actual_data = (
        product_data[
            ["Month", "Actual"]
        ]
        .drop_duplicates()
        .sort_values("Month")
    )

    plt.figure(figsize=(13, 6))

    # Actual demand
    plt.plot(
        actual_data["Month"],
        actual_data["Actual"],
        marker="o",
        linewidth=2.5,
        label="Actual Demand"
    )

    # Model predictions
    for model_name in [
        "Naive",
        "Exponential Smoothing",
        "Holt Trend"
    ]:

        model_data = product_data[
            product_data["Model"] == model_name
        ].sort_values("Month")

        plt.plot(
            model_data["Month"],
            model_data["Predicted"],
            marker="o",
            linestyle="--",
            linewidth=1.8,
            label=model_name
        )

    plt.title(
        f"Rolling-Origin Forecast Comparison - Product {product}",
        fontsize=14
    )

    plt.xlabel("Month")

    plt.ylabel("Monthly Units Sold")

    plt.xticks(rotation=45)

    plt.legend()

    plt.grid(
        True,
        alpha=0.3
    )

    plt.tight_layout()

    output_file = (
        OUTPUT_DIR
        / f"rolling_forecast_{product}.png"
    )

    plt.savefig(
        output_file,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    print("Saved:", output_file)

# ============================================================
# 4. COMPLETION
# ============================================================

print("\nAll rolling forecast charts generated!")

print("Output directory:", OUTPUT_DIR)
