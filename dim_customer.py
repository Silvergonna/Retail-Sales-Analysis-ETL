from datetime import datetime
import pandas as pd
from sqlalchemy import types as sqltypes
from loguru import logger

def load_data_for_dim_customer(engine):
    start_time = datetime.now()
    status = "Success"


    try:
        logger.info("Loading data into dim_customer...")

        #  Read source data from staging table
        stg_customers = pd.read_sql("SELECT * FROM stg_customers", con=engine)

        # Drop rows where customer_id is NULL (critical key)
        stg_customers.dropna(subset=["customer_id"], inplace=True)

        #  Clean nulls
        stg_customers.fillna({
            "name": "Unknown",
            "gender": "Unknown",
            "age": 0,
            "email": "not_provided@example.com",
            "phone": "0000000000",
            "city": "Unknown",
            "country": "Unknown"
        }, inplace=True)

        #  Keep relevant columns
        dim_customer = stg_customers[[
            "customer_id", "name", "gender", "age", "email", "phone", "city", "country"
        ]].copy() 

        #  Add dw_create_date
        dim_customer["dw_create_date"] = datetime.now()

        #  Drop duplicates inside staging
        dim_customer.drop_duplicates(subset=["customer_id"], inplace=True)

        #  Read existing records from dim_customer
        try:
            existing_dim_customer = pd.read_sql("SELECT * FROM dim_customer", con=engine)
        except Exception:
            existing_dim_customer = pd.DataFrame(columns=dim_customer.columns)

        #  LEFT ANTI JOIN → keep only new records
        merged = dim_customer.merge(
            existing_dim_customer,
            on=["customer_id"],   
            how="left",
            indicator=True,
            suffixes=("", "_dim")
        )

        new_records = merged[merged["_merge"] == "left_only"].drop(columns=["_merge"])

        logger.info(f"New records identified: {new_records.shape[0]}")

        # keep only target columns (drop *_dim leftovers)
        new_records = new_records[dim_customer.columns]

        #  Load only new records
        if not new_records.empty:
            new_records.to_sql(
                "dim_customer",
                con=engine,
                index=False,
                if_exists="append",
                dtype={
                    "customer_id": sqltypes.Integer,
                    "name": sqltypes.VARCHAR(255),
                    "gender": sqltypes.VARCHAR(20),
                    "age": sqltypes.Integer,
                    "email": sqltypes.VARCHAR(255),
                    "phone": sqltypes.VARCHAR(50),
                    "city": sqltypes.VARCHAR(100),
                    "country": sqltypes.VARCHAR(100),
                    "dw_create_date": sqltypes.DateTime
                }
            )
            logger.success(f"Inserted {new_records.shape[0]} new records into dim_customer")
        else:
            logger.info("No new records to insert.")

    except Exception as e:
        status = "Failed"
        logger.exception(f"Error while loading dim_customer: {e}")

    finally:
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"dim_customer load completed with status {status} in {duration:.2f} sec")
