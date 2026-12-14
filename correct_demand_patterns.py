
import pandas as pd
import numpy as np
from pathlib import Path

print("Recalculating product demand patterns...")

input_file = Path(
    "data/processed/forecasting/monthly_product_demand.csv"
)

output_dir = Path("data/processed/forecasting")

df = pd.read_csv(
    input_file,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

# December 2011 is incomplete in this dataset.
# Exclude it from trend and volatility calculations.
complete_df = df[
    df["Month"] < pd.Timestamp("2011-12-01")
].copy()

results = []

for product, group in complete_df.groupby("StockCode"):

    group = group.sort_values("Month").copy()

    # Actual calendar month positions.
    # Missing months remain absent, not zero.
    month_positions = (
        group["Month"].dt.year * 12
        + group["Month"].dt.month
    )

    demand = group["Monthly_Units_Sold"].astype(float)

    average = demand.mean()

    std_dev = (
        demand.std(ddof=1)
        if len(demand) > 1 else np.nan
    )

    cv = (
        std_dev / average
        if average > 0 and not pd.isna(std_dev)
        else np.nan
    )

    # Calculate trend using actual calendar distance.
    if len(group) >= 3 and month_positions.nunique() >= 3:

        slope = np.polyfit(
            month_positions - month_positions.min(),
            demand,
            1
        )[0]

        trend_pct = (
            slope / average * 100
            if average > 0 else np.nan
        )

    else:
        slope = np.nan
        trend_pct = np.nan

    # Classify volatility
    if pd.isna(cv):
        volatility = "Insufficient Data"
    elif cv >= 1:
        volatility = "High"
    elif cv >= 0.5:
        volatility = "Medium"
    else:
        volatility = "Low"

    # Classify trend
    if pd.isna(trend_pct):
        trend = "Insufficient Data"
    elif trend_pct > 2:
        trend = "Increasing"
    elif trend_pct < -2:
        trend = "Decreasing"
    else:
        trend = "Relatively Stable"

    results.append({
        "StockCode": product,
        "Observed_Complete_Months": len(group),
        "Average_Monthly_Demand": round(average, 2),
        "Demand_Std_Dev": round(std_dev, 2)
            if not pd.isna(std_dev) else np.nan,
        "Coefficient_of_Variation": round(cv, 3)
            if not pd.isna(cv) else np.nan,
        "Trend_Slope_Per_Calendar_Month": round(slope, 2)
            if not pd.isna(slope) else np.nan,
        "Trend_Percent_Per_Month": round(trend_pct, 2)
            if not pd.isna(trend_pct) else np.nan,
        "Volatility": volatility,
        "Trend": trend
    })

metrics = pd.DataFrame(results)

# Save corrected results separately.
output_file = output_dir / "corrected_product_demand_patterns.csv"

metrics.to_csv(output_file, index=False)

print("\n========== CORRECTED DEMAND ANALYSIS ==========")

print("Products analyzed:", len(metrics))
print("Incomplete December 2011 excluded.")

print("\nVolatility:")
print(metrics["Volatility"].value_counts().to_string())

print("\nTrend:")
print(metrics["Trend"].value_counts().to_string())

print("\nSample results:")
print(
    metrics.sort_values(
        "Coefficient_of_Variation",
        ascending=False
    ).head(10).to_string(index=False)
)

print("\nCorrected analysis saved!")
print("Output:", output_file)
