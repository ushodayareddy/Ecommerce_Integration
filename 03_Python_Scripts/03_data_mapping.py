# ==========================================
# SHOPSPHERE - DATA MAPPING AND INTEGRATION
# Stage 02
# ==========================================

import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA = BASE_DIR / "01_Raw_Data"
CLEANED_DATA = BASE_DIR / "02_Cleaned_Data"
REPORTS = BASE_DIR / "07_Reports"
DOCUMENTATION = BASE_DIR / "11_Documentation"

CLEANED_DATA.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

print("=" * 60)
print("SHOPSPHERE - DATA MAPPING AND INTEGRATION")
print("=" * 60)

# ==========================================
# 1. LOAD DATASETS
# ==========================================

website = pd.read_csv(
    RAW_DATA / "website_orders.csv"
)

mobile = pd.read_csv(
    RAW_DATA / "mobile_orders.csv",
    dtype={"customer_mobile": "string"}
)

customers = pd.read_csv(
    RAW_DATA / "customers.csv",
    dtype={"mobile_number": "string"}
)

products = pd.read_csv(
    RAW_DATA / "products.csv"
)

product_mapping = pd.read_csv(
    DOCUMENTATION / "product_mapping.csv"
)

print("\nSTEP 1 - DATASETS LOADED")

print("Website Orders:", len(website))
print("Mobile Orders:", len(mobile))
print("Customers:", len(customers))
print("Products:", len(products))
print("Product Mapping:", len(product_mapping))

# ==========================================
# 2. STANDARDISE MOBILE NUMBERS
# ==========================================

def clean_mobile(series):

    numbers = series.str.replace(
        r"\D", "", regex=True
    )

    numbers = numbers.str.replace(
        r"^91(?=\d{10}$)", "", regex=True
    )

    return numbers.where(
        numbers.str.fullmatch(r"\d{10}", na=False)
    )


customers["clean_mobile"] = clean_mobile(
    customers["mobile_number"]
)

mobile["clean_mobile"] = clean_mobile(
    mobile["customer_mobile"]
)

# Remove exact repeated customer records
customer_master = customers.drop_duplicates()

# ==========================================
# 3. IDENTIFY SHARED MOBILE NUMBERS
# ==========================================

mobile_counts = customer_master.groupby(
    "clean_mobile"
)["customer_id"].nunique()

shared_numbers = mobile_counts[
    mobile_counts > 1
].index

print("\nSTEP 2 - CUSTOMER MAPPING")

print(
    "Shared mobile numbers:",
    len(shared_numbers)
)

# Only use unambiguous mobile numbers
valid_customers = customer_master[
    customer_master["clean_mobile"].notna()
    &
    ~customer_master["clean_mobile"].isin(shared_numbers)
]

customer_lookup = (
    valid_customers
    .drop_duplicates(subset=["clean_mobile"])
    .set_index("clean_mobile")["customer_id"]
)

# Match mobile customers
mobile["customer_id"] = mobile[
    "clean_mobile"
].map(customer_lookup)

mobile["customer_mapping_status"] = "Matched"

mobile.loc[
    mobile["customer_id"].isna(),
    "customer_mapping_status"
] = "Unmatched"

mobile.loc[
    mobile["clean_mobile"].isin(shared_numbers),
    "customer_mapping_status"
] = "Ambiguous"

mobile.loc[
    mobile["customer_mobile"].isna(),
    "customer_mapping_status"
] = "Missing Mobile"

print(
    mobile["customer_mapping_status"]
    .value_counts()
    .to_string()
)

# ==========================================
# 4. PRODUCT MAPPING
# ==========================================

# Ensure each item code has only one mapping
assert product_mapping["item_code"].is_unique

product_lookup = product_mapping.set_index(
    "item_code"
)["product_id"]

mobile["product_id"] = mobile[
    "item_code"
].map(product_lookup)

valid_product_ids = products["product_id"]

mobile["product_mapping_status"] = "Matched"

mobile.loc[
    ~mobile["product_id"].isin(valid_product_ids),
    "product_mapping_status"
] = "Invalid Product"

print("\nSTEP 3 - PRODUCT MAPPING")

print(
    mobile["product_mapping_status"]
    .value_counts()
    .to_string()
)

# ==========================================
# 5. WEBSITE ORDER MAPPING
# ==========================================

website["customer_mapping_status"] = "Matched"

website.loc[
    ~website["customer_id"].isin(
        customer_master["customer_id"]
    ),
    "customer_mapping_status"
] = "Unmatched"

website.loc[
    website["customer_id"].isna(),
    "customer_mapping_status"
] = "Missing Customer"

website["product_mapping_status"] = "Matched"

website.loc[
    ~website["product_id"].isin(valid_product_ids),
    "product_mapping_status"
] = "Invalid Product"

website = website.rename(columns={
    "website_order_id": "order_id"
})

website["source_system"] = "Website"

website["order_date"] = pd.to_datetime(
    website["order_date"],
    format="%Y-%m-%d",
    errors="coerce"
)

# ==========================================
# 6. MOBILE ORDER MAPPING
# ==========================================

mobile = mobile.rename(columns={
    "mobile_order_id": "order_id",
    "purchase_date": "order_date",
    "item_quantity": "quantity",
    "selling_price": "unit_price",
    "status": "order_status"
})

mobile["source_system"] = "Mobile"

mobile["order_date"] = pd.to_datetime(
    mobile["order_date"],
    format="%d/%m/%Y",
    errors="coerce"
)

print("\nSTEP 4 - COLUMN STANDARDISATION")
print("Website columns standardised")
print("Mobile columns standardised")
print("Date formats standardised")

# ==========================================
# 7. SELECT COMMON COLUMNS
# ==========================================

common_columns = [
    "order_id",
    "customer_id",
    "product_id",
    "order_date",
    "quantity",
    "unit_price",
    "order_status",
    "source_system",
    "customer_mapping_status",
    "product_mapping_status"
]

website_standard = website[common_columns].copy()

mobile_standard = mobile[common_columns].copy()

# ==========================================
# 8. COMBINE WEBSITE AND MOBILE ORDERS
# ==========================================

unified_orders = pd.concat(
    [website_standard, mobile_standard],
    ignore_index=True
)

# Convert quantities and prices to numeric
unified_orders["quantity"] = pd.to_numeric(
    unified_orders["quantity"],
    errors="coerce"
)

unified_orders["unit_price"] = pd.to_numeric(
    unified_orders["unit_price"],
    errors="coerce"
)

# Calculate order amount
unified_orders["order_amount"] = (
    unified_orders["quantity"]
    * unified_orders["unit_price"]
).round(2)

print("\nSTEP 5 - DATA INTEGRATION")

print("Website records:", len(website_standard))
print("Mobile records:", len(mobile_standard))
print("Total combined records:", len(unified_orders))

# ==========================================
# 9. VALIDATION
# ==========================================

assert len(unified_orders) == len(website) + len(mobile)

duplicate_orders = unified_orders.duplicated(
    subset=["source_system", "order_id"]
).sum()

invalid_dates = unified_orders[
    "order_date"
].isna().sum()

customer_issues = unified_orders[
    unified_orders["customer_mapping_status"] != "Matched"
]

product_issues = unified_orders[
    unified_orders["product_mapping_status"] != "Matched"
]

print("\nSTEP 6 - MAPPING VALIDATION")

print("Duplicate order records:", duplicate_orders)

print("Invalid dates:", invalid_dates)

print("Customer mapping issues:", len(customer_issues))

print("Product mapping issues:", len(product_issues))

# ==========================================
# 10. SAVE INTEGRATED DATASET
# ==========================================

unified_orders.to_csv(
    CLEANED_DATA / "unified_orders_mapped.csv",
    index=False,
    date_format="%Y-%m-%d"
)

# ==========================================
# 11. GENERATE MAPPING REPORT
# ==========================================

mapping_summary = pd.DataFrame({
    "Metric": [
        "Website Orders",
        "Mobile Orders",
        "Total Combined Records",
        "Unique Order IDs by Source",
        "Duplicate Order Records",
        "Customer Mapping Issues",
        "Product Mapping Issues",
        "Invalid Dates",
        "Shared Mobile Numbers"
    ],

    "Count": [
        len(website),
        len(mobile),
        len(unified_orders),
        len(unified_orders) - duplicate_orders,
        duplicate_orders,
        len(customer_issues),
        len(product_issues),
        invalid_dates,
        len(shared_numbers)
    ]
})

column_mapping = pd.DataFrame({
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

    "Unified Column": [
        "order_id",
        "customer_id",
        "product_id",
        "order_date",
        "quantity",
        "unit_price",
        "order_status"
    ],

    "Transformation": [
        "Preserve original order ID with source",
        "Match using unique mobile numbers",
        "Map item code to product ID",
        "Convert to YYYY-MM-DD",
        "Convert to numeric",
        "Convert to numeric",
        "Use common status column"
    ]
})

with pd.ExcelWriter(
    REPORTS / "Data_Mapping_Report.xlsx",
    engine="openpyxl"
) as writer:

    mapping_summary.to_excel(
        writer,
        sheet_name="Mapping Summary",
        index=False
    )

    column_mapping.to_excel(
        writer,
        sheet_name="Column Mapping",
        index=False
    )

    customer_issues.to_excel(
        writer,
        sheet_name="Customer Issues",
        index=False
    )

    product_issues.to_excel(
        writer,
        sheet_name="Product Issues",
        index=False
    )

    product_mapping.to_excel(
        writer,
        sheet_name="Product Reference",
        index=False
    )

    for sheet in writer.book.worksheets:

        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions

        for column in sheet.columns:

            width = max(
                len(str(cell.value))
                if cell.value is not None else 0
                for cell in column
            )

            sheet.column_dimensions[
                column[0].column_letter
            ].width = min(width + 5, 60)

# ==========================================
# 12. FINAL OUTPUT
# ==========================================

print("\n" + "=" * 60)
print("DATA MAPPING SUMMARY")
print("=" * 60)

print(mapping_summary.to_string(index=False))

print("\n" + "=" * 60)
print("DATA MAPPING AND INTEGRATION SUCCESSFUL")
print("=" * 60)

print("Generated Files:")
print("02_Cleaned_Data/unified_orders_mapped.csv")
print("07_Reports/Data_Mapping_Report.xlsx")