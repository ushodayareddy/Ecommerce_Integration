# ==========================================
# SHOPSPHERE E-COMMERCE DATA GENERATION
# Day 03 - Data Integration Hackathon
# ==========================================

import pandas as pd
import random
from pathlib import Path
from datetime import date, timedelta
from faker import Faker

# Generate fictional customer names
fake = Faker("en_IN")

# Generate consistent data every time
random.seed(42)
Faker.seed(42)

# Identify project folders
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DATA = BASE_DIR / "01_Raw_Data"
DOCUMENTATION = BASE_DIR / "11_Documentation"

RAW_DATA.mkdir(exist_ok=True)
DOCUMENTATION.mkdir(exist_ok=True)

print("Starting dataset generation...")

# ==========================================
# 1. GENERATE CUSTOMER DATA
# ==========================================

customers = []

cities = [
    "Hyderabad",
    "Bangalore",
    "Chennai",
    "Tirupati",
    "Mumbai",
    "Delhi",
    "Pune",
    "Kolkata"
]

for i in range(1, 500):

    customers.append({
        "customer_id": f"CUST{i:04d}",
        "customer_name": fake.name(),
        "email": f"customer{i}@example.com",
        "mobile_number": f"90000{i:05d}",
        "city": random.choice(cities),
        "registration_date": "2024-01-01"
    })

# Introduce missing values
customers[5]["email"] = None
customers[10]["city"] = None

# Shared mobile number for matching test
customers[3]["mobile_number"] = customers[2]["mobile_number"]

# Add duplicate customer
customers.append(customers[0].copy())

customers_df = pd.DataFrame(customers)

# ==========================================
# 2. GENERATE PRODUCT DATA
# ==========================================

products = []
product_mapping = []

categories = {
    "Electronics": [
        "Laptop", "Mobile", "Headphones", "Keyboard"
    ],
    "Fashion": [
        "Shirt", "Jeans", "Shoes", "Jacket"
    ],
    "Home Appliances": [
        "Mixer", "Fan", "Iron Box", "Cooler"
    ],
    "Sports": [
        "Cricket Bat", "Football", "Yoga Mat"
    ],
    "Accessories": [
        "Watch", "Wallet", "Backpack"
    ]
}

brands = [
    "Nova",
    "Prime",
    "Urban",
    "Elite",
    "Smart"
]

for i in range(100):

    category = random.choice(list(categories.keys()))
    product_name = random.choice(categories[category])

    product_id = f"PROD{101+i}"
    item_code = f"ITEM{501+i}"

    products.append({
        "product_id": product_id,
        "product_name": f"{product_name} {i+1}",
        "category": category,
        "brand": random.choice(brands),
        "unit_price": random.randrange(500, 20001, 50),
        "stock_quantity": random.randint(1, 200)
    })

    product_mapping.append({
        "product_id": product_id,
        "item_code": item_code
    })

# Fixed price for payment mismatch test
products[0]["unit_price"] = 2500

products_df = pd.DataFrame(products)
mapping_df = pd.DataFrame(product_mapping)

# ==========================================
# 3. GENERATE WEBSITE AND MOBILE ORDERS
# ==========================================

website_orders = []
mobile_orders = []
all_orders = []

start_date = date(2025, 1, 1)

statuses = [
    "Delivered",
    "Delivered",
    "Delivered",
    "Delivered",
    "Shipped",
    "Cancelled",
    "Returned"
]

for i in range(1998):

    customer = random.choice(customers[:499])
    product_index = random.randint(0, 99)

    quantity = random.randint(1, 5)

    order_date = start_date + timedelta(
        days=random.randint(0, 364)
    )

    status = random.choice(statuses)

    # Special testing scenarios
    if i == 0:
        product_index = 0
        quantity = 2
        status = "Delivered"

    if i in [1, 2]:
        status = "Cancelled"

    if i == 1850:
        status = "Shipped"

    product = products[product_index]
    price = product["unit_price"]

    # Website orders
    if i < 999:

        order_id = f"WEB{i+1:04d}"

        website_orders.append({
            "website_order_id": order_id,
            "customer_id": customer["customer_id"],
            "product_id": product["product_id"],
            "order_date": order_date.strftime("%Y-%m-%d"),
            "quantity": quantity,
            "unit_price": price,
            "order_status": status
        })

    # Mobile application orders
    else:

        order_id = f"MOB{i-998:04d}"

        mobile_orders.append({
            "mobile_order_id": order_id,
            "customer_mobile": "+91 " + customer["mobile_number"],
            "item_code": product_mapping[product_index]["item_code"],
            "purchase_date": order_date.strftime("%d/%m/%Y"),
            "item_quantity": quantity,
            "selling_price": price,
            "status": status
        })

    all_orders.append({
        "order_id": order_id,
        "order_date": order_date,
        "amount": quantity * price,
        "status": status
    })

