# ==========================================
# SHOPSPHERE - INCREMENTAL DATA LOADING
# Acceptance Test Case 07
# ==========================================

import pandas as pd
import sqlite3
from pathlib import Path
from openpyxl.styles import Font, PatternFill

# ==========================================
# 1. PROJECT FOLDERS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CLEAN = BASE_DIR / "02_Cleaned_Data"
INCREMENTAL = BASE_DIR / "13_Incremental_Loading"
REPORTS = BASE_DIR / "07_Reports"

INCREMENTAL.mkdir(exist_ok=True)
REPORTS.mkdir(exist_ok=True)

DATABASE = INCREMENTAL / "incremental_orders.db"

print("=" * 65)
print("SHOPSPHERE - INCREMENTAL DATA LOADING")
print("=" * 65)

# ==========================================
# 2. LOAD EXISTING CLEANED ORDERS
# ==========================================

existing_orders = pd.read_csv(
    CLEAN / "cleaned_orders.csv"
)

customers = pd.read_csv(
    CLEAN / "cleaned_customers.csv"
)

products = pd.read_csv(
    CLEAN / "cleaned_products.csv"
)

print("\nSTEP 1 - EXISTING DATA")

print("Existing source orders:", len(existing_orders))
print("Available customers:", len(customers))
print("Available products:", len(products))

assert existing_orders["order_id"].is_unique

# ==========================================
# 3. CREATE DATABASE CONNECTION
# ==========================================

connection = sqlite3.connect(DATABASE)

