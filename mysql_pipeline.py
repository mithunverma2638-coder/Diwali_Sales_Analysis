
# mysql_pipeline.py
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import create_engine, text

# ------------- Diagnostics (optional but helpful) -------------
print("Running with interpreter:", sys.executable)

# Ensure we load .env from current folder
project_dir = Path(__file__).resolve().parent
env_path = project_dir / ".env"
if not env_path.exists():
    raise FileNotFoundError(f".env file not found at {env_path}")

load_dotenv(dotenv_path=env_path)

# Read env vars
HOST = os.getenv("MYSQL_HOST", "localhost")
PORT = int(os.getenv("MYSQL_PORT", "3306"))
DB   = os.getenv("MYSQL_DB")
USER = os.getenv("MYSQL_USER")
PWD  = os.getenv("MYSQL_PASSWORD")

if not all([HOST, PORT, DB, USER, PWD]):
    raise ValueError("Missing one or more required env vars (MYSQL_HOST/PORT/DB/USER/PASSWORD).")

print(f"Env check → HOST={HOST}, PORT={PORT}, DB={DB}, USER={USER}")

# ------------- Create SQLAlchemy Engine -------------
# Using pymysql driver
conn_url = f"mysql+pymysql://{USER}:{PWD}@{HOST}:{PORT}/{DB}?charset=utf8mb4"
engine = create_engine(conn_url, future=True)

# Test the connection quickly
with engine.connect() as conn:
    result = conn.exec_driver_sql("SELECT 1;")
    print("Connection test:", result.scalar())

# ------------- DDL: Create Tables if not exist -------------
ddl = """
CREATE TABLE IF NOT EXISTS dim_customer (
    Customer_ID      INT PRIMARY KEY,
    Customer_Name    VARCHAR(100),
    Segment          VARCHAR(50)
);

CREATE TABLE IF NOT EXISTS dim_product (
    Product_ID       INT PRIMARY KEY,
    Product_Name     VARCHAR(150),
    Category         VARCHAR(100),
    Sub_Category     VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS dim_geography (
    Geography_ID     INT PRIMARY KEY,
    Country          VARCHAR(100),
    State            VARCHAR(100),
    City             VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS fact_sales (
    Sale_ID          BIGINT PRIMARY KEY,
    Order_Date       DATE,
    Customer_ID      INT,
    Product_ID       INT,
    Geography_ID     INT,
    Quantity         INT,
    Unit_Price       DECIMAL(12,2),
    Discount         DECIMAL(5,2),
    Total_Amount     DECIMAL(14,2),
    CONSTRAINT fk_fs_customer FOREIGN KEY (Customer_ID) REFERENCES dim_customer(Customer_ID),
    CONSTRAINT fk_fs_product  FOREIGN KEY (Product_ID)  REFERENCES dim_product(Product_ID),
    CONSTRAINT fk_fs_geo      FOREIGN KEY (Geography_ID) REFERENCES dim_geography(Geography_ID)
);
"""

print("Creating tables (if not exist)...")
with engine.begin() as conn:  # begin = transaction + autocommit on success
    # Split on semicolon and run non-empty statements
    for stmt in ddl.split(";"):
        s = stmt.strip()
        if s:
            conn.execute(text(s))
print("Tables ready.")

# ------------- Load CSVs -------------
# Adjust filenames if yours differ
dim_customer_csv = project_dir / "dim_customer.csv"
dim_product_csv  = project_dir / "dim_product.csv"
dim_geography_csv = project_dir / "dim_geography.csv"
fact_sales_csv   = project_dir / "fact_sales.csv"

print("Reading CSV files...")
dim_customer_df = pd.read_csv(dim_customer_csv)
dim_product_df  = pd.read_csv(dim_product_csv)
dim_geography_df = pd.read_csv(dim_geography_csv)
fact_sales_df   = pd.read_csv(fact_sales_csv)

# Optional: convert date column if needed
if "Order_Date" in fact_sales_df.columns:
    fact_sales_df["Order_Date"] = pd.to_datetime(fact_sales_df["Order_Date"], errors="coerce").dt.date

# ------------- Replace (truncate + load) -------------
# If you want appends, change if_exists to 'append'
print("Replacing table data with fresh CSVs...")
with engine.begin() as conn:
    dim_customer_df.to_sql("dim_customer", con=conn, if_exists="replace", index=False)
    dim_product_df.to_sql("dim_product", con=conn, if_exists="replace", index=False)
    dim_geography_df.to_sql("dim_geography", con=conn, if_exists="replace", index=False)
    fact_sales_df.to_sql("fact_sales", con=conn, if_exists="replace", index=False)

