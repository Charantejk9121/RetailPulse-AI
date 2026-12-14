
import pandas as pd
import numpy as np
from pathlib import Path

print("Starting forecasting data quality audit...")

input_file = Path(
    "data/processed/forecasting/monthly_product_demand.csv"
)

output_dir = Path("data/processed/forecasting")
output_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    input_file,
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

# Sort records
df = df.sort_values(["StockCode", "Month"])

# -------------------------------------------------
# 1. MONTHLY DATA COMPLETENESS
# -------------------------------------------------

monthly_summary = (
    df.groupby("Month")
    .agg(
        Products_Observed=("StockCode", "nunique"),
        Total_Units=("Monthly_Units_Sold", "sum"),
        Transaction_Lines=("Transaction_Lines", "sum"),
        Unique_Orders=("Unique_Orders", "sum")
    )
    .reset_index()
)

monthly_summary["Days_In_Month"] = (
    monthly_summary["Month"].dt.days_in_month
)

last_month = df["Month"].max()

monthly_summary["Month_Status"] = np.where(
    monthly_summary["Month"] == last_month,
    "Potentially Incomplete - Verify Source End Date",
    "Historical Month - Verify Coverage"
)

monthly_summary.to_csv(
    output_dir / "monthly_data_completeness.csv",
    index=False
)

# -------------------------------------------------
# 2. MISSING MONTHS WITHIN EACH PRODUCT'S OBSERVED SPAN
# -------------------------------------------------

gap_results = []

for product, group in df.groupby("StockCode"):

    observed_months = set(group["Month"])

    expected_months = pd.date_range(
        start=group["Month"].min(),
        end=group["Month"].max(),
        freq="MS"
    )

    missing_months = [
        month for month in expected_months
        if month not in observed_months
    ]

    gap_results.append({
        "StockCode": product,
        "First_Observed_Month": group["Month"].min(),
        "Last_Observed_Month": group["Month"].max(),
        "Observed_Months": len(observed_months),
        "Missing_Months_Within_Span": len(missing_months)
    })

gaps = pd.DataFrame(gap_results)

gaps.to_csv(
    output_dir / "product_month_gaps.csv",
    index=False
)

# -------------------------------------------------
# 3. DEMAND VOLATILITY AND TREND
# -------------------------------------------------

product_metrics = []

for product, group in df.groupby("StockCode"):

    group = group.sort_values("Month")

    demand = group["Monthly_Units_Sold"].astype(float).values

    average = np.mean(demand)
    std_dev = np.std(demand, ddof=1) if len(demand) > 1 else 0

    cv = std_dev / average if average != 0 else np.nan

    if len(demand) >= 2:
        slope = np.polyfit(
            np.arange(len(demand)),
            demand,
            1
        )[0]
    else:
        slope = np.nan

    trend_pct = (
        (slope / average) * 100
        if average != 0 and not np.isnan(slope)
        else np.nan
    )

    if pd.isna(cv):
        volatility = "Insufficient Data"
    elif cv >= 1:
        volatility = "High"
    elif cv >= 0.5:
        volatility = "Medium"
    else:
        volatility = "Low"

    if pd.isna(trend_pct):
        trend = "Insufficient Data"
    elif trend_pct > 2:
        trend = "Increasing"
    elif trend_pct < -2:
        trend = "Decreasing"
    else:
        trend = "Relatively Stable"

    product_metrics.append({
        "StockCode": product,
        "Observed_Months": len(demand),
        "Average_Demand": round(average, 2),
        "Demand_Std_Dev": round(std_dev, 2),
        "Coefficient_of_Variation": round(cv, 3),
        "Trend_Slope": round(slope, 2) if not pd.isna(slope) else np.nan,
        "Trend_Percent_Per_Month": round(trend_pct, 2),
        "Volatility": volatility,
        "Trend": trend
    })

metrics = pd.DataFrame(product_metrics)

metrics.to_csv(
    output_dir / "product_demand_patterns.csv",
    index=False
)

# -------------------------------------------------
# 4. EXTREME MONTHLY DEMAND SPIKES
# -------------------------------------------------

spike_results = []

for product, group in df.groupby("StockCode"):

    demand = group["Monthly_Units_Sold"].astype(float)

    if len(demand) < 5:
        continue

    median = demand.median()
    mad = np.median(np.abs(demand - median))

    if mad > 0:
        robust_z = 0.6745 * (demand - median) / mad
        flagged = robust_z > 3.5
    else:
        q1 = demand.quantile(0.25)
        q3 = demand.quantile(0.75)
        iqr = q3 - q1

        if iqr == 0:
            continue

        flagged = demand > (q3 + 1.5 * iqr)

    for index in group.index[flagged]:

        row = group.loc[index]

        spike_results.append({
            "StockCode": product,
            "Month": row["Month"],
            "Monthly_Units_Sold": row["Monthly_Units_Sold"],
            "Product_Median_Demand": round(median, 2),
            "Potential_Spike": True
        })

spikes = pd.DataFrame(
    spike_results,
    columns=[
        "StockCode",
        "Month",
        "Monthly_Units_Sold",
        "Product_Median_Demand",
        "Potential_Spike"
    ]
)

spikes.to_csv(
    output_dir / "potential_demand_spikes.csv",
    index=False
)

# -------------------------------------------------
# 5. AUDIT SUMMARY
# -------------------------------------------------

print("\n========== FORECASTING DATA AUDIT ==========")

print("Products analyzed:", df["StockCode"].nunique())
print("Product-month records:", len(df))
print("Months analyzed:", df["Month"].nunique())

print("\nMonthly completeness:")
print(
    monthly_summary[
        ["Month", "Total_Units", "Month_Status"]
    ].tail(3).to_string(index=False)
)

print("\nProduct-month gaps:")
print(
    "Products with internal missing months:",
    (gaps["Missing_Months_Within_Span"] > 0).sum()
)

print("\nDemand volatility:")
print(metrics["Volatility"].value_counts().to_string())

print("\nDemand trends:")
print(metrics["Trend"].value_counts().to_string())

print("\nPotential demand spikes:", len(spikes))

print("\nAudit reports saved in:", output_dir)
print("Forecasting data quality audit completed!")