connection.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    order_date TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    order_status TEXT NOT NULL,
    source_system TEXT NOT NULL,
    customer_mapping_status TEXT,
    product_mapping_status TEXT,
    order_amount REAL NOT NULL
)
""")

columns = [
    "order_id",
    "customer_id",
    "product_id",
    "order_date",
    "quantity",
    "unit_price",
    "order_status",
    "source_system",
    "customer_mapping_status",
    "product_mapping_status",
    "order_amount"
]

count = connection.execute(
    "SELECT COUNT(*) FROM orders"
).fetchone()[0]

# Initial load happens only once
if count == 0:

    existing_orders[columns].to_sql(
        "orders",
        connection,
        if_exists="append",
        index=False
    )

    print("Initial database load completed")

else:

    print("Existing database detected")
    print("Historical reload skipped")

connection.commit()

before_count = connection.execute(
    "SELECT COUNT(*) FROM orders"
).fetchone()[0]

print("Current database records:", before_count)

# ==========================================
# 4. GENERATE TEST INCOMING ORDERS
# ==========================================

incoming_path = INCREMENTAL / "incoming_orders.csv"

# Create test batch only once
if not incoming_path.exists():

    # Generate 50 new orders
    new_orders = existing_orders.iloc[:50].copy()

    new_orders["order_id"] = [
        f"INC{i:05d}"
        for i in range(1, 51)
    ]

    new_orders["order_date"] = "2026-01-01"
    new_orders["order_status"] = "Processing"

    # Update 10 existing orders
    updated_orders = existing_orders.iloc[50:60].copy()

    updated_orders["quantity"] = (
        updated_orders["quantity"] + 1
    )

    updated_orders["order_amount"] = (
        updated_orders["quantity"]
        * updated_orders["unit_price"]
    ).round(2)

    # Keep 5 records unchanged
    unchanged_orders = existing_orders.iloc[60:65].copy()

    incoming_orders = pd.concat(
        [
            new_orders,
            updated_orders,
            unchanged_orders
        ],
        ignore_index=True
    )

    incoming_orders[columns].to_csv(
        incoming_path,
        index=False
    )

# Load incoming batch
incoming = pd.read_csv(incoming_path)

print("\nSTEP 2 - INCOMING DATA")

print("Incoming records:", len(incoming))
print("Incoming file:", incoming_path.name)

# ==========================================
# 5. VALIDATE INCOMING DATA
# ==========================================

assert incoming["order_id"].notna().all()
assert incoming["order_id"].is_unique

assert incoming["customer_id"].isin(
    customers["customer_id"]
).all()

assert incoming["product_id"].isin(
    products["product_id"]
).all()

assert (incoming["quantity"] > 0).all()
assert (incoming["quantity"] % 1 == 0).all()
assert (incoming["unit_price"] > 0).all()

assert incoming["order_date"].notna().all()

pd.to_datetime(
    incoming["order_date"],
    format="%Y-%m-%d",
    errors="raise"
)

calculated_amount = (
    incoming["quantity"] * incoming["unit_price"]
).round(2)

assert (
    calculated_amount - incoming["order_amount"]
).abs().lt(0.01).all()

print("Incoming data validation successful")

# ==========================================
# 6. INCREMENTAL LOADING FUNCTION
# ==========================================

def process_batch(connection, incoming):

    inserted = []
    updated = []
    skipped = []

    insert_query = """
        INSERT INTO orders (
            order_id,
            customer_id,
            product_id,
            order_date,
            quantity,
            unit_price,
            order_status,
            source_system,
            customer_mapping_status,
            product_mapping_status,
            order_amount
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    update_query = """
        UPDATE orders
        SET customer_id = ?,
            product_id = ?,
            order_date = ?,
            quantity = ?,
            unit_price = ?,
            order_status = ?,
            source_system = ?,
            customer_mapping_status = ?,
            product_mapping_status = ?,
            order_amount = ?
        WHERE order_id = ?
    """

    with connection:

        for record in incoming[columns].to_dict(
            orient="records"
        ):

            order_id = record["order_id"]

            existing = connection.execute(
                """
                SELECT order_id,
                       customer_id,
                       product_id,
                       order_date,
                       quantity,
                       unit_price,
                       order_status,
                       source_system,
                       customer_mapping_status,
                       product_mapping_status,
                       order_amount
                FROM orders
                WHERE order_id = ?
                """,
                (order_id,)
            ).fetchone()

            values = tuple(
                record[column] for column in columns
            )

            # CASE 1 - New order
            if existing is None:

                connection.execute(
                    insert_query,
                    values
                )

                inserted.append(record)

            # CASE 2 - Updated order
            elif existing != values:

                connection.execute(
                    update_query,
                    values[1:] + (order_id,)
                )

                updated.append(record)

            # CASE 3 - No changes
            else:

                skipped.append(record)

    return inserted, updated, skipped


# ==========================================
# 7. EXECUTE INCREMENTAL LOADING
# ==========================================

inserted, updated, skipped = process_batch(
    connection,
    incoming
)

after_count = connection.execute(
    "SELECT COUNT(*) FROM orders"
).fetchone()[0]

print("\nSTEP 3 - INCREMENTAL PROCESSING")

print("Records before processing:", before_count)
print("New records inserted:", len(inserted))
print("Existing records updated:", len(updated))
print("Unchanged records skipped:", len(skipped))
print("Records after processing:", after_count)

# ==========================================
# 8. VALIDATE RECORD COUNTS
# ==========================================

assert after_count == before_count + len(inserted)

assert len(incoming) == (
    len(inserted)
    + len(updated)
    + len(skipped)
)

duplicate_count = connection.execute(
    """
    SELECT COUNT(*) - COUNT(DISTINCT order_id)
    FROM orders
    """
).fetchone()[0]

assert duplicate_count == 0

print("\nSTEP 4 - RECORD VALIDATION")

print("Record count verification: PASSED")
print("Duplicate records:", duplicate_count)
print("Duplicate prevention: PASSED")

# ==========================================
# 9. REPROCESS SAME BATCH
# ==========================================

# This checks whether processing the same
# batch again creates duplicate records.

second_insert, second_update, second_skip = (
    process_batch(connection, incoming)
)

second_count = connection.execute(
    "SELECT COUNT(*) FROM orders"
).fetchone()[0]

assert len(second_insert) == 0
assert len(second_update) == 0
assert len(second_skip) == len(incoming)
assert second_count == after_count

print("\nSTEP 5 - REPROCESSING TEST")

print("Records inserted again:", len(second_insert))
print("Records updated again:", len(second_update))
print("Records skipped:", len(second_skip))
print("Final record count:", second_count)
print("Idempotency test: PASSED")

# ==========================================
# 10. EXPORT RESULTS
# ==========================================

final_orders = pd.read_sql_query(
    "SELECT * FROM orders ORDER BY order_id",
    connection
)

inserted_df = pd.DataFrame(
    inserted,
    columns=columns
)

updated_df = pd.DataFrame(
    updated,
    columns=columns
)

skipped_df = pd.DataFrame(
    skipped,
    columns=columns
)

# Preserve each execution separately
run_number = 1

while (INCREMENTAL / f"Run_{run_number:02d}").exists():
    run_number += 1

RUN_DIR = INCREMENTAL / f"Run_{run_number:02d}"

RUN_DIR.mkdir()

inserted_df.to_csv(
    RUN_DIR / "inserted_orders.csv",
    index=False
)

updated_df.to_csv(
    RUN_DIR / "updated_orders.csv",
    index=False
)

skipped_df.to_csv(
    RUN_DIR / "skipped_orders.csv",
    index=False
)

final_orders.to_csv(
    RUN_DIR / "final_updated_orders.csv",
    index=False
)

# ==========================================
# 11. GENERATE EXCEL REPORT
# ==========================================

summary = pd.DataFrame({
    "Metric": [
        "Existing Records",
        "Incoming Records",
        "Inserted Records",
        "Updated Records",
        "Skipped Records",
        "Final Records",
        "Duplicate Records",
        "Second Run Inserts",
        "Second Run Updates",
        "Second Run Skipped",
        "Second Run Final Count"
    ],

    "Count": [
        before_count,
        len(incoming),
        len(inserted),
        len(updated),
        len(skipped),
        after_count,
        duplicate_count,
        len(second_insert),
        len(second_update),
        len(second_skip),
        second_count
    ]
})

test_results = pd.DataFrame({
    "Test Case": [
        "Record Count Validation",
        "Incoming Record Validation",
        "Duplicate Prevention",
        "Idempotency Test",
        "Customer Reference Validation",
        "Product Reference Validation"
    ],

    "Result": [
        "PASSED",
        "PASSED",
        "PASSED",
        "PASSED",
        "PASSED",
        "PASSED"
    ]
})

report_path = (
    REPORTS /
    f"Incremental_Loading_Report_Run_{run_number:02d}.xlsx"
)

with pd.ExcelWriter(
    report_path,
    engine="openpyxl"
) as writer:

    summary.to_excel(
        writer,
        sheet_name="Loading Summary",
        index=False
    )

    inserted_df.to_excel(
        writer,
        sheet_name="Inserted Orders",
        index=False
    )

    updated_df.to_excel(
        writer,
        sheet_name="Updated Orders",
        index=False
    )

    skipped_df.to_excel(
        writer,
        sheet_name="Skipped Orders",
        index=False
    )

    test_results.to_excel(
        writer,
        sheet_name="Validation Results",
        index=False
    )

    for sheet in writer.book.worksheets:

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

        for column in sheet.columns:

            width = max(
                len(str(cell.value))
                if cell.value is not None else 0
                for cell in column
            )

            sheet.column_dimensions[
                column[0].column_letter
            ].width = min(width + 5, 60)

        for row in sheet.iter_rows(min_row=2):

            for cell in row:

                if cell.value == "PASSED":

                    cell.fill = PatternFill(
                        fill_type="solid",
                        fgColor="C6EFCE"
                    )

# Close database connection
connection.close()

# ==========================================
# 12. FINAL SUMMARY
# ==========================================

print("\n" + "=" * 65)
print("INCREMENTAL LOADING SUMMARY")
print("=" * 65)

print(summary.to_string(index=False))

print("\n" + "=" * 65)
print("INCREMENTAL LOADING COMPLETED SUCCESSFULLY")
print("=" * 65)

print("Database:", DATABASE.name)
print("Output folder:", RUN_DIR.name)
print("Excel report:", report_path.name)
print("All programmed validation tests passed")