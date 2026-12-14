
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed" / "analysis"
FORECAST_DIR = BASE_DIR / "data" / "processed" / "forecasting"


def read_csv(file_path: Path):
    if not file_path.exists():
        return None

    return pd.read_csv(file_path)


def get_business_context():

    context = []

    # 1. Sales KPIs
    kpi_file = DATA_DIR / "business_kpis.csv"
    kpi_df = read_csv(kpi_file)

    if kpi_df is not None:
        context.append("SALES BUSINESS KPIs:")

        for _, row in kpi_df.iterrows():
            context.append(
                f"{row['Metric']}: {row['Value']}"
            )

    # 2. Customer segments
    customer_file = DATA_DIR / "rfm_business_insights.csv"
    customer_df = read_csv(customer_file)

    if customer_df is not None:
        context.append("\nCUSTOMER SEGMENTATION:")

        context.append(
            customer_df.to_string(index=False)
        )

    # 3. Top products
    products_file = DATA_DIR / "top_products.csv"
    products_df = read_csv(products_file)

    if products_df is not None:
        context.append("\nTOP PRODUCTS:")

        context.append(
            products_df.head(10).to_string(index=False)
        )

    # 4. Forecast model performance
    model_file = FORECAST_DIR / "fair_benchmark_summary.csv"
    model_df = read_csv(model_file)

    if model_df is not None:
        context.append("\nFORECAST MODEL PERFORMANCE:")

        context.append(
            model_df.sort_values("MAE").to_string(index=False)
        )

    # 5. Inventory intelligence
    inventory_file = FORECAST_DIR / "inventory_intelligence.csv"
    inventory_df = read_csv(inventory_file)

    if inventory_df is not None:
        context.append("\nINVENTORY INTELLIGENCE:")

        context.append(
            inventory_df.to_string(index=False)
        )

    return "\n\n".join(context)
