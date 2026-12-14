
import pandas as pd

print("Selecting suitable forecasting candidates...")

coverage = pd.read_csv(
    "data/processed/forecasting/product_demand_coverage.csv",
    dtype={"StockCode": str}
)

# Initial eligibility rules
candidates = coverage[
    (coverage["Active_Months"] >= 20) &
    (coverage["Total_Units"] > 0)
].copy()

# Rank by observed sales activity
candidates = candidates.sort_values(
    by=["Active_Months", "Total_Units"],
    ascending=[False, False]
)

candidates.to_csv(
    "data/processed/forecasting/forecasting_candidates.csv",
    index=False
)

print("\n========== FORECASTING CANDIDATES ==========")
print("Total products:", len(coverage))
print("Eligible candidates:", len(candidates))
print(
    "Candidate percentage:",
    round(len(candidates) / len(coverage) * 100, 2),
    "%"
)

print("\nTop 15 candidates:")
print(
    candidates[
        ["StockCode", "Active_Months", "Total_Units",
         "Average_Monthly_Units", "Coverage_Category"]
    ].head(15).to_string(index=False)
)

print("\nCandidate selection completed!")
