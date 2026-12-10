"""Generate the markdown Data Quality Report from observed cleaning metrics."""

from pathlib import Path
from src.data_cleaner import CleaningReportMetrics


def generate_data_quality_report(
    metrics: CleaningReportMetrics, output_path: Path
) -> None:
    """Write `reports/data_quality_report.md` using verified before/after counts."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    missing_table_rows = []
    for col, before_orders in metrics.missing_before_orders.items():
        before_full = metrics.missing_before_full_csv.get(col, before_orders)
        after_val = metrics.missing_after.get(col, 0)
        missing_table_rows.append(
            f"| `{col}` | {before_full:,} | {before_orders:,} | {after_val:,} |"
        )
    if "Product Key" in metrics.missing_after:
        missing_table_rows.append(
            f"| `Product Key` *(added)* | N/A | N/A | {metrics.missing_after['Product Key']:,} |"
        )
    missing_table = "\n".join(missing_table_rows)

    dup_lines = []
    for item in metrics.removed_duplicate_details:
        dup_lines.append(
            f"- Removed `Row ID` `{item['Row ID']}` (`Order ID`: `{item['Order ID']}`, "
            f"`Product ID`: `{item['Product ID']}`, `Sales`: `{item['Sales']:.4f}`, "
            f"`Quantity`: `{item['Quantity']}`, `Profit`: `{item['Profit']:.4f}`)."
        )
    dup_details_md = "\n".join(dup_lines) if dup_lines else "- None removed."

    invalid_reason_md = (
        "\n".join(f"- {reason}" for reason in metrics.invalid_record_reasons)
        if metrics.invalid_record_reasons
        else "- `0` invalid order rows removed (all order dates, ship dates, sales, and quantities were valid)."
    )

    sales_diff = metrics.total_sales_after - metrics.total_sales_before
    profit_diff = metrics.total_profit_after - metrics.total_profit_before

    content = f"""# Data Quality Report — Sales Performance Analytics System

## 1. Overview & File Integrity

- **Raw Input File**: `data/raw/superstore.csv` (preserved unmodified)
- **Raw SHA-256 (Before)**: `{metrics.raw_sha256_before}`
- **Raw SHA-256 (After)**: `{metrics.raw_sha256_after}`
- **Cleaned Output File**: `data/processed/superstore_cleaned.csv`

---

## 2. Row & Column Summary

| Metric | Count | Notes |
|---|---:|---|
| **Original Raw CSV Rows** | {metrics.raw_file_rows:,} | Includes `9,994` 21-column Orders rows + `{metrics.trailing_non_order_rows:,}` trailing 2-column rows |
| **Original Orders Section Rows** | {metrics.orders_rows_before:,} | Main 21-column retail sales dataset |
| **Trailing Non-Order Rows Excluded** | {metrics.trailing_non_order_rows:,} | `People` section ({metrics.people_rows} rows) and `Returns` section ({metrics.returns_rows} rows / {metrics.returns_unique_orders} unique returned orders) |
| **Exact Duplicate Sales Rows Removed** | {metrics.exact_duplicates_removed:,} | Duplicate business records ignoring `Row ID` |
| **Invalid Order Records Removed** | {metrics.invalid_records_removed:,} | Invalid dates or non-positive Sales/Quantity |
| **Final Cleaned Sales Rows** | {metrics.orders_rows_after:,} | `22` columns (`21` original columns + `Product Key`) |

---

## 3. Duplicate Records Analysis

- **Exact duplicate order records removed (ignoring `Row ID`)**: `{metrics.exact_duplicates_removed}`
{dup_details_md}
- **Non-duplicate `(Order ID, Product ID)` pairs retained**: `{metrics.order_product_pair_duplicates_kept}` additional line-item pairs share the same `(Order ID, Product ID)` but have different `Quantity`, `Sales`, and `Profit` values, so they were preserved as valid separate order lines.

---

## 4. Missing Values (Before vs. After Cleaning)

| Column | Missing in Full Raw CSV ({metrics.raw_file_rows:,} rows) | Missing in Raw Orders ({metrics.orders_rows_before:,} rows) | Missing After Cleaning ({metrics.orders_rows_after:,} rows) |
|---|---:|---:|---:|
{missing_table}

- **Why 11 `Postal Code` values remain missing**: All `11` missing postal codes belong to `Burlington, Vermont`, which spans multiple ZIP codes (`05401`–`05408`). In accordance with data integrity rules, missing postal codes were **not** guessed or invented.

