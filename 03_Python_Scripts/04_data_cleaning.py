# ==========================================
# SHOPSPHERE - DATA CLEANING
# Stage 03 - Cleaning and Transformation
# ==========================================

import pandas as pd
from pathlib import Path
from openpyxl.styles import Font, PatternFill

# ==========================================
# 1. PROJECT FOLDERS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW = BASE_DIR / "01_Raw_Data"
CLEAN = BASE_DIR / "02_Cleaned_Data"
REPORTS = BASE_DIR / "07_Reports"
RECON = BASE_DIR / "05_Reconciliation"

for folder in [CLEAN, REPORTS, RECON]:
    folder.mkdir(exist_ok=True)

print("=" * 65)
print("SHOPSPHERE - DATA CLEANING AND TRANSFORMATION")
print("=" * 65)

# ==========================================
# 2. LOAD DATASETS
# ==========================================

orders = pd.read_csv(
    CLEAN / "unified_orders_mapped.csv"
)

customers = pd.read_csv(
    RAW / "customers.csv",
    dtype={"mobile_number": "string"}
)

products = pd.read_csv(
    RAW / "products.csv"
)

payments = pd.read_csv(
    RAW / "payments.csv"
)

deliveries = pd.read_csv(
    RAW / "deliveries.csv"
)

print("\nSTEP 1 - DATASETS LOADED")

print("Orders:", len(orders))
print("Customers:", len(customers))
print("Products:", len(products))
print("Payments:", len(payments))
print("Deliveries:", len(deliveries))

# ==========================================
# 3. REMOVE CONFIRMED DUPLICATES
# ==========================================

original_orders = len(orders)
original_customers = len(customers)

duplicate_orders = orders[
    orders.duplicated()
].copy()

duplicate_customers = customers[
    customers.duplicated()
].copy()

orders = orders.drop_duplicates().copy()
customers = customers.drop_duplicates().copy()

products = products.drop_duplicates().copy()
payments = payments.drop_duplicates().copy()
deliveries = deliveries.drop_duplicates().copy()

# Stop if conflicting IDs remain
assert not orders.duplicated(
    ["source_system", "order_id"]
).any(), "Conflicting order records found"

assert customers["customer_id"].is_unique
assert products["product_id"].is_unique
assert payments["payment_id"].is_unique
assert deliveries["delivery_id"].is_unique

assert orders["order_id"].is_unique, (
    "Order references overlap between platforms"
)

print("\nSTEP 2 - DUPLICATE REMOVAL")

print("Original orders:", original_orders)
print("Duplicate orders removed:", len(duplicate_orders))
print("Remaining orders:", len(orders))

print("Original customers:", original_customers)
print("Duplicate customers removed:", len(duplicate_customers))
print("Remaining customers:", len(customers))

# ==========================================
# 4. CLEAN CUSTOMER INFORMATION
# ==========================================

customers["customer_name"] = (
    customers["customer_name"].str.strip()
)

customers["email"] = (
    customers["email"].str.strip().str.lower()
)

customers["city"] = (
    customers["city"].str.strip()
)

customers["mobile_number"] = (
    customers["mobile_number"]
    .str.replace(r"\D", "", regex=True)
    .str.replace(
        r"^91(?=\d{10}$)", "", regex=True
    )
)

customers["registration_date"] = pd.to_datetime(
    customers["registration_date"],
    errors="coerce"
)

# Identify incomplete customer profiles
customer_issues = customers[
    customers["email"].isna()
    | customers["city"].isna()
    | ~customers["mobile_number"].str.fullmatch(
        r"\d{10}", na=False
    )
].copy()

# Identify shared mobile numbers
shared_customers = customers[
    customers["mobile_number"].notna()
    & customers["mobile_number"].duplicated(
        keep=False
    )
].copy()

print("\nSTEP 3 - CUSTOMER CLEANING")

print("Customer records:", len(customers))
print("Incomplete profiles:", len(customer_issues))
print("Customers sharing numbers:", len(shared_customers))

# ==========================================
# 5. CLEAN PRODUCT INFORMATION
# ==========================================

products["unit_price"] = pd.to_numeric(
    products["unit_price"],
    errors="coerce"
)

products["stock_quantity"] = pd.to_numeric(
    products["stock_quantity"],
    errors="coerce"
)

invalid_product_mask = (
    products["unit_price"].isna()
    | (products["unit_price"] <= 0)
    | products["stock_quantity"].isna()
    | (products["stock_quantity"] < 0)
    | products["product_id"].isna()
)

invalid_products = products[
    invalid_product_mask
].copy()

clean_products = products[
    ~invalid_product_mask
].copy()

print("\nSTEP 4 - PRODUCT CLEANING")

print("Valid products:", len(clean_products))
print("Invalid products:", len(invalid_products))

# ==========================================
# 6. STANDARDISE ORDER INFORMATION
# ==========================================

orders["order_date"] = pd.to_datetime(
    orders["order_date"],
    errors="coerce"
)

orders["quantity"] = pd.to_numeric(
    orders["quantity"],
    errors="coerce"
)

orders["unit_price"] = pd.to_numeric(
    orders["unit_price"],
    errors="coerce"
)

orders["order_status"] = (
    orders["order_status"]
    .str.strip()
    .str.title()
)

orders["order_amount"] = (
    orders["quantity"]
    * orders["unit_price"]
).round(2)

print("\nSTEP 5 - DATA STANDARDISATION")

print("Dates converted successfully")
print("Quantities converted to numeric")
print("Prices converted to numeric")
print("Order amounts recalculated")

# ==========================================
# 7. IDENTIFY INVALID ORDERS
# ==========================================

orders["rejection_reason"] = ""

def flag_order(condition, reason):

    orders.loc[
        condition, "rejection_reason"
    ] += reason + "; "


flag_order(
    orders["order_id"].isna(),
    "Missing Order ID"
)

flag_order(
    (orders["customer_mapping_status"] != "Matched")
    | ~orders["customer_id"].isin(
        customers["customer_id"]
    ),
    "Customer Reference Issue"
)

flag_order(
    (orders["product_mapping_status"] != "Matched")
    | ~orders["product_id"].isin(
        clean_products["product_id"]
    ),
    "Invalid Product Reference"
)

flag_order(
    orders["quantity"].isna()
    | (orders["quantity"] <= 0)
    | (orders["quantity"] % 1 != 0),
    "Invalid Quantity"
)

flag_order(
    orders["unit_price"].isna()
    | (orders["unit_price"] <= 0),
    "Invalid Unit Price"
)

flag_order(
    orders["order_date"].isna(),
    "Invalid Order Date"
)

orders["rejection_reason"] = (
    orders["rejection_reason"].str.rstrip("; ")
)

rejected_orders = orders[
    orders["rejection_reason"] != ""
].copy()

clean_orders = orders[
    orders["rejection_reason"] == ""
].copy()

clean_orders = clean_orders.drop(
    columns=["rejection_reason"]
)

print("\nSTEP 6 - ORDER VALIDATION")

print("Unique orders:", len(orders))
print("Valid orders:", len(clean_orders))
print("Rejected orders:", len(rejected_orders))

print("\nREJECTION REASONS")

print(
    rejected_orders["rejection_reason"]
    .value_counts()
    .to_string()
)

# ==========================================
# 8. PAYMENT VALIDATION
# ==========================================

payments["payment_amount"] = pd.to_numeric(
    payments["payment_amount"],
    errors="coerce"
)

payments["payment_date"] = pd.to_datetime(
    payments["payment_date"],
    errors="coerce"
)

payments["payment_status"] = (
    payments["payment_status"]
    .str.strip()
    .str.title()
)

# Payments without any original order
orphan_payments = payments[
    ~payments["order_reference"].isin(
        orders["order_id"]
    )
].copy()

# Orders without any payment
missing_payments = orders[
    ~orders["order_id"].isin(
        payments["order_reference"]
    )
].copy()

# Compare payment amount with calculated amount
payment_check = payments.merge(
    clean_orders[
        ["order_id", "order_amount", "order_status"]
    ],
    left_on="order_reference",
    right_on="order_id",
    how="inner",
    validate="many_to_one"
)

payment_check["difference"] = (
    payment_check["order_amount"]
    - payment_check["payment_amount"]
).round(2)

payment_mismatch = payment_check[
    payment_check["difference"].abs() > 0.01
].copy()

# Cancelled orders with successful payments
cancelled_paid = payment_check[
    (payment_check["order_status"] == "Cancelled")
    & (payment_check["payment_status"] == "Success")
].copy()

# Payments linked to rejected orders
held_payments = payments[
    payments["order_reference"].isin(
        rejected_orders["order_id"]
    )
].copy()

valid_payment_mask = (
    payments["order_reference"].isin(
        clean_orders["order_id"]
    )
    & payments["payment_amount"].notna()
    & (payments["payment_amount"] > 0)
    & payments["payment_date"].notna()
)

clean_payments = payments[
    valid_payment_mask
].copy()

excluded_payments = payments[
    ~valid_payment_mask
].copy()

print("\nSTEP 7 - PAYMENT VALIDATION")

