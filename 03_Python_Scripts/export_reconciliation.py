import mysql.connector
import csv
from getpass import getpass

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password=getpass("Enter MySQL password: "),
    database="shopsphere_ecommerce_db"
)

cursor = connection.cursor()

cursor.execute("SELECT COUNT(*) FROM orders")
order_count = cursor.fetchone()[0]

if order_count == 0:
    print("No orders loaded yet. Waiting for cleaned data.")

else:
    cursor.execute("SELECT * FROM vw_reconciliation_report")

    columns = [column[0] for column in cursor.description]
    records = cursor.fetchall()

    with open("reconciliation_report.csv", "w",
              newline="", encoding="utf-8-sig") as file:

        writer = csv.writer(file)
        writer.writerow(columns)
        writer.writerows(records)

    print("Reconciliation report generated successfully!")
    print("Total issues detected:", len(records))

cursor.close()
connection.close()