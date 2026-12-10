"""Project configuration and path definitions.

Loads optional environment overrides from `.env` while keeping safe defaults
relative to the project root directory.
"""

from pathlib import Path
import os
from dotenv import load_dotenv

# Resolve project root: sales-performance-analytics-system/
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load environment variables from .env if present (never hardcode secrets here)
load_dotenv(PROJECT_ROOT / ".env")

RAW_DATA_DIR = PROJECT_ROOT / os.getenv("RAW_DATA_DIR", "data/raw")
PROCESSED_DATA_DIR = PROJECT_ROOT / os.getenv("PROCESSED_DATA_DIR", "data/processed")
REPORTS_DIR = PROJECT_ROOT / "reports"

RAW_CSV_PATH = RAW_DATA_DIR / "superstore.csv"
CLEANED_CSV_PATH = PROCESSED_DATA_DIR / "superstore_cleaned.csv"
DATA_QUALITY_REPORT_PATH = REPORTS_DIR / "data_quality_report.md"

# Expected columns in the raw Orders section of superstore.csv
REQUIRED_RAW_COLUMNS = [
    "Row ID",
    "Order ID",
    "Order Date",
    "Ship Date",
    "Ship Mode",
    "Customer ID",
    "Customer Name",
    "Segment",
    "Country",
    "City",
    "State",
    "Postal Code",
    "Region",
    "Product ID",
    "Category",
    "Sub-Category",
    "Product Name",
    "Sales",
    "Quantity",
    "Discount",
    "Profit",
]

# Columns in the final cleaned dataset (adds Product Key to disambiguate Product ID collisions)
CLEANED_COLUMNS = REQUIRED_RAW_COLUMNS + ["Product Key"]

TEXT_COLUMNS = [
    "Order ID",
    "Ship Mode",
    "Customer ID",
    "Customer Name",
    "Segment",
    "Country",
    "City",
    "State",
    "Region",
    "Product ID",
    "Category",
    "Sub-Category",
    "Product Name",
]

DATE_COLUMNS = ["Order Date", "Ship Date"]
NUMERIC_COLUMNS = ["Sales", "Quantity", "Discount", "Profit"]
