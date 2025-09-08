from get_engine import get_engine
# from generic_loader import load_data_for_staging
# from dtype_mappings import customers_dtype, products_dtype, stores_dtype, sales_dtype
# from dim_customer import load_data_for_dim_customer
# from dim_product import load_data_for_dim_product
# from dim_store import load_data_for_dim_store
from retail_fact_sales import load_data_for_retail_fact_sales

from dotenv import load_dotenv
from loguru import logger
from datetime import datetime
import os

# Load environment variables
load_dotenv()

start_time = datetime.now()
engine = get_engine()
source_dir ="C:\\Junaid Aroha\\Aroha_task\\ETL_Task\\Retail_sales_analysis\\source"  # absolute path to /source folder

logger.info("ETL Program Started...")

try:
    # --- 1. Load Staging Tables ---
    # load_data_for_staging(engine, "stg_customers", customers_dtype, source_dir)
    # load_data_for_staging(engine, "stg_products", products_dtype, source_dir)
    # load_data_for_staging(engine, "stg_stores", stores_dtype, source_dir)
    # load_data_for_staging(engine, "stg_sales", sales_dtype, source_dir)

    # --- 2. Load Dimension Tables ---
    # load_data_for_dim_customer(engine)
    # load_data_for_dim_product(engine)
    # load_data_for_dim_store(engine)

    # --- 2. Load fact table ----
    load_data_for_retail_fact_sales(engine)

except Exception as e:
    logger.error(f"ETL Process failed or stopped early: {e}")
else:
    logger.info("ETL Program Completed Successfully.")
finally:
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    logger.info(f"Total Duration: {int(duration // 60)} min {round(duration % 60)} sec")
