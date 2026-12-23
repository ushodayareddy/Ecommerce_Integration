# ==========================================
# SHOPSPHERE - SOURCE DATA PROFILING
# Stage 01 - Source Data Discovery
# ==========================================

import pandas as pd
from pathlib import Path
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

# Identify project folders
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA = BASE_DIR / "01_Raw_Data"
REPORTS = BASE_DIR / "07_Reports"

REPORTS.mkdir(exist_ok=True)

# Input datasets
files = {
    "Website Orders": "website_orders.csv",
    "Mobile Orders": "mobile_orders.csv",
    "Customers": "customers.csv",
    "Products": "products.csv",
    "Payments": "payments.csv",
    "Deliveries": "deliveries.csv"
}

datasets = {}

summary = []
column_details = []
duplicate_details = []
quality_checks = []

print("=" * 65)
print("SHOPSPHERE - SOURCE DATA PROFILING")
print("=" * 65)

# ==========================================
# 1. LOAD AND ANALYSE ALL DATASETS
# ==========================================

for name, filename in files.items():

    df = pd.read_csv(RAW_DATA / filename)

    datasets[name] = df

    total_rows = len(df)
    total_columns = len(df.columns)

    missing_values = int(df.isna().sum().sum())

    duplicate_rows = int(df.duplicated().sum())

    summary.append({
        "Dataset": name,
        "Total Rows": total_rows,
        "Total Columns": total_columns,
        "Missing Values": missing_values,
        "Duplicate Rows": duplicate_rows
    })

    print(f"\
Dataset: {name}")
    print(f"Total Rows      : {total_rows}")
    print(f"Total Columns   : {total_columns}")
    print(f"Missing Values  : {missing_values}")
    print(f"Duplicate Rows  : {duplicate_rows}")

    # Analyse each column
    for column in df.columns:

        missing_count = int(df[column].isna().sum())

        missing_percentage = round(
            (missing_count / total_rows) * 100, 2
        ) if total_rows else 0

        column_details.append({
            "Dataset": name,
            "Column Name": column,
            "Data Type": str(df[column].dtype),
            "Non Null Count": int(df[column].count()),
            "Missing Count": missing_count,
            "Missing Percentage": missing_percentage,
            "Unique Values": int(df[column].nunique())
        })

    # Collect duplicate records
    duplicates = df[df.duplicated(keep=False)]

    for index, row in duplicates.iterrows():

        duplicate_details.append({
            "Dataset": name,
            "CSV Row Number": index + 2,
            "Record": str(row.to_dict())
        })

# ==========================================
# 2. DATA QUALITY CHECKS
# ==========================================

website = datasets["Website Orders"]
mobile = datasets["Mobile Orders"]
customers = datasets["Customers"]
products = datasets["Products"]
payments = datasets["Payments"]
deliveries = datasets["Deliveries"]

mapping = pd.read_csv(
    BASE_DIR / "11_Documentation" / "product_mapping.csv"
)

def add_check(dataset, issue, count):

    quality_checks.append({
        "Dataset": dataset,
        "Issue": issue,
        "Affected Records": int(count),
        "Status": "Review Required" if count > 0 else "Passed"
    })


# Website order checks

add_check(
    "Website Orders",
    "Invalid Quantity",
    (website["quantity"] <= 0).sum()
)

add_check(
    "Website Orders",
    "Invalid Unit Price",
    (website["unit_price"] <= 0).sum()
)

add_check(
    "Website Orders",
    "Missing Customer ID",
    website["customer_id"].isna().sum()
)

add_check(
    "Website Orders",
    "Invalid Product ID",
    (~website["product_id"].isin(products["product_id"])).sum()
)

# Mobile order checks

add_check(
    "Mobile Orders",
    "Invalid Quantity",
    (mobile["item_quantity"] <= 0).sum()
)

add_check(
    "Mobile Orders",
    "Invalid Selling Price",
    (mobile["selling_price"] <= 0).sum()
)

add_check(
    "Mobile Orders",
    "Missing Customer Mobile",
    mobile["customer_mobile"].isna().sum()
)

add_check(
    "Mobile Orders",
    "Invalid Item Code",
    (~mobile["item_code"].isin(mapping["item_code"])).sum()
)

# Customer checks

add_check(
    "Customers",
    "Missing Email",
    customers["email"].isna().sum()
)

add_check(
    "Customers",
    "Missing City",
    customers["city"].isna().sum()
)

add_check(
    "Customers",
    "Repeated Customer ID",
    customers["customer_id"].duplicated().sum()
)

# Check shared mobile numbers
unique_customers = customers.drop_duplicates(
    subset=["customer_id"]
)

shared_numbers = unique_customers.groupby(
    "mobile_number"
)["customer_id"].nunique()

add_check(
    "Customers",
    "Mobile Numbers Shared By Different Customers",
    (shared_numbers > 1).sum()
)

# Product checks

add_check(
    "Products",
    "Invalid Product Price",
    (products["unit_price"] <= 0).sum()
)

add_check(
    "Products",
    "Negative Stock",
    (products["stock_quantity"] < 0).sum()
)

# Payment checks

add_check(
    "Payments",
    "Invalid Payment Amount",
    (payments["payment_amount"] <= 0).sum()
)

# ==========================================
# 3. IDENTIFY COMMON BUSINESS KEYS
# ==========================================

order_ids = pd.concat([
    website["website_order_id"],
    mobile["mobile_order_id"]
]).drop_duplicates()

add_check(
    "Payments",
    "Payments Without Matching Orders",
    (~payments["order_reference"].isin(order_ids)).sum()
)

