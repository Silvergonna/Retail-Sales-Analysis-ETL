from sqlalchemy import types as sqltypes

# Customers
customers_dtype = {
    "customer_id": sqltypes.Integer,
    "name": sqltypes.VARCHAR(255),
    "gender": sqltypes.VARCHAR(20),
    "age": sqltypes.Integer,
    "email": sqltypes.VARCHAR(255),
    "phone": sqltypes.VARCHAR(50),
    "city": sqltypes.VARCHAR(100),
    "country": sqltypes.VARCHAR(100),
}

# Products
products_dtype = {
    "product_id": sqltypes.Integer,
    "product_name": sqltypes.VARCHAR(255),
    "category": sqltypes.VARCHAR(100),
    "price": sqltypes.DECIMAL(10,2),
    "cost": sqltypes.DECIMAL(10,2),
    "launch_date": sqltypes.Date,
}

# Stores
stores_dtype = {
    "store_id": sqltypes.Integer,
    "store_name": sqltypes.VARCHAR(255),
    "location": sqltypes.VARCHAR(100),
    "store_size": sqltypes.VARCHAR(20),
    "manager": sqltypes.VARCHAR(255),
}

# Sales
sales_dtype = {
    "sale_id": sqltypes.Integer,
    "customer_id": sqltypes.Integer,
    "product_id": sqltypes.Integer,
    "store_id": sqltypes.Integer,
    "sale_date": sqltypes.VARCHAR(50),
    "quantity": sqltypes.Integer,
    "unit_price": sqltypes.DECIMAL(10,2),
    "total": sqltypes.DECIMAL(12,2),
}
