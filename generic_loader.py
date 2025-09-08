import pandas as pd
from sqlalchemy import text
from loguru import logger
import os

def load_data_for_staging(engine, table_name, dtype_mapping, source_dir):
    status = "Success"
    try:
        logger.info(f"ETL Process for staging table '{table_name}' started")

        # Infer CSV file name from table name
        object_name = table_name.replace("stg_", "")   # e.g. stg_customers → customers
        csv_file = os.path.join(source_dir, f"{object_name}.csv")

        # Truncate staging table
        with engine.begin() as conn:
            conn.execute(text(f"TRUNCATE TABLE {table_name}"))
            logger.info(f"Truncated table: {table_name}")

        # Load CSV
        df = pd.read_csv(csv_file)
        logger.info(f"CSV file {csv_file} read successfully.")

        # Clean column names → snake_case
        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
            .str.replace(" ", "_")
        )

        # Load into MySQL
        df.to_sql(
            table_name,
            index=False,
            if_exists="append",
            con=engine,
            dtype=dtype_mapping
        )

        logger.success(f"Inserted {df.shape[0]} records into {table_name}")

    except Exception as e:
        status = "Failed"
        logger.exception(f"An error occurred during ETL execution for {table_name}: {e}")

    finally:
        logger.info(f"ETL Process for {table_name} completed with status: {status}")

    return status
