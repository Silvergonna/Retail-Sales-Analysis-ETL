import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from urllib.parse import quote_plus

def get_engine():
    # Load environment variables from .env file
    load_dotenv()

    # Extract MySQL config
    mysql_config = {
        "user": os.getenv("user"),
        "password": quote_plus(os.getenv("password")),  # Encode special chars
        "host": os.getenv("host"),
        "port": int(os.getenv("port")),
        "database": os.getenv("database")
    }

    # SQLAlchemy connection string format for MySQL
    connection_url = (
        f"mysql+pymysql://{mysql_config['user']}:{mysql_config['password']}"
        f"@{mysql_config['host']}:{mysql_config['port']}/{mysql_config['database']}"
    )
    engine = create_engine(connection_url)

    return engine