# Introduce intentional data errors
website_orders[5]["customer_id"] = None
website_orders[10]["quantity"] = -2
website_orders[15]["product_id"] = "PROD9999"

mobile_orders[5]["customer_mobile"] = None
mobile_orders[10]["selling_price"] = -500
mobile_orders[15]["item_code"] = "ITEM9999"

# Customer matching test cases
mobile_orders[0]["customer_mobile"] = (
    "+91 " + customers[0]["mobile_number"]
)

mobile_orders[1]["customer_mobile"] = (
    "+91 " + customers[2]["mobile_number"]
)

# Add duplicate orders
website_orders.append(website_orders[20].copy())
mobile_orders.append(mobile_orders[20].copy())

website_df = pd.DataFrame(website_orders)
mobile_df = pd.DataFrame(mobile_orders)

# ==========================================
# 4. GENERATE PAYMENT DATA
# ==========================================

payments = []

payment_methods = [
    "UPI",
    "Credit Card",
    "Debit Card",
    "Net Banking"
]

for i, order in enumerate(all_orders[:1949]):

    amount = order["amount"]

    payment_status = "Success"

    if order["status"] == "Cancelled":
        payment_status = "Failed"

    # Payment mismatch
    if i == 0:
        amount = 4500

    # Cancelled order with successful payment
    if i == 1:
        payment_status = "Success"

    # Additional amount mismatches
    if i in [25, 50, 75, 100]:
        amount = amount - 100

    payments.append({
        "payment_id": f"PAY{i+1:04d}",
        "order_reference": order["order_id"],
        "payment_date": order["order_date"].strftime("%Y-%m-%d"),
        "payment_method": random.choice(payment_methods),
        "payment_amount": amount,
        "payment_status": payment_status
    })

# Payment without matching order
payments.append({
    "payment_id": "PAY1950",
    "order_reference": "UNKNOWN001",
    "payment_date": "2025-06-15",
    "payment_method": "UPI",
    "payment_amount": 1500,
    "payment_status": "Success"
})

payments_df = pd.DataFrame(payments)

# ==========================================
# 5. GENERATE DELIVERY DATA
# ==========================================

deliveries = []

courier_partners = [
    "Blue Dart",
    "Delhivery",
    "DTDC",
    "Ecom Express"
]

for i, order in enumerate(all_orders[:1850]):

    delivery_status = order["status"]

    # Cancelled order marked as delivered
    if i == 2:
        delivery_status = "Delivered"

    dispatch_date = order["order_date"] + timedelta(days=1)
    delivery_date = order["order_date"] + timedelta(days=4)

    if delivery_status == "Cancelled":
        dispatch_date = None
        delivery_date = None

    elif delivery_status == "Shipped":
        delivery_date = None

    deliveries.append({
        "delivery_id": f"DEL{i+1:04d}",
        "order_reference": order["order_id"],
        "courier_partner": random.choice(courier_partners),
        "dispatch_date": dispatch_date,
        "delivery_date": delivery_date,
        "delivery_status": delivery_status
    })

deliveries_df = pd.DataFrame(deliveries)

# ==========================================
# 6. SAVE ALL DATASETS
# ==========================================

datasets = {
    "website_orders.csv": website_df,
    "mobile_orders.csv": mobile_df,
    "customers.csv": customers_df,
    "products.csv": products_df,
    "payments.csv": payments_df,
    "deliveries.csv": deliveries_df
}

print("\nDATASET GENERATION REPORT")
print("=" * 50)

total_records = 0

for filename, dataframe in datasets.items():

    file_path = RAW_DATA / filename

    dataframe.to_csv(file_path, index=False)

    # Verify saved CSV file
    saved_data = pd.read_csv(file_path)

    assert len(saved_data) == len(dataframe)

    print(f"{filename:<25} {len(dataframe):>6,} records")

    total_records += len(dataframe)

# Save product mapping separately
mapping_df.to_csv(
    DOCUMENTATION / "product_mapping.csv",
    index=False
)

# Validate total records
assert total_records == 6400

print("=" * 50)
print(f"Total datasets generated: {len(datasets)}")
print(f"Total records generated: {total_records:,}")
print("Product mapping records: 100")
print("Dataset validation successful!")
print("All datasets generated successfully!")