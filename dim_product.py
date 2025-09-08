from datetime import datetime
import pandas as pd
from sqlalchemy import types as sqltypes
from loguru import logger

def load_data_for_dim_product(engine):
    start_time = datetime.now()
    status = "Success"


    try:
        logger.info("Loading data into dim_product...")

        #  Read source data from staging table
        stg_products = pd.read_sql("SELECT * FROM stg_products", con=engine)

        # Drop rows where product_id is NULL (critical key)
        stg_products.dropna(subset=["product_id"], inplace=True)

        #  Clean nulls
        stg_products.fillna({
            "product_name": "Unknown",
            "category": "Unknown",
            "price": 0,
            "cost": 0,
            "launch_date": "Unknown"
        }, inplace=True)

        #  Keep relevant columns
        dim_product = stg_products[[
            "product_id", "product_name", "category", "price", "cost","launch_date"]].copy() 

        #  Add dw_create_date
        dim_product["dw_create_date"] = datetime.now()

        #  Drop duplicates inside staging
        dim_product.drop_duplicates(subset=["product_id"], inplace=True)

        #  Read existing records from dim_product
        try:
            existing_dim_product = pd.read_sql("SELECT * FROM dim_product", con=engine)
        except Exception:
            existing_dim_product = pd.DataFrame(columns=dim_product.columns)

        #  LEFT ANTI JOIN → keep only new records
        merged = dim_product.merge(
            existing_dim_product,
            on=["product_id"],   
            how="left",
            indicator=True,
            suffixes=("", "_dim")
        )

        new_records = merged[merged["_merge"] == "left_only"].drop(columns=["_merge"])

        logger.info(f"New records identified: {new_records.shape[0]}")

        # keep only target columns (drop *_dim leftovers)
        new_records = new_records[dim_product.columns]

        #  Load only new records
        if not new_records.empty:
            new_records.to_sql(
                "dim_product",
                con=engine,
                index=False,
                if_exists="append",
                dtype={
                    "product_id": sqltypes.Integer,
                    "product_name": sqltypes.VARCHAR(255),
                    "category": sqltypes.VARCHAR(100),
                    "price": sqltypes.DECIMAL(10,2),
                    "cost": sqltypes.DECIMAL(10,2),
                    "launch_date": sqltypes.DATE,
                    "dw_create_date": sqltypes.DateTime
                }
            )
            logger.success(f"Inserted {new_records.shape[0]} new records into dim_product")
        else:
            logger.info("No new records to insert.")

    except Exception as e:
        status = "Failed"
        logger.exception(f"Error while loading dim_product: {e}")

    finally:
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"dim_product load completed with status {status} in {duration:.2f} sec")
