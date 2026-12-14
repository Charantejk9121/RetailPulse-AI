
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path

# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

FORECAST_DIR = (
    BASE_DIR
    / "data"
    / "processed"
    / "forecasting"
)

HISTORY_FILE = (
    FORECAST_DIR
    / "sample_forecasting_dataset.csv"
)

UNCERTAINTY_FILE = (
    FORECAST_DIR
    / "forecast_uncertainty_report.csv"
)

OUTPUT_DIR = (
    BASE_DIR
    / "reports"
    / "visualizations"
    / "forecasting"
    / "uncertainty"
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading historical demand...")

history = pd.read_csv(
    HISTORY_FILE,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

print("Loading forecast uncertainty...")

forecasts = pd.read_csv(
    UNCERTAINTY_FILE,
    dtype={"StockCode": str},
    parse_dates=["Forecast_Month"]
)

# --------------------------------------------------
# GENERATE CHARTS
# --------------------------------------------------

products = sorted(
    forecasts["StockCode"].unique()
)

for product in products:

    historical_product = (
        history[
            history["StockCode"] == product
        ]
        .sort_values("Month")
    )

    forecast_product = (
        forecasts[
            forecasts["StockCode"] == product
        ]
        .sort_values("Forecast_Month")
    )

    # Historical values
    historical_months = historical_product["Month"]

    historical_demand = (
        historical_product["Monthly_Units_Sold"]
    )

    # Forecast values
    forecast_months = (
        forecast_product["Forecast_Month"]
    )

    forecast_values = (
        forecast_product["Overall_Forecast"]
    )

    lower_values = (
        forecast_product["Uncertainty_Lower"]
    )

    upper_values = (
        forecast_product["Uncertainty_Upper"]
    )

    # --------------------------------------------------
    # PLOT
    # --------------------------------------------------

    plt.figure(figsize=(12, 6))

    plt.plot(
        historical_months,
        historical_demand,
        marker="o",
        label="Historical Demand"
    )

    plt.plot(
        forecast_months,
        forecast_values,
        marker="o",
        linestyle="--",
        label="Forecast"
    )

    plt.fill_between(
        forecast_months,
        lower_values,
        upper_values,
        alpha=0.2,
        label="Historical Error-Based Range"
    )

    plt.axvline(
        historical_months.max(),
        linestyle=":",
        label="Training Cutoff"
    )

    plt.title(
        f"Demand Forecast with Uncertainty - {product}"
    )

    plt.xlabel("Month")
    plt.ylabel("Units Sold")

    plt.xticks(rotation=45)

    plt.legend()

    plt.grid(
        True,
        alpha=0.3
    )

    plt.tight_layout()

    output_file = (
        OUTPUT_DIR
        / f"forecast_uncertainty_{product}.png"
    )

    plt.savefig(
        output_file,
        dpi=300
    )

    plt.close()

    print(f"Created: {output_file}")

print("\nAll uncertainty charts generated successfully!")