add_check(
    "Orders",
    "Orders Without Payment Records",
    (~order_ids.isin(payments["order_reference"])).sum()
)

add_check(
    "Orders",
    "Orders Without Delivery Records",
    (~order_ids.isin(deliveries["order_reference"])).sum()
)

add_check(
    "Deliveries",
    "Deliveries Without Matching Orders",
    (~deliveries["order_reference"].isin(order_ids)).sum()
)

# ==========================================
# 4. WEBSITE VS MOBILE COLUMN COMPARISON
# ==========================================

comparison = pd.DataFrame({
    "Website Column": [
        "website_order_id",
        "customer_id",
        "product_id",
        "order_date",
        "quantity",
        "unit_price",
        "order_status"
    ],

    "Mobile Column": [
        "mobile_order_id",
        "customer_mobile",
        "item_code",
        "purchase_date",
        "item_quantity",
        "selling_price",
        "status"
    ],

    "Common Column": [
        "order_id",
        "customer_id",
        "product_id",
        "order_date",
        "quantity",
        "unit_price",
        "order_status"
    ],

    "Required Action": [
        "Standardise order identifier",
        "Match using customer master",
        "Use product mapping table",
        "Convert to YYYY-MM-DD",
        "Convert to positive numeric quantity",
        "Validate numeric price",
        "Standardise order status"
    ]
})

# ==========================================
# 5. BUSINESS KEY RELATIONSHIPS
# ==========================================

business_keys = pd.DataFrame([
    {
        "Source": "Website Orders",
        "Source Key": "customer_id",
        "Target": "Customers",
        "Target Key": "customer_id"
    },
    {
        "Source": "Mobile Orders",
        "Source Key": "customer_mobile",
        "Target": "Customers",
        "Target Key": "mobile_number"
    },
    {
        "Source": "Website Orders",
        "Source Key": "product_id",
        "Target": "Products",
        "Target Key": "product_id"
    },
    {
        "Source": "Mobile Orders",
        "Source Key": "item_code",
        "Target": "Product Mapping",
        "Target Key": "item_code"
    },
    {
        "Source": "Product Mapping",
        "Source Key": "product_id",
        "Target": "Products",
        "Target Key": "product_id"
    },
    {
        "Source": "Orders",
        "Source Key": "order_id",
        "Target": "Payments",
        "Target Key": "order_reference"
    },
    {
        "Source": "Orders",
        "Source Key": "order_id",
        "Target": "Deliveries",
        "Target Key": "order_reference"
    }
])

# ==========================================
# 6. CONVERT RESULTS INTO DATAFRAMES
# ==========================================

summary_df = pd.DataFrame(summary)

column_df = pd.DataFrame(column_details)

duplicates_df = pd.DataFrame(
    duplicate_details,
    columns=["Dataset", "CSV Row Number", "Record"]
)

quality_df = pd.DataFrame(quality_checks)

missing_df = column_df[
    column_df["Missing Count"] > 0
]

# ==========================================
# 7. DISPLAY SUMMARY
# ==========================================

print("\
" + "=" * 65)
print("DATA PROFILING SUMMARY")
print("=" * 65)

print(summary_df.to_string(index=False))

print("\
TOTAL RECORDS:", summary_df["Total Rows"].sum())

print(
    "TOTAL MISSING VALUES:",
    summary_df["Missing Values"].sum()
)

print(
    "TOTAL DUPLICATE ROWS:",
    summary_df["Duplicate Rows"].sum()
)

print("\
" + "=" * 65)
print("DATA QUALITY CHECKS")
print("=" * 65)

print(quality_df.to_string(index=False))

# ==========================================
# 8. GENERATE EXCEL REPORT
# ==========================================

report_path = REPORTS / "Source_Data_Profiling_Report.xlsx"

with pd.ExcelWriter(
    report_path,
    engine="openpyxl"
) as writer:

    summary_df.to_excel(
        writer,
        sheet_name="Dataset Summary",
        index=False
    )

    column_df.to_excel(
        writer,
        sheet_name="Column Analysis",
        index=False
    )

    missing_df.to_excel(
        writer,
        sheet_name="Missing Values",
        index=False
    )

    duplicates_df.to_excel(
        writer,
        sheet_name="Duplicate Records",
        index=False
    )

    quality_df.to_excel(
        writer,
        sheet_name="Quality Checks",
        index=False
    )

    comparison.to_excel(
        writer,
        sheet_name="Column Mapping",
        index=False
    )

    business_keys.to_excel(
        writer,
        sheet_name="Business Keys",
        index=False
    )

    workbook = writer.book

    # Format Excel sheets
    for sheet in workbook.worksheets:

        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions

        for cell in sheet[1]:

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="17365D"
            )

            cell.alignment = Alignment(
                horizontal="center",
                vertical="center"
            )

        sheet.row_dimensions[1].height = 25

        for column in sheet.columns:

            max_length = max(
                len(str(cell.value))
                if cell.value is not None else 0
                for cell in column
            )

            column_letter = get_column_letter(
                column[0].column
            )

            sheet.column_dimensions[
                column_letter
            ].width = min(max_length + 5, 65)

        for row in sheet.iter_rows(min_row=2):

            for cell in row:

                if cell.value == "Review Required":

                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor="FFC7CE"
                    )

                elif cell.value == "Passed":

                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor="C6EFCE"
                    )

print("\
" + "=" * 65)
print("SOURCE DATA PROFILING COMPLETED SUCCESSFULLY")
print("Excel report generated in 07_Reports folder")
print("Source_Data_Profiling_Report.xlsx")
print("=" * 65)