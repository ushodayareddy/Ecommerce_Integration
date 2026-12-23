# ==========================================
# SHOPSPHERE - AUTOMATED ACCEPTANCE TESTING
# Day 03 - E-Commerce Data Integration
# ==========================================

import pandas as pd
import sqlite3
from pathlib import Path
from openpyxl.styles import Font, PatternFill
from datetime import datetime

# ==========================================
# 1. PROJECT FOLDERS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW = BASE_DIR / "01_Raw_Data"
CLEAN = BASE_DIR / "02_Cleaned_Data"
RECON = BASE_DIR / "05_Reconciliation"
DOCS = BASE_DIR / "11_Documentation"
TESTING = BASE_DIR / "12_Testing"
INC = BASE_DIR / "13_Incremental_Loading"

TESTING.mkdir(exist_ok=True)

print("=" * 70)
print("SHOPSPHERE - AUTOMATED ACCEPTANCE TESTING")
print("=" * 70)

# ==========================================
# 2. LOAD DATASETS
# ==========================================

orders = pd.read_csv(
    CLEAN / "cleaned_orders.csv"
)

customers = pd.read_csv(
    CLEAN / "cleaned_customers.csv",
    dtype={"mobile_number": "string"}
)

products = pd.read_csv(
    CLEAN / "cleaned_products.csv"
)

payments = pd.read_csv(
    CLEAN / "cleaned_payments.csv"
)

deliveries = pd.read_csv(
    CLEAN / "cleaned_deliveries.csv"
)

rejected = pd.read_csv(
    CLEAN / "rejected_records.csv"
)

mapped = pd.read_csv(
    CLEAN / "unified_orders_mapped.csv"
)

mapping = pd.read_csv(
    DOCS / "product_mapping.csv"
)

mobile = pd.read_csv(
    RAW / "mobile_orders.csv",
    dtype={"customer_mobile": "string"}
)

mismatches = pd.read_csv(
    RECON / "payment_mismatches.csv"
)

missing_delivery = pd.read_csv(
    RECON / "paid_without_delivery.csv"
)

cancelled_paid = pd.read_csv(
    RECON / "cancelled_but_paid.csv"
)

print("\nAll required datasets loaded successfully")

# ==========================================
# 3. CREATE TESTING FUNCTION
# ==========================================

results = []

def run_test(test_id, test_name, expected, actual, condition):

    status = "PASS" if condition else "FAIL"

    results.append({
        "Test ID": test_id,
        "Test Name": test_name,
        "Expected Result": str(expected),
        "Actual Result": str(actual),
        "Status": status
    })

    print(f"{test_id} | {test_name:<40} | {status}")


print("\nOFFICIAL ACCEPTANCE TEST CASES")
print("=" * 70)

# ==========================================
# TC01 - CUSTOMER MATCHING
# ==========================================

# Identify mobile numbers shared by customers
shared_numbers = customers.groupby(
    "mobile_number"
)["customer_id"].nunique()

shared_numbers = shared_numbers[
    shared_numbers > 1
].index

# Standardise mobile order numbers
mobile_numbers = (
    mobile["customer_mobile"]
    .str.replace(r"\D", "", regex=True)
    .str.replace(r"^91(?=\d{10}$)", "", regex=True)
)

ambiguous_ids = set(
    mobile.loc[
        mobile_numbers.isin(shared_numbers),
        "mobile_order_id"
    ]
)

ambiguous = mapped[
    mapped["order_id"].isin(ambiguous_ids)
]

# Independently verify unique customer matches
unique_customers = customers[
    ~customers["mobile_number"].isin(shared_numbers)
].dropna(subset=["mobile_number"])

customer_lookup = unique_customers.set_index(
    "mobile_number"
)["customer_id"]

expected_customers = mobile_numbers.map(
    customer_lookup
)

mapped_mobile = mapped[
    mapped["source_system"] == "Mobile"
].drop_duplicates("order_id").set_index("order_id")

actual_customers = mobile["mobile_order_id"].map(
    mapped_mobile["customer_id"]
)

matching_correct = (
    expected_customers.fillna("UNMATCHED")
    == actual_customers.fillna("UNMATCHED")
).all()

customer_test = (
    len(ambiguous_ids) > 0
    and ambiguous["customer_id"].isna().all()
    and (
        ambiguous["customer_mapping_status"]
        == "Ambiguous"
    ).all()
    and not orders["order_id"].isin(ambiguous_ids).any()
    and matching_correct
)

run_test(
    "TC01",
    "Customer Matching",
    "Correct unique matches and no ambiguous merges",
    f"{len(ambiguous)} ambiguous rows identified",
    customer_test
)

# ==========================================
# TC02 - PRODUCT MAPPING
# ==========================================

product_reference = mapping[
    mapping["item_code"] == "ITEM501"
]

mapped_product = (
    product_reference["product_id"].iloc[0]
    if len(product_reference) == 1
    else "Missing or duplicated"
)

lookup = mapping.drop_duplicates(
    "item_code"
).set_index("item_code")["product_id"]

expected_products = mobile["item_code"].map(lookup)

actual_products = mobile["mobile_order_id"].map(
    mapped_mobile["product_id"]
)

product_test = (
    mapped_product == "PROD101"
    and mapping["item_code"].is_unique
    and mapping["product_id"].isin(
        products["product_id"]
    ).all()
    and (
        expected_products.fillna("UNMATCHED")
        == actual_products.fillna("UNMATCHED")
    ).all()
)

run_test(
    "TC02",
    "Product Mapping",
    "ITEM501 maps to PROD101",
    f"ITEM501 maps to {mapped_product}",
    product_test
)

# ==========================================
# TC03 - DUPLICATE ORDER PREVENTION
# ==========================================

duplicate_count = orders.duplicated(
    subset=["source_system", "order_id"]
).sum()

original_duplicates = mapped.duplicated(
    subset=["source_system", "order_id"]
).sum()

run_test(
    "TC03",
    "Duplicate Order Prevention",
    "Zero duplicate orders after cleaning",
    f"Before: {original_duplicates}, After: {duplicate_count}",
    duplicate_count == 0 and original_duplicates == 2
)

# ==========================================
# TC04 - PAYMENT MISMATCH
# ==========================================

payment_case = mismatches[
    (mismatches["order_reference"] == "WEB0001")
    & (mismatches["order_amount"] == 5000)
    & (mismatches["payment_amount"] == 4500)
    & (mismatches["difference"] == 500)
]

run_test(
    "TC04",
    "Payment Amount Mismatch",
    "5000 minus 4500 equals 500",
    f"Matching test records: {len(payment_case)}",
    len(payment_case) == 1
)

# ==========================================
# TC05 - MISSING DELIVERY
# ==========================================

successful_payments = payments[
    payments["payment_status"] == "Success"
]

expected_missing = set(
    successful_payments.loc[
        ~successful_payments["order_reference"].isin(
            deliveries["order_reference"]
        ),
        "order_reference"
    ]
)

reported_missing = set(
    missing_delivery["order_reference"]
)

run_test(
    "TC05",
    "Paid Orders Without Delivery",
    f"{len(expected_missing)} orders",
    f"{len(reported_missing)} orders",
    expected_missing == reported_missing
    and len(expected_missing) > 0
)

# ==========================================
# TC06 - CANCELLED BUT PAID
# ==========================================

cancelled_orders = set(
    orders.loc[
        orders["order_status"] == "Cancelled",
        "order_id"
    ]
)

paid_orders = set(
    successful_payments["order_reference"]
)

expected_cancelled_paid = (
    cancelled_orders & paid_orders
)

reported_cancelled_paid = set(
    cancelled_paid["order_reference"]
)

run_test(
    "TC06",
    "Cancelled Orders With Successful Payment",
    f"{len(expected_cancelled_paid)} orders",
    f"{len(reported_cancelled_paid)} orders",
    expected_cancelled_paid == reported_cancelled_paid
    and len(expected_cancelled_paid) > 0
)

# ==========================================
# TC07 - INCREMENTAL LOADING
# ==========================================

database_path = INC / "incremental_orders.db"

if database_path.exists():

    connection = sqlite3.connect(
        f"{database_path.as_uri()}?mode=ro",
        uri=True
    )

    database_orders = pd.read_sql_query(
        "SELECT * FROM orders",
        connection
    )

    connection.close()

    incoming = pd.read_csv(
        INC / "incoming_orders.csv"
    )

    inserted = pd.read_csv(
        INC / "Run_01" / "inserted_orders.csv"
    )

    updated = pd.read_csv(
        INC / "Run_01" / "updated_orders.csv"
    )

    skipped = pd.read_csv(
        INC / "Run_01" / "skipped_orders.csv"
    )

    incremental_report = pd.read_excel(
        BASE_DIR / "07_Reports" /
        "Incremental_Loading_Report_Run_01.xlsx",
        sheet_name="Loading Summary"
    )

    metrics = incremental_report.set_index(
        "Metric"
    )["Count"].to_dict()

    # Build the independently expected final dataset
    expected_database = pd.concat(
        [orders, incoming],
        ignore_index=True
    ).drop_duplicates(
        subset=["order_id"],
        keep="last"
    )

    actual_final = database_orders.sort_values(
        "order_id"
    ).reset_index(drop=True)

    expected_final = expected_database[
        actual_final.columns
    ].sort_values(
        "order_id"
    ).reset_index(drop=True)

    try:

        pd.testing.assert_frame_equal(
            actual_final,
            expected_final,
            check_dtype=False
        )

        final_content_correct = True

    except AssertionError:

        final_content_correct = False

    incremental_test = (
        len(inserted) == 50
        and len(updated) == 10
        and len(skipped) == 5
        and len(database_orders) == 2037
        and database_orders["order_id"].is_unique
        and final_content_correct
        and metrics.get("Second Run Inserts") == 0
        and metrics.get("Second Run Updates") == 0
        and metrics.get("Second Run Skipped") == 65
    )

    incremental_actual = (
        f"Inserted: {len(inserted)}, "
        f"Updated: {len(updated)}, "
        f"Skipped: {len(skipped)}, "
        f"Final: {len(database_orders)}"
    )

else:

    incremental_test = False
    incremental_actual = "Run incremental loading first"

run_test(
    "TC07",
    "Incremental Data Loading",
    "50 inserts, 10 updates, 5 skipped, 2037 final",
    incremental_actual,
    incremental_test
)

# ==========================================
# ADDITIONAL VALIDATION TESTS
# ==========================================

print("\nADDITIONAL VALIDATION TEST CASES")
print("=" * 70)

# TC08 - Customer reference integrity
invalid_customers = (
    ~orders["customer_id"].isin(
        customers["customer_id"]
    )
).sum()

run_test(
    "TC08",
    "Customer Reference Integrity",
    "0 invalid customers",
    f"{invalid_customers} invalid customers",
    invalid_customers == 0
)

# TC09 - Product reference integrity
invalid_products = (
    ~orders["product_id"].isin(
        products["product_id"]
    )
).sum()

run_test(
    "TC09",
    "Product Reference Integrity",
    "0 invalid products",
    f"{invalid_products} invalid products",
    invalid_products == 0
)

# TC10 - Quantity and price validation
invalid_amounts = (
    orders["quantity"].isna()
    | orders["unit_price"].isna()
    | (orders["quantity"] <= 0)
    | (orders["quantity"] % 1 != 0)
    | (orders["unit_price"] <= 0)
).sum()

run_test(
    "TC10",
    "Quantity and Price Validation",
    "0 invalid records",
    f"{invalid_amounts} invalid records",
    invalid_amounts == 0
)

# TC11 - Order amount validation
calculated_amount = (
    orders["quantity"] * orders["unit_price"]
).round(2)

incorrect_amounts = (
    orders["order_amount"].isna()
    | (
        (calculated_amount - orders["order_amount"])
        .abs() > 0.01
    )
).sum()

run_test(
    "TC11",
    "Order Amount Calculation",
    "0 incorrect calculations",
    f"{incorrect_amounts} incorrect calculations",
    incorrect_amounts == 0
)

# TC12 - Complete record reconciliation
total_accounted = (
    len(orders)
    + len(rejected)
    + original_duplicates
)

reconciled_ids = (
    set(orders["order_id"])
    | set(rejected["order_id"])
)

reconciliation_test = (
    total_accounted == len(mapped)
    and reconciled_ids == set(mapped["order_id"])
    and set(orders["order_id"]).isdisjoint(
        set(rejected["order_id"])
    )
)

run_test(
    "TC12",
    "Record Count Reconciliation",
    f"{len(mapped)} records accounted for",
    f"{total_accounted} records accounted for",
    reconciliation_test
)

# ==========================================
# 4. GENERATE TEST SUMMARY
# ==========================================

results_df = pd.DataFrame(results)

total_tests = len(results_df)

passed_tests = int(
    (results_df["Status"] == "PASS").sum()
)

failed_tests = int(
    (results_df["Status"] == "FAIL").sum()
)

success_rate = round(
    passed_tests / total_tests * 100,
    2
)

official_passed = int(
    (results_df.iloc[:7]["Status"] == "PASS").sum()
)

summary_df = pd.DataFrame({
    "Metric": [
        "Project Name",
        "Testing Date",
        "Total Test Cases",
        "Official Acceptance Tests",
        "Official Tests Passed",
        "Additional Validation Tests",
        "Passed Tests",
        "Failed Tests",
        "Success Rate",
        "Overall Status"
    ],

    "Result": [
        "ShopSphere E-Commerce Integration",
        datetime.now().strftime("%d-%m-%Y %H:%M"),
        total_tests,
        7,
        official_passed,
        5,
        passed_tests,
        failed_tests,
        f"{success_rate}%",
        "PASS" if failed_tests == 0 else "FAIL"
    ]
})

# ==========================================
# 5. SAVE CSV REPORT
# ==========================================

results_df.to_csv(
    TESTING / "Validation_Results.csv",
    index=False
)

# ==========================================
# 6. GENERATE EXCEL TEST REPORT
# ==========================================

report_path = TESTING / "Acceptance_Test_Report.xlsx"

with pd.ExcelWriter(
    report_path,
    engine="openpyxl"
) as writer:

    summary_df.to_excel(
        writer,
        sheet_name="Test Summary",
        index=False
    )

    results_df.iloc[:7].to_excel(
        writer,
        sheet_name="Acceptance Tests",
        index=False
    )

    results_df.iloc[7:].to_excel(
        writer,
        sheet_name="Additional Tests",
        index=False
    )

    results_df.to_excel(
        writer,
        sheet_name="Complete Results",
        index=False
    )

    results_df[
        results_df["Status"] == "FAIL"
    ].to_excel(
        writer,
        sheet_name="Failed Tests",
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
            ].width = min(width + 5, 85)

        for row in sheet.iter_rows(min_row=2):

            for cell in row:

                if cell.value == "PASS":

                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor="C6EFCE"
                    )

                    cell.font = Font(
                        bold=True,
                        color="006100"
                    )

                elif cell.value == "FAIL":

                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor="FFC7CE"
                    )

                    cell.font = Font(
                        bold=True,
                        color="9C0006"
                    )

# ==========================================
# 7. FINAL TESTING RESULTS
# ==========================================

print("\n" + "=" * 70)
print("FINAL ACCEPTANCE TESTING SUMMARY")
print("=" * 70)

print("Total test cases:", total_tests)
print("Official acceptance tests passed:", official_passed)
print("Passed tests:", passed_tests)
print("Failed tests:", failed_tests)
print("Success rate:", f"{success_rate}%")

if failed_tests == 0:

    print("\nALL AUTOMATED TESTS PASSED")

else:

    print("\nSOME TESTS REQUIRE INVESTIGATION")

    print(
        results_df[
            results_df["Status"] == "FAIL"
        ].to_string(index=False)
    )

print("\nGenerated Reports:")
print("12_Testing/Acceptance_Test_Report.xlsx")
print("12_Testing/Validation_Results.csv")

print("=" * 70)

if failed_tests > 0:
    raise SystemExit(1)