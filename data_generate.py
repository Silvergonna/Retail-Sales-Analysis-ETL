import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
import numpy as np

fake = Faker()

# Record sizes
NUM_CUSTOMERS = 50000
NUM_PRODUCTS = 50000
NUM_STORES = 50000
NUM_SALES = 50000

# --- Customers ---
customers = []
for i in range(1, NUM_CUSTOMERS+1):
    email = fake.email() if random.random() > 0.02 else None  # inject nulls in ~2%
    phone = fake.phone_number() if random.random() > 0.02 else None
    customers.append([
        i,
        fake.name(),
        random.choice(["Male", "Female", "Other"]),
        random.randint(18, 70),
        email,
        phone,
        fake.city(),
        fake.country()
    ])

customers_df = pd.DataFrame(customers, columns=[
    "customer_id", "name", "gender", "age", "email", "phone", "city", "country"
])

# --- Products ---
product_categories = ["Electronics", "Clothing", "Home & Kitchen", "Sports", "Toys", "Books"]
products = []
for i in range(1, NUM_PRODUCTS+1):
    price = round(random.uniform(10, 2000), 2)
    cost = round(price * random.uniform(0.5, 0.9), 2)
    if random.random() < 0.02:  # inject nulls in ~2%
        cost = None
    products.append([
        i,
        fake.word().capitalize(),
        random.choice(product_categories),
        price,
        cost,
        fake.date_between(start_date="-3y", end_date="today")
    ])

products_df = pd.DataFrame(products, columns=[
    "product_id", "product_name", "category", "price", "cost", "launch_date"
])

# --- Stores ---
stores = []
for i in range(1, NUM_STORES+1):
    store_name = f"Store_{random.randint(1, NUM_STORES//2)}" if random.random() < 0.02 else f"Store_{i}"  # intentional dupes
    stores.append([
        i,
        store_name,
        fake.city(),
        random.choice(["Small", "Medium", "Large"]),
        fake.name()
    ])

stores_df = pd.DataFrame(stores, columns=[
    "store_id", "store_name", "location", "store_size", "manager"
])

# --- Sales ---
sales = []
for i in range(1, NUM_SALES+1):
    customer_id = random.randint(1, NUM_CUSTOMERS)
    product_id = random.randint(1, NUM_PRODUCTS)
    store_id = random.randint(1, NUM_STORES)
    quantity = random.randint(1, 5)
    price = float(products_df.loc[product_id-1, "price"])
    total = round(price * quantity, 2)
    # Introduce inconsistent format: sometimes store sale_date as string
    sale_date = fake.date_between(start_date="-1y", end_date="today")
    if random.random() < 0.02:
        sale_date = sale_date.strftime("%d/%m/%Y")  # string format
    sales.append([
        i,
        customer_id,
        product_id,
        store_id,
        sale_date,
        quantity,
        price,
        total
    ])

sales_df = pd.DataFrame(sales, columns=[
    "sale_id", "customer_id", "product_id", "store_id", "sale_date", "quantity", "unit_price", "total"
])

# --- Save RAW data (with nulls, duplicates, inconsistent formats) ---
customers_df.to_csv("C:\\Junaid Aroha\\Aroha_task\\ETL_Task\\Retail_sales_analysis\\source\\customers.csv", index=False)
products_df.to_csv("C:\\Junaid Aroha\\Aroha_task\\ETL_Task\\Retail_sales_analysis\\source\\products.csv", index=False)
stores_df.to_csv("C:\\Junaid Aroha\\Aroha_task\\ETL_Task\\Retail_sales_analysis\\source\\stores.csv", index=False)
sales_df.to_csv("C:\\Junaid Aroha\\Aroha_task\\ETL_Task\\Retail_sales_analysis\\source\\sales.csv", index=False)

print("Raw datasets created with injected nulls, duplicates, and inconsistent formats.")