print("Total payment records:", len(payments))
print("Orders without payments:", len(missing_payments))
print("Payments without orders:", len(orphan_payments))
print("Payment amount mismatches:", len(payment_mismatch))
print("Cancelled but paid:", len(cancelled_paid))
print("Payments linked to rejected orders:", len(held_payments))
print("Database-ready payments:", len(clean_payments))

# ==========================================
# 9. DELIVERY VALIDATION
# ==========================================

deliveries["dispatch_date"] = pd.to_datetime(
    deliveries["dispatch_date"],
    errors="coerce"
)

deliveries["delivery_date"] = pd.to_datetime(
    deliveries["delivery_date"],
    errors="coerce"
)

deliveries["delivery_status"] = (
    deliveries["delivery_status"]
    .str.strip()
    .str.title()
)

# Orders without delivery records
missing_deliveries = orders[
    ~orders["order_id"].isin(
        deliveries["order_reference"]
    )
].copy()

# Deliveries without original orders
orphan_deliveries = deliveries[
    ~deliveries["order_reference"].isin(
        orders["order_id"]
    )
].copy()

# Successful payments without delivery
paid_missing_delivery = clean_payments[
    (clean_payments["payment_status"] == "Success")
    & ~clean_payments["order_reference"].isin(
        deliveries["order_reference"]
    )
].copy()

delivery_check = deliveries.merge(
    clean_orders[["order_id", "order_status"]],
    left_on="order_reference",
    right_on="order_id",
    how="inner",
    validate="many_to_one"
)

cancelled_delivered = delivery_check[
    (delivery_check["order_status"] == "Cancelled")
    & (delivery_check["delivery_status"] == "Delivered")
].copy()

# Validate dates according to delivery status
invalid_delivery_dates = (
    (
        deliveries["delivery_status"].isin(
            ["Delivered", "Returned", "Shipped"]
        )
        & deliveries["dispatch_date"].isna()
    )
    |
    (
        deliveries["delivery_status"].isin(
            ["Delivered", "Returned"]
        )
        & deliveries["delivery_date"].isna()
    )
    |
    (
        deliveries["delivery_date"]
        < deliveries["dispatch_date"]
    )
)

delivery_date_issues = deliveries[
    invalid_delivery_dates
].copy()

valid_delivery_mask = (
    deliveries["order_reference"].isin(
        clean_orders["order_id"]
    )
    & ~invalid_delivery_dates
)

clean_deliveries = deliveries[
    valid_delivery_mask
].copy()

excluded_deliveries = deliveries[
    ~valid_delivery_mask
].copy()

print("\nSTEP 8 - DELIVERY VALIDATION")

print("Total delivery records:", len(deliveries))
print("Orders without delivery:", len(missing_deliveries))
print("Deliveries without orders:", len(orphan_deliveries))
print("Paid but missing delivery:", len(paid_missing_delivery))
print("Cancelled but delivered:", len(cancelled_delivered))
print("Invalid delivery dates:", len(delivery_date_issues))
print("Database-ready deliveries:", len(clean_deliveries))

# ==========================================
# 10. FINAL VALIDATION
# ==========================================

assert original_orders == (
    len(clean_orders)
    + len(rejected_orders)
    + len(duplicate_orders)
)

assert original_customers == (
    len(customers)
    + len(duplicate_customers)
)

assert len(payments) == (
    len(clean_payments)
    + len(excluded_payments)
)

assert len(deliveries) == (
    len(clean_deliveries)
    + len(excluded_deliveries)
)

assert clean_orders["order_id"].is_unique

assert (clean_orders["quantity"] > 0).all()

assert (clean_orders["unit_price"] > 0).all()

assert clean_orders["customer_id"].isin(
    customers["customer_id"]
).all()

assert clean_orders["product_id"].isin(
    clean_products["product_id"]
).all()

assert clean_payments["order_reference"].isin(
    clean_orders["order_id"]
).all()

assert clean_deliveries["order_reference"].isin(
    clean_orders["order_id"]
).all()

print("\nSTEP 9 - FINAL VALIDATION")
print("Record counts reconciled")
print("Customer references validated")
print("Product references validated")
print("Payment references validated")
print("Delivery references validated")
print("All programmed validation tests passed")

# ==========================================
# 11. SAVE CLEANED DATASETS
# ==========================================

clean_files = {
    "cleaned_customers.csv": customers,
    "cleaned_products.csv": clean_products,
    "cleaned_orders.csv": clean_orders,
    "cleaned_payments.csv": clean_payments,
    "cleaned_deliveries.csv": clean_deliveries,
    "rejected_records.csv": rejected_orders
}

print("\nCLEANED DATASETS")

