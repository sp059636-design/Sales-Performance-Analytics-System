# Testing Documentation — Sales Performance Analytics System

## Overview

Automated tests are implemented using **pytest** inside `tests/` to verify data cleaning correctness, edge-case resilience, raw file immutability, KPI reconciliation, and Streamlit dashboard helper functions.

## Test Suites

### 1. `tests/test_data_cleaning.py`
- **`test_output_file_exists`**: Verifies `data/processed/superstore_cleaned.csv` exists and is non-empty.
- **`test_original_raw_file_unchanged`**: Verifies `data/raw/superstore.csv` SHA-256 checksum matches the original raw download.
- **`test_required_columns_exist_and_no_unit_price_invented`**: Confirms all 22 expected columns exist and no synthetic `Unit Price` was fabricated.
- **`test_dates_are_valid`**: Checks `Order Date` and `Ship Date` follow `YYYY-MM-DD` and `Ship Date >= Order Date`.
- **`test_sales_values_are_numeric_and_positive`**: Confirms `Sales` values are numeric and strictly positive.
- **`test_quantity_values_are_valid`**: Confirms `Quantity` values are positive whole integers.
- **`test_negative_profit_and_missing_postal_preserved`**: Confirms negative profit records and the 11 missing `Burlington, VT` postal codes are preserved, while valid US ZIP codes are 5 digits.
- **`test_trailing_sections_excluded_from_orders`**: Verifies `People` (4 rows) and `Returns` (800 rows) are separated cleanly from `Orders` (9,994 raw -> 9,993 cleaned).
- **`test_duplicate_handling_and_product_key_unit`**: Unit-tests duplicate removal (ignoring `Row ID`), whitespace normalization, postal zero-padding, and `Product Key` disambiguation.

### 2. `tests/test_validation_and_dashboard.py`
- **`test_missing_columns_raises_value_error`**: Confirms schema validation raises `ValueError` when a required column is missing.
- **`test_empty_dataset_handling`**: Confirms cleaner and dashboard KPIs handle empty DataFrames without errors or division by zero.
- **`test_invalid_dates_quantities_and_incorrect_types_removed`**: Confirms invalid dates, non-numeric sales, and `<= 0` quantities are filtered out while valid negative profit rows remain.
- **`test_missing_cleaned_file_raises_helpful_error`**: Confirms `load_cleaned_sales` raises a descriptive `FileNotFoundError` when the CSV is missing.
- **`test_reconciliation_and_aggregations`**: Reconciles total sales (`2,296,919.4883`), orders (`5,009`), quantity (`37,871`), regional totals, category totals, 48 monthly periods, and Top 10 products.
- **`test_filter_functionality_and_chart_builders`**: Tests multi-filter slicing (`date_range`, `Region`, `Category`, `Segment`) and verifies all 6 Plotly chart builders execute without error.

## How to Run Tests

```bash
cd sales-performance-analytics-system
python -m pytest -v
```
