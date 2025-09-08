-- =====================================
-- STAGING TABLES (Raw Data Load)
-- =====================================

CREATE TABLE stg_customers (
    customer_id   INT,
    name          VARCHAR(255),
    gender        VARCHAR(20),
    age           INT,
    email         VARCHAR(255),
    phone         VARCHAR(50),
    city          VARCHAR(100),
    country       VARCHAR(100)
);
select COUNT(*) from stg_customers;
CREATE TABLE stg_products (
    product_id    INT,
    product_name  VARCHAR(255),
    category      VARCHAR(100),
    price         DECIMAL(10,2),
    cost          DECIMAL(10,2),
    launch_date   DATE
);
select * from stg_products;stg_stores
CREATE TABLE stg_stores (
    store_id      INT,
    store_name    VARCHAR(255),
    location      VARCHAR(100),
    store_size    VARCHAR(20),
    manager       VARCHAR(255)
); 
Drop table stg_stores;

CREATE TABLE stg_sales (
    sale_id       INT,
    customer_id   INT,
    product_id    INT,
    store_id      INT,
    sale_date     VARCHAR(50),  -- raw format (date or inconsistent string)
    quantity      INT,
    unit_price    DECIMAL(10,2),
    total         DECIMAL(12,2)
);

-- =====================================
-- DIMENSION TABLES
-- =====================================
CREATE TABLE dim_customer (
    sk_customer_id  INT AUTO_INCREMENT PRIMARY KEY,
    customer_id   INT,
    name          VARCHAR(255),
    gender        VARCHAR(20),
    age           INT,
    email         VARCHAR(255),
    phone         VARCHAR(50),
    city          VARCHAR(100),
    country       VARCHAR(100),
    dw_create_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
select * from dim_customer;

CREATE TABLE dim_product (
    sk_product_id   INT AUTO_INCREMENT PRIMARY KEY,
    product_id    INT,
    product_name  VARCHAR(255),
    category      VARCHAR(100),
    price         DECIMAL(10,2),
    cost          DECIMAL(10,2),
    launch_date   DATE,
    dw_create_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
select * from dim_product;
CREATE TABLE dim_store (
    sk_store_id     INT AUTO_INCREMENT PRIMARY KEY,
    store_id      INT,
    store_name    VARCHAR(255),
    location      VARCHAR(100),
    store_size    VARCHAR(20),
    manager       VARCHAR(255),
    dw_create_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE dim_date (
    sk_date_id      INT PRIMARY KEY,  -- YYYYMMDD
    full_date     DATE,
    day           INT,
    month         INT,
    year          INT,
    quarter       INT,
    day_of_week   VARCHAR(10)

);
select * from dim_date;
-- =====================================
-- FACT TABLE
-- =====================================
CREATE TABLE retail_fact_sales (
    sk_fact_sales_id     INT AUTO_INCREMENT PRIMARY KEY,
	sale_id       INT,
    sk_customer_id  INT,
    sk_product_id   INT,
    sk_store_id    INT,
    sk_date_id     INT,
    quantity      INT,
    unit_price    DECIMAL(10,2),
    total         DECIMAL(12,2),
    FOREIGN KEY (sk_customer_id) REFERENCES dim_customer(sk_customer_id),
    FOREIGN KEY (sk_product_id) REFERENCES dim_product(sk_product_id),
    FOREIGN KEY (sk_store_id) REFERENCES dim_store(sk_store_id),
    FOREIGN KEY (sk_date_id) REFERENCES date_dim(sk_date_id)
    
);
select * from retail_fact_sales;
DROP TABLE retail_fact_sales;


select * from dim_customer;
select * from dim_product;
select * from dim_store;
select *, min(sale_date), max(sale_date) from stg_sales;
select * from 1_date_dim;
drop table dim_date;
ALTER TABLE 1_date_dim RENAME To date_dim;
SELECT * FROM date_dim;

select * from retail_fact_sales;
drop table retail_fact_sales;
select count(*) from stg_sales;
select * from stg_sales;