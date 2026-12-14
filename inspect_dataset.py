
import pandas as pd
import os

# Dataset location
file_path = "data/raw/online_retail_II.xlsx"

# Check whether dataset exists
if not os.path.exists(file_path):
    print("Dataset not found! Check the file location.")
else:
    print("Dataset found successfully!")

    # Read Excel workbook information
    excel_file = pd.ExcelFile(file_path)

    print("\nSHEET NAMES:")
    print(excel_file.sheet_names)

    # Inspect each sheet without loading the entire dataset
    for sheet in excel_file.sheet_names:

        print("\n" + "=" * 60)
        print(f"INSPECTING SHEET: {sheet}")
        print("=" * 60)

        df = pd.read_excel(
            file_path,
            sheet_name=sheet,
            nrows=5
        )

        print("\nCOLUMN NAMES:")
        print(df.columns.tolist())

        print("\nFIRST 5 RECORDS:")
        print(df.to_string(index=False))

        print("\nDATA TYPES:")
        print(df.dtypes)
