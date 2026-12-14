
import pandas as pd
from pathlib import Path

print("Building forecasting candidate profiles...")

base = Path("data/processed/forecasting")

# Load datasets
candidates = pd.read_csv(
    base / "forecasting_candidates.csv",
    dtype={"StockCode": str}
)

patterns = pd.read_csv(
    base / "corrected_product_demand_patterns.csv",
    dtype={"StockCode": str}
)

spikes = pd.read_csv(
    base / "potential_demand_spikes.csv",
    dtype={"StockCode": str},
    parse_dates=["Month"]
)

# Exclude incomplete December 2011 from spike counts
spikes = spikes[
    spikes["Month"] < pd.Timestamp("2011-12-01")
]

# Count potential spikes per product
spike_counts = (
    spikes.groupby("StockCode")
    .size()
    .reset_index(name="Potential_Spike_Count")
)

# Merge candidate information with corrected metrics
profile = candidates.merge(
    patterns,
    on="StockCode",
    how="left"
)

profile = profile.merge(
    spike_counts,
    on="StockCode",
    how="left"
)

profile["Potential_Spike_Count"] = (
    profile["Potential_Spike_Count"]
    .fillna(0)
    .astype(int)
)

# Create descriptive screening categories
def classify_demand(row):

    cv = row["Coefficient_of_Variation"]
    spike_count = row["Potential_Spike_Count"]

    if pd.isna(cv):
        return "Insufficient Data"

    if cv >= 1 or spike_count >= 3:
        return "High Variability"

    if cv >= 0.5 or spike_count >= 1:
        return "Moderate Variability"

    return "Lower Variability"

profile["Demand_Profile"] = profile.apply(
    classify_demand,
    axis=1
)

# Save report
profile = profile.sort_values(
    ["Demand_Profile", "Total_Units"],
    ascending=[True, False]
)

output_file = base / "forecasting_candidate_profiles.csv"

profile.to_csv(output_file, index=False)

print("\n========== CANDIDATE PROFILE SUMMARY ==========")

print("Total candidates:", len(profile))

print("\nDemand profile distribution:")
print(
    profile["Demand_Profile"]
    .value_counts()
    .to_string()
)

print("\nTop 15 candidates by sales volume:")
print(
    profile.sort_values(
        "Total_Units",
        ascending=False
    )[
        [
            "StockCode",
            "Total_Units",
            "Observed_Complete_Months",
            "Coefficient_of_Variation",
            "Trend",
            "Potential_Spike_Count",
            "Demand_Profile"
        ]
    ].head(15).to_string(index=False)
)

print("\nCandidate profile saved!")
print("Output:", output_file)
