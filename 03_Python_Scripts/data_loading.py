"""Load the agreed Day 3 cleaned snapshot into the existing MySQL schema."""
import csv
from pathlib import Path
from getpass import getpass
import mysql.connector

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "02_Cleaned_Data"
if not DATA_DIR.exists():
    DATA_DIR = BASE_DIR.parent / "02_Cleaned_Data"

EXPECTED = {
    "customers": 499,
    "products": 100,
    "orders": 1987,
    "order_items": 1987,
    "payments": 1939,
    "deliveries": 1840,
}

def read_csv(filename):
    with open(DATA_DIR / filename, encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def table_counts(cursor):
    # Fixed query: no table names or SQL fragments are interpolated.
    cursor.execute("""
        SELECT 'customers' AS table_name, COUNT(*) FROM customers
        UNION ALL
        SELECT 'products', COUNT(*) FROM products
        UNION ALL
        SELECT 'orders', COUNT(*) FROM orders
        UNION ALL
        SELECT 'order_items', COUNT(*) FROM order_items
        UNION ALL
        SELECT 'payments', COUNT(*) FROM payments
        UNION ALL
        SELECT 'deliveries', COUNT(*) FROM deliveries
    """)
    return dict(cursor.fetchall())

def load():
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
    try:
        print("\nConnected to MySQL successfully!")
        existing = table_counts(cursor)
        occupied = [name for name, count in existing.items() if count]
        if occupied:
            connection.rollback()
            print("Loading stopped: existing records detected.")
            print("Nonempty tables:", ", ".join(occupied))
            print("Changes rolled back. Existing data preserved.")
            return

        # Fixed SQL statements; only data values are supplied as parameters.
        cursor.executemany("""
            INSERT INTO customers
                (customer_id, customer_name, email, mobile_number, city,
                 registration_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, [
            (r["customer_id"], r["customer_name"], r["email"] or None,
             r["mobile_number"] or None, r["city"] or None,
             r["registration_date"] or None)
            for r in customers
        ])
        print("customers:", cursor.rowcount, "records inserted")

        cursor.executemany("""
            INSERT INTO products
                (product_id, product_name, category, brand, unit_price,
                 stock_quantity)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, [
            (r["product_id"], r["product_name"], r["category"] or None,
             r["brand"] or None, r["unit_price"], int(r["stock_quantity"]))
            for r in products
        ])
        print("products:", cursor.rowcount, "records inserted")

        cursor.executemany("""
            INSERT INTO orders
                (order_id, source_order_id, customer_id, order_date,
                 order_status, source_system)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, [
            (r["order_id"], r["order_id"], r["customer_id"], r["order_date"],
             r["order_status"], r["source_system"])
            for r in orders
        ])
        print("orders:", cursor.rowcount, "records inserted")

        cursor.executemany("""
            INSERT INTO order_items
                (order_id, line_number, product_id, quantity, unit_price)
            VALUES (%s, %s, %s, %s, %s)
        """, [
            (r["order_id"], 1, r["product_id"], int(r["quantity"]),
             r["unit_price"])
            for r in orders
        ])
        print("order_items:", cursor.rowcount, "records inserted")

        cursor.executemany("""
            INSERT INTO payments
                (payment_id, order_id, order_reference, payment_date,
                 payment_method, payment_amount, payment_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, [
            (r["payment_id"], r["order_reference"], r["order_reference"],
             r["payment_date"] or None, r["payment_method"] or None,
             r["payment_amount"], r["payment_status"])
            for r in payments
        ])
        print("payments:", cursor.rowcount, "records inserted")

        cursor.executemany("""
            INSERT INTO deliveries
                (delivery_id, order_id, order_reference, courier_partner,
                 dispatch_date, delivery_date, delivery_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, [
            (r["delivery_id"], r["order_reference"], r["order_reference"],
             r["courier_partner"] or None, r["dispatch_date"] or None,
             r["delivery_date"] or None, r["delivery_status"] or None)
            for r in deliveries
        ])
        print("deliveries:", cursor.rowcount, "records inserted")

        observed = table_counts(cursor)
        if observed != EXPECTED:
            raise RuntimeError(
                f"Record count mismatch. Expected {EXPECTED}, got {observed}"
            )

        connection.commit()
        print("\nAll datasets loaded successfully!")
        print("Total records:", sum(observed.values()))
        print("Database validation passed!")
    except Exception:
        connection.rollback()
        print("Loading failed. Changes rolled back.")
        raise
    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    load()