for filename, dataframe in clean_files.items():

    dataframe.to_csv(
        CLEAN / filename,
        index=False,
        date_format="%Y-%m-%d"
    )

    print(f"{filename:<30} {len(dataframe):>6}")

# ==========================================
# 12. SAVE RECONCILIATION FILES
# ==========================================

reconciliation_files = {
    "orders_without_payment.csv": missing_payments,
    "payments_without_orders.csv": orphan_payments,
    "payment_mismatches.csv": payment_mismatch,
    "cancelled_but_paid.csv": cancelled_paid,
    "orders_without_delivery.csv": missing_deliveries,
    "paid_without_delivery.csv": paid_missing_delivery,
    "cancelled_but_delivered.csv": cancelled_delivered,
    "excluded_payments.csv": excluded_payments,
    "excluded_deliveries.csv": excluded_deliveries
}

for filename, dataframe in reconciliation_files.items():

    dataframe.to_csv(
        RECON / filename,
        index=False,
        date_format="%Y-%m-%d"
    )

# ==========================================
# 13. DATA QUALITY SUMMARY
# ==========================================

summary_data = [
    ["Original Orders", original_orders],
    ["Duplicate Orders Removed", len(duplicate_orders)],
    ["Unique Orders", len(orders)],
    ["Valid Orders", len(clean_orders)],
    ["Rejected Orders", len(rejected_orders)],
    ["Original Customers", original_customers],
    ["Cleaned Customers", len(customers)],
    ["Duplicate Customers", len(duplicate_customers)],
    ["Incomplete Customer Profiles", len(customer_issues)],
    ["Customers Sharing Numbers", len(shared_customers)],
    ["Valid Products", len(clean_products)],
    ["Invalid Products", len(invalid_products)],
    ["Total Payments", len(payments)],
    ["Database Ready Payments", len(clean_payments)],
    ["Excluded Payments", len(excluded_payments)],
    ["Orders Without Payments", len(missing_payments)],
    ["Payments Without Orders", len(orphan_payments)],
    ["Payment Mismatches", len(payment_mismatch)],
    ["Cancelled But Paid", len(cancelled_paid)],
    ["Total Deliveries", len(deliveries)],
    ["Database Ready Deliveries", len(clean_deliveries)],
    ["Excluded Deliveries", len(excluded_deliveries)],
    ["Orders Without Delivery", len(missing_deliveries)],
    ["Paid Without Delivery", len(paid_missing_delivery)],
    ["Cancelled But Delivered", len(cancelled_delivered)],
    ["Invalid Delivery Dates", len(delivery_date_issues)]
]

summary = pd.DataFrame(
    summary_data,
    columns=["Quality Metric", "Record Count"]
)

# ==========================================
# 14. GENERATE EXCEL QUALITY REPORT
# ==========================================

report_sheets = {
    "Quality Summary": summary,
    "Rejected Orders": rejected_orders,
    "Duplicate Orders": duplicate_orders,
    "Duplicate Customers": duplicate_customers,
    "Customer Issues": customer_issues,
    "Shared Mobile Numbers": shared_customers,
    "Invalid Products": invalid_products,
    "Missing Payments": missing_payments,
    "Orphan Payments": orphan_payments,
    "Payment Mismatches": payment_mismatch,
    "Cancelled But Paid": cancelled_paid,
    "Missing Deliveries": missing_deliveries,
    "Paid Without Delivery": paid_missing_delivery,
    "Cancelled But Delivered": cancelled_delivered,
    "Delivery Date Issues": delivery_date_issues,
    "Excluded Payments": excluded_payments,
    "Excluded Deliveries": excluded_deliveries,
    "Orphan Deliveries": orphan_deliveries
}

report_path = REPORTS / "Data_Quality_Report.xlsx"

with pd.ExcelWriter(
    report_path,
    engine="openpyxl"
) as writer:

    for sheet_name, dataframe in report_sheets.items():

        dataframe.to_excel(
            writer,
            sheet_name=sheet_name,
            index=False
        )

    for sheet in writer.book.worksheets:

        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        sheet.row_dimensions[1].height = 25

        for cell in sheet[1]:

            cell.font = Font(
                bold=True,
                color="FFFFFF"
            )

            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="17365D"
            )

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
# 15. FINAL OUTPUT
# ==========================================

print("\n" + "=" * 65)
print("FINAL DATA QUALITY SUMMARY")
print("=" * 65)

print(summary.to_string(index=False))

print("\n" + "=" * 65)
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 65)

print("Cleaned datasets saved in 02_Cleaned_Data")
print("Issue reports saved in 05_Reconciliation")
print("Excel report saved in 07_Reports")
print("Data_Quality_Report.xlsx")