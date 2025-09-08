from datetime import datetime
import pandas as pd
from sqlalchemy import types as sqltypes
from loguru import logger

def load_data_for_retail_fact_sales(engine):
    start_time = datetime.now()
    status = "Success"

    try:
        logger.info("Loading data into fact_sales...")

        # Extract sales data from staging
        stg_sales = pd.read_sql("SELECT * FROM stg_sales", con=engine)

        # Drop rows with missing critical keys
        stg_sales.dropna(subset=["sale_id"], inplace=True)

        # Lookup surrogate keys from dimensions
        dim_customer = pd.read_sql("SELECT sk_customer_id, customer_id FROM dim_customer", con=engine)
        dim_product  = pd.read_sql("SELECT sk_product_id, product_id FROM dim_product", con=engine)
        dim_store    = pd.read_sql("SELECT sk_store_id, store_id FROM dim_store", con=engine)
        dim_date     = pd.read_sql("SELECT date, sk_date_id FROM date_dim", con=engine)

        #  Ensure dates are in the same format for joining
        stg_sales["sale_date"] = pd.to_datetime(stg_sales["sale_date"], errors="coerce")
        dim_date["date"] = pd.to_datetime(dim_date["date"], errors="coerce")

        # Merge to replace business keys with surrogate keys
        fact_sales = stg_sales.merge(dim_customer, on="customer_id", how="left") \
                              .merge(dim_product, on="product_id", how="left") \
                              .merge(dim_store, on="store_id", how="left") \
                              .merge(dim_date[['date','sk_date_id']], left_on=["sale_date"], right_on=['date'], how="left")

        # Drop redundant join column
        fact_sales.drop(columns=["date"], inplace=True)

        # Keep only required columns for fact table
        fact_sales = fact_sales[[
            "sale_id", "sk_customer_id", "sk_product_id", "sk_store_id", "sk_date_id",
            "quantity", "unit_price"
        ]].copy()

        # Compute total
        fact_sales["total"] = fact_sales["quantity"] * fact_sales["unit_price"]

        # Drop rows where surrogate keys could not be found
        fact_sales.dropna(subset=["sk_customer_id", "sk_product_id", "sk_store_id", "sk_date_id"], inplace=True)

        #  Debugging info
        logger.info(f"Staging sales count: {len(stg_sales)}")
        logger.info(f"Fact sales after merge count: {len(fact_sales)}")
        logger.info(f"Sample rows:\n{fact_sales.head(5)}")

        # Insert only new records
        if not fact_sales.empty:
            fact_sales.to_sql(
                "retail_fact_sales",
                con=engine,
                index=False,
                if_exists="append",
                dtype={
                    "sale_id": sqltypes.Integer,
                    "sk_customer_id": sqltypes.Integer,
                    "sk_product_id": sqltypes.Integer,
                    "sk_store_id": sqltypes.Integer,
                    "sk_date_id": sqltypes.Integer,
                    "quantity": sqltypes.Integer,
                    "unit_price": sqltypes.DECIMAL(10,2),
                    "total": sqltypes.DECIMAL(12,2)
                }
            )
            logger.success(f"Inserted {fact_sales.shape[0]} new records into retail_fact_sales")
        else:
            logger.info("No new records to insert into retail_fact_sales.")

    except Exception as e:
        status = "Failed"
        logger.exception(f"Error while loading retail_fact_sales: {e}")

    finally:
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"retail_fact_sales load completed with status {status} in {duration:.2f} sec")