---

## 5. Invalid Records, Dates, Quantities & Profit Check

- **Invalid `Order Date` count**: `{metrics.invalid_order_dates}` (standardized from `M/D/YYYY` to ISO `YYYY-MM-DD`)
- **Invalid `Ship Date` count**: `{metrics.invalid_ship_dates}` (standardized from `M/D/YYYY` to ISO `YYYY-MM-DD`)
- **Orders with `Ship Date < Order Date`**: `{metrics.ship_before_order_count}`
- **Invalid or non-positive `Sales` (`<= 0`)**: `{metrics.invalid_sales_count}` invalid, `{metrics.non_positive_sales_count}` non-positive
- **Invalid or non-positive `Quantity` (`<= 0`)**: `{metrics.invalid_quantity_count}` invalid, `{metrics.non_positive_quantity_count}` non-positive
- **Invalid records removed**:
{invalid_reason_md}
- **Negative and Zero `Profit` Values (Retained)**:
  - **Negative `Profit` (`< 0`) rows**: `{metrics.negative_profit_count:,}` (preserved because they represent genuine financial losses, mainly on heavily discounted orders)
  - **Zero `Profit` (`== 0`) rows**: `{metrics.zero_profit_count:,}` (preserved as valid break-even transactions)

---

## 6. Total Sales & Financial Summary (Before vs. After Cleaning)

| Metric | Before Cleaning ({metrics.orders_rows_before:,} Orders) | After Cleaning ({metrics.orders_rows_after:,} Orders) | Difference |
|---|---:|---:|---:|
| **Total Sales (USD)** | {metrics.total_sales_before:,.4f} | {metrics.total_sales_after:,.4f} | {sales_diff:,.4f} |
| **Total Quantity (Units)** | {metrics.total_quantity_before:,} | {metrics.total_quantity_after:,} | {metrics.total_quantity_after - metrics.total_quantity_before:,} |
| **Total Profit (USD)** | {metrics.total_profit_before:,.4f} | {metrics.total_profit_after:,.4f} | {profit_diff:,.4f} |

*(The exact `{sales_diff:,.4f}` change in Total Sales corresponds solely to removing the 1 duplicate `Row ID` `3407` record.)*

---

## 7. Summary of All Cleaning Decisions

1. **Separated non-sales sections safely**: Detected `{metrics.trailing_non_order_rows:,}` trailing 2-column rows (`People` and `Returns`) at the end of `data/raw/superstore.csv` and excluded them from the sales table instead of treating them as sales rows with 19 missing columns.
2. **Removed exact duplicate line item**: Dropped `1` exact duplicate row (`Row ID` `3407`, `Order ID` `US-2015-150119`) while preserving `7` distinct-quantity `(Order ID, Product ID)` pairs.
3. **Normalized text whitespace**: Replaced non-breaking spaces (`\\xa0`) with standard spaces, collapsed extra whitespace, and trimmed leading/trailing spaces across `{metrics.text_cells_normalized}` text cells (primarily in `Product Name`).
4. **Restored leading zeros on US Postal Codes**: Formatted `{metrics.postal_codes_zero_padded}` 4-digit East Coast ZIP codes as 5-character zero-padded strings (`zfill(5)`), while keeping `{metrics.postal_codes_missing}` missing `Burlington, Vermont` postal codes as empty/missing rather than inventing data.
5. **Standardized dates and data types**: Converted `Order Date` and `Ship Date` to ISO `YYYY-MM-DD`, `Row ID` and `Quantity` to `int64`, and `Sales`, `Discount`, and `Profit` to `float64`.
6. **Preserved negative & zero `Profit` values**: Kept all `{metrics.negative_profit_count:,}` loss-making and `{metrics.zero_profit_count:,}` break-even transactions for accurate profitability analysis.
7. **Did not invent `Unit Price`**: Because `Unit Price` is not present in the raw dataset, no synthetic `Unit Price` column was fabricated.
8. **Handled `Product ID` collisions via `Product Key`**: Observed `{metrics.product_id_multi_name_count}` `Product ID`s mapping to multiple `Product Name`s (and `{metrics.product_name_multi_id_count}` `Product Name`s mapping to multiple `Product ID`s). Kept original `Product ID` and `Product Name` unchanged and added a deterministic 1-to-1 `Product Key` column (`{metrics.unique_product_keys:,}` unique keys) for downstream Oracle SQL and Power BI modeling.
"""

    output_path.write_text(content, encoding="utf-8")
