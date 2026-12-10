"""Load cleaned Superstore sales data into Oracle SQL staging table.

Reads Oracle database credentials strictly from environment variables (`.env`),
never from hardcoded credentials. After loading `STG_SUPERSTORE_CLEANED`, run
`sql/03_load_data.sql` to populate the star-schema dimensions and fact table.
"""

import os
from pathlib import Path
from typing import List, Tuple

import oracledb
import pandas as pd
from dotenv import load_dotenv

from src.config import CLEANED_CSV_PATH, PROJECT_ROOT


def get_oracle_dsn() -> Tuple[str, str, str]:
    """Read Oracle connection settings from environment variables."""
    load_dotenv(PROJECT_ROOT / ".env")

    host = os.getenv("ORACLE_HOST", "localhost")
    port = os.getenv("ORACLE_PORT", "1521")
    service_name = os.getenv("ORACLE_SERVICE_NAME", "")
    user = os.getenv("ORACLE_USER", "")
    password = os.getenv("ORACLE_PASSWORD", "")

    if not all([service_name, user, password]):
        raise EnvironmentError(
            "Missing Oracle credentials. Set ORACLE_SERVICE_NAME, ORACLE_USER, "
            "and ORACLE_PASSWORD in your .env file."
        )

    dsn = f"{host}:{port}/{service_name}"
    return user, password, dsn


def load_staging_table(csv_path: Path = CLEANED_CSV_PATH) -> int:
    """Batch-insert rows from superstore_cleaned.csv into STG_SUPERSTORE_CLEANED."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Cleaned CSV not found: {csv_path}")

    df = pd.read_csv(csv_path, dtype={"Postal Code": "string"}, encoding="utf-8")
    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%Y-%m-%d").dt.date
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%Y-%m-%d").dt.date

    insert_sql = """
        INSERT INTO STG_SUPERSTORE_CLEANED (
            row_id, order_id, order_date, ship_date, ship_mode,
            customer_id, customer_name, segment, country, city,
            state, postal_code, region, product_id, category,
            sub_category, product_name, sales, quantity, discount,
            profit, product_key
        ) VALUES (
            :1, :2, :3, :4, :5,
            :6, :7, :8, :9, :10,
            :11, :12, :13, :14, :15,
            :16, :17, :18, :19, :20,
            :21, :22
        )
    """

    records: List[Tuple] = []
    for row in df.itertuples(index=False, name=None):
        # Convert pandas NA to Python None for Oracle NULL insertion
        cleaned_row = tuple(None if pd.isna(val) else val for val in row)
        records.append(cleaned_row)

    user, password, dsn = get_oracle_dsn()
    with oracledb.connect(user=user, password=password, dsn=dsn) as conn:
        with conn.cursor() as cur:
            cur.execute("TRUNCATE TABLE STG_SUPERSTORE_CLEANED")
            cur.executemany(insert_sql, records, batcherrors=False)
        conn.commit()

    return len(records)


if __name__ == "__main__":
    loaded_count = load_staging_table()
    print(f"Loaded {loaded_count:,} rows into STG_SUPERSTORE_CLEANED.")
