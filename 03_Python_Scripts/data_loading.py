import csv
import mysql.connector
from pathlib import Path
from getpass import getpass

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "02_Cleaned_Data"

if not DATA_DIR.exists():
    DATA_DIR = BASE_DIR.parent / "02_Cleaned_Data"
def read_csv(filename):
    with open(DATA_DIR / filename, encoding="utf-8-sig",
              newline="") as file:
        return list(csv.DictReader(file))

def values(row, columns):
    return tuple(row[col] or None for col in columns)

customers = read_csv("cleaned_customers.csv")
products = read_csv("cleaned_products.csv")
orders = read_csv("cleaned_orders.csv")
payments = read_csv("cleaned_payments.csv")
deliveries = read_csv("cleaned_deliveries.csv")

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass("Enter MySQL password: "),
    database="shopsphere_ecommerce_db",
    autocommit=False
)

cursor = connection.cursor()

def insert_records(table, columns, records):
    placeholders = ", ".join(["%s"] * len(columns))

    query = (
        f"INSERT INTO {table} "
        f"({', '.join(columns)}) "
        f"VALUES ({placeholders})"
    )

    cursor.executemany(query, records)
    print(f"{table}: {cursor.rowcount} records inserted")

expected = {
    "customers": 499,
    "products": 100,
    "orders": 1987,
    "order_items": 1987,
    "payments": 1939,
    "deliveries": 1840
}

try:
    print("\nConnected to MySQL successfully!")

    # Prevent duplicate loading
    for table in expected:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")

        if cursor.fetchone()[0] != 0:
            raise RuntimeError(
                f"{table} already contains data. Loading stopped."
            )

    # 1. Load customers
    columns = [
        "customer_id", "customer_name", "email",
        "mobile_number", "city", "registration_date"
    ]

    insert_records(
        "customers", columns,
        [values(r, columns) for r in customers]
    )

    # 2. Load products
    columns = [
        "product_id", "product_name", "category",
        "brand", "unit_price", "stock_quantity"
    ]

    insert_records(
        "products", columns,
        [values(r, columns) for r in products]
    )

    # 3. Load orders
    insert_records(
        "orders",
        ["order_id", "source_order_id", "customer_id",
         "order_date", "order_status", "source_system"],
        [
            (
                r["order_id"],
                r["order_id"],
                r["customer_id"],
                r["order_date"],
                r["order_status"],
                r["source_system"]
            )
            for r in orders
        ]
    )

    # 4. Load order items
    insert_records(
        "order_items",
        ["order_id", "line_number", "product_id",
         "quantity", "unit_price"],
        [
            (
                r["order_id"],
                1,
                r["product_id"],
                int(r["quantity"]),
                r["unit_price"]
            )
            for r in orders
        ]
    )

    # 5. Load payments
    insert_records(
        "payments",
        ["payment_id", "order_id", "order_reference",
         "payment_date", "payment_method",
         "payment_amount", "payment_status"],
        [
            (
                r["payment_id"],
                r["order_reference"],
                r["order_reference"],
                r["payment_date"],
                r["payment_method"],
                r["payment_amount"],
                r["payment_status"]
            )
            for r in payments
        ]
    )

    # 6. Load deliveries
    insert_records(
        "deliveries",
        ["delivery_id", "order_id", "order_reference",
         "courier_partner", "dispatch_date",
         "delivery_date", "delivery_status"],
        [
            (
                r["delivery_id"],
                r["order_reference"],
                r["order_reference"],
                r["courier_partner"],
                r["dispatch_date"] or None,
                r["delivery_date"] or None,
                r["delivery_status"]
            )
            for r in deliveries
        ]
    )

    # Validate record counts before committing
    total = 0

    for table, expected_count in expected.items():
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]

        if count != expected_count:
            raise RuntimeError(
                f"{table}: Expected {expected_count}, got {count}"
            )

        total += count

    connection.commit()

    print("\nAll datasets loaded successfully!")
    print("Total records:", total)
    print("Database validation passed!")

except Exception as error:
    connection.rollback()
    print("\nLoading failed:", error)
    print("Changes rolled back.")

finally:
    cursor.close()
    connection.close()