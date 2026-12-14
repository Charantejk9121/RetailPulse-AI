
import pandas as pd

print("Loading anomaly report...")

df = pd.read_csv(
    "data/processed/product_quality/transaction_anomalies.csv",
    dtype={
        "Invoice": "string",
        "StockCode": "string"
    },
    low_memory=False
)

customer_id = 13902.0

customer_records = df[df["Customer ID"] == customer_id].copy()

print("\n========== CUSTOMER 13902 ==========")
print("Flagged product lines:", len(customer_records))
print("Unique invoices:", customer_records["Invoice"].nunique())
print("Total units:", customer_records["Quantity"].sum())
print("Total revenue:", customer_records["Revenue"].sum())

print("\n========== INVOICE SUMMARY ==========")

invoice_summary = (
    customer_records.groupby("Invoice")
    .agg(
        Product_Lines=("StockCode", "count"),
        Total_Units=("Quantity", "sum"),
        Total_Revenue=("Revenue", "sum"),
        Date=("InvoiceDate", "first")
    )
    .reset_index()
)

print(invoice_summary.to_string(index=False))

print("\n========== COMPLETE PRODUCT DETAILS ==========")

print(
    customer_records[
        [
            "Invoice",
            "StockCode",
            "Description",
            "Quantity",
            "Quantity_99th_Percentile",
            "Price",
            "Revenue",
            "InvoiceDate",
            "Country"
        ]
    ].to_string(index=False)
)

print("\nInvestigation completed!")
