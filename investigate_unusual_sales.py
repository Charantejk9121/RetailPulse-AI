
import pandas as pd

print("Loading cleaned retail dataset...")

df = pd.read_csv(
    "data/processed/clean_sales.csv",
    dtype={
        "Invoice": "string",
        "StockCode": "string"
    },
    parse_dates=["InvoiceDate"],
    low_memory=False
)

# Investigate the two unusual invoices
target_invoices = ["581483", "541431"]

for invoice in target_invoices:

    print("\n" + "=" * 65)
    print("INVESTIGATING INVOICE:", invoice)
    print("=" * 65)

    records = df[df["Invoice"] == invoice]

    print("\nTotal product lines:", len(records))
    print("Total units:", records["Quantity"].sum())
    print("Total revenue:", records["Revenue"].sum())

    print("\nComplete invoice details:")

    print(
        records[
            [
                "Invoice",
                "StockCode",
                "Description",
                "Quantity",
                "Price",
                "Revenue",
                "InvoiceDate",
                "Customer ID",
                "Country"
            ]
        ].to_string(index=False)
    )

print("\nInvestigation completed!")
