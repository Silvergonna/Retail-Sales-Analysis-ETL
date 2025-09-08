from datetime import datetime
import pandas as pd
from sqlalchemy import types as sqltypes
from loguru import logger

def load_data_for_dim_store(engine):
    start_time = datetime.now()
    status = "Success"


    try:
        logger.info("Loading data into dim_store...")

        #  Read source data from staging table
        stg_stores = pd.read_sql("SELECT * FROM stg_stores", con=engine)

        # Drop rows where store_id is NULL (critical key)
        stg_stores.dropna(subset=["store_id"], inplace=True)

        #  Clean nulls
        stg_stores.fillna({
            "store_name": "Unknown",
            "location": "Unknown",
            "store_size": "Unknown",
            "manager": "Unknown"
        }, inplace=True)

        #  Keep relevant columns
        dim_store = stg_stores[[
            "store_id", "store_name", "location", "store_size", "manager"]].copy() 

        #  Add dw_create_date
        dim_store["dw_create_date"] = datetime.now()

        #  Drop duplicates inside staging
        dim_store.drop_duplicates(subset=["store_id"], inplace=True)

        #  Read existing records from dim_store
        try:
            existing_dim_store = pd.read_sql("SELECT * FROM dim_store", con=engine)
        except Exception:
            existing_dim_store = pd.DataFrame(columns=dim_store.columns)

        #  LEFT ANTI JOIN → keep only new records
        merged = dim_store.merge(
            existing_dim_store,
            on=["store_id"],   
            how="left",
            indicator=True,
            suffixes=("", "_dim")
        )

        new_records = merged[merged["_merge"] == "left_only"].drop(columns=["_merge"])

        logger.info(f"New records identified: {new_records.shape[0]}")

        # keep only target columns (drop *_dim leftovers)
        new_records = new_records[dim_store.columns]

        #  Load only new records
        if not new_records.empty:
            new_records.to_sql(
                "dim_store",
                con=engine,
                index=False,
                if_exists="append",
                dtype={
                    "store_id": sqltypes.Integer,
                    "store_name": sqltypes.VARCHAR(255),
                    "location": sqltypes.VARCHAR(100),
                    "store_size": sqltypes.VARCHAR(20),
                    "manager": sqltypes.VARCHAR(255),
                    "dw_create_date": sqltypes.DateTime
                }
            )
            logger.success(f"Inserted {new_records.shape[0]} new records into dim_store")
        else:
            logger.info("No new records to insert.")

    except Exception as e:
        status = "Failed"
        logger.exception(f"Error while loading dim_store: {e}")

    finally:
        duration = (datetime.now() - start_time).total_seconds()
        logger.info(f"dim_store load completed with status {status} in {duration:.2f} sec")
