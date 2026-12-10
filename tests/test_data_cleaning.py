"""Automated tests for data loading, cleaning, and output verification."""

import pandas as pd

from src.config import (
    CLEANED_COLUMNS,
    CLEANED_CSV_PATH,
    RAW_CSV_PATH,
    REQUIRED_RAW_COLUMNS,
)
from src.data_cleaner import clean_orders_data
from src.data_loader import compute_file_sha256, load_raw_superstore

EXPECTED_RAW_SHA256 = (
    "af443ca30d732c886f7a1d603f9492f98e9a88c268d47cbc146fe758b1f5d65d"
)


def _load_cleaned_output() -> pd.DataFrame:
    """Helper to read the generated cleaned CSV preserving leading zeros."""
    return pd.read_csv(
        CLEANED_CSV_PATH,
        dtype={"Postal Code": "string"},
        encoding="utf-8",
    )


def test_output_file_exists():
    """Verify that the cleaned dataset CSV exists and is non-empty."""
    assert CLEANED_CSV_PATH.exists(), f"Missing output file: {CLEANED_CSV_PATH}"
    assert CLEANED_CSV_PATH.stat().st_size > 0


def test_original_raw_file_unchanged():
    """Verify that data/raw/superstore.csv was not modified."""
    assert RAW_CSV_PATH.exists()
    assert compute_file_sha256(RAW_CSV_PATH) == EXPECTED_RAW_SHA256


def test_required_columns_exist_and_no_unit_price_invented():
    """Verify all required columns exist and no synthetic Unit Price was added."""
    df = _load_cleaned_output()
    for col in REQUIRED_RAW_COLUMNS:
        assert col in df.columns, f"Missing required column: {col}"
    assert list(df.columns) == CLEANED_COLUMNS
    assert "Unit Price" not in df.columns


def test_dates_are_valid():
    """Verify Order Date and Ship Date parse cleanly and Ship Date >= Order Date."""
    df = _load_cleaned_output()
    order_dates = pd.to_datetime(df["Order Date"], format="%Y-%m-%d", errors="coerce")
    ship_dates = pd.to_datetime(df["Ship Date"], format="%Y-%m-%d", errors="coerce")

    assert order_dates.notna().all(), "Found invalid Order Date values"
    assert ship_dates.notna().all(), "Found invalid Ship Date values"
    assert (ship_dates >= order_dates).all(), "Found Ship Date earlier than Order Date"


def test_sales_values_are_numeric_and_positive():
    """Verify Sales is numeric with no missing or non-positive values."""
    df = _load_cleaned_output()
    sales = pd.to_numeric(df["Sales"], errors="coerce")
    assert sales.notna().all()
    assert (sales > 0).all()


def test_quantity_values_are_valid():
    """Verify Quantity is positive integer data."""
    df = _load_cleaned_output()
    qty = pd.to_numeric(df["Quantity"], errors="coerce")
    assert qty.notna().all()
    assert (qty > 0).all()
    assert (qty % 1 == 0).all()


def test_negative_profit_and_missing_postal_preserved():
    """Verify negative profit rows and genuine missing postal codes are not altered."""
    df = _load_cleaned_output()
    assert (df["Profit"] < 0).sum() > 0, "Negative profit rows should be preserved"
    assert df["Postal Code"].isna().sum() == 11, "11 Burlington, VT rows have missing Postal Code"

    non_null_postal = df["Postal Code"].dropna()
    assert (non_null_postal.str.len() == 5).all(), "All US postal codes must be 5 digits"


def test_trailing_sections_excluded_from_orders():
    """Verify raw loader separates trailing People and Returns rows from Orders."""
    bundle = load_raw_superstore(RAW_CSV_PATH)
    assert bundle.raw_total_rows == 10800
    assert len(bundle.orders_df) == 9994
    assert len(bundle.people_df) == 4
    assert len(bundle.returns_df) == 800

    cleaned_df = _load_cleaned_output()
    assert len(cleaned_df) == 9993


def test_duplicate_handling_and_product_key_unit():
    """Verify duplicate removal ignores Row ID and keeps distinct line items."""
    sample = pd.DataFrame(
        [
            {
                "Row ID": "1",
                "Order ID": "ORD-100",
                "Order Date": "11/8/2017",
                "Ship Date": "11/11/2017",
                "Ship Mode": "Standard Class",
                "Customer ID": "C-1",
                "Customer Name": "Test User",
                "Segment": "Consumer",
                "Country": "United States",
                "City": "Hartford",
                "State": "Connecticut",
                "Postal Code": "6101",
                "Region": "East",
                "Product ID": "P-1",
                "Category": "Furniture",
                "Sub-Category": "Chairs",
                "Product Name": "Chair\xa0Model A",
                "Sales": "100.5",
                "Quantity": "2",
                "Discount": "0.1",
                "Profit": "-10.0",
            },
            # Exact duplicate of Row 1 except Row ID -> should be removed
            {
                "Row ID": "2",
                "Order ID": "ORD-100",
                "Order Date": "11/8/2017",
                "Ship Date": "11/11/2017",
                "Ship Mode": "Standard Class",
                "Customer ID": "C-1",
                "Customer Name": "Test User",
                "Segment": "Consumer",
                "Country": "United States",
                "City": "Hartford",
                "State": "Connecticut",
                "Postal Code": "6101",
                "Region": "East",
                "Product ID": "P-1",
                "Category": "Furniture",
                "Sub-Category": "Chairs",
                "Product Name": "Chair Model A",
                "Sales": "100.5",
                "Quantity": "2",
                "Discount": "0.1",
                "Profit": "-10.0",
            },
            # Same (Order ID, Product ID) & Product ID collision with different name/qty -> kept
            {
                "Row ID": "3",
                "Order ID": "ORD-100",
                "Order Date": "11/8/2017",
                "Ship Date": "11/11/2017",
                "Ship Mode": "Standard Class",
                "Customer ID": "C-1",
                "Customer Name": "Test User",
                "Segment": "Consumer",
                "Country": "United States",
                "City": "Hartford",
                "State": "Connecticut",
                "Postal Code": "",
                "Region": "East",
                "Product ID": "P-1",
                "Category": "Furniture",
                "Sub-Category": "Chairs",
                "Product Name": "Chair Model B",
                "Sales": "200.0",
                "Quantity": "4",
                "Discount": "0.0",
                "Profit": "25.0",
            },
        ]
    )

    cleaned, metrics = clean_orders_data(sample)
    assert len(cleaned) == 2
    assert metrics.exact_duplicates_removed == 1
    assert cleaned.iloc[0]["Postal Code"] == "06101"
    assert pd.isna(cleaned.iloc[1]["Postal Code"])
    assert cleaned.iloc[0]["Product Name"] == "Chair Model A"
    assert cleaned["Product Key"].nunique() == 2
    assert (cleaned["Profit"] < 0).sum() == 1
