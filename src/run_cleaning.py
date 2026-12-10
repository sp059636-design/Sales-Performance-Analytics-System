"""CLI entry point to run the full Python data cleaning pipeline."""

from pathlib import Path

from src.config import (
    CLEANED_CSV_PATH,
    DATA_QUALITY_REPORT_PATH,
    RAW_CSV_PATH,
)
from src.data_cleaner import CleaningReportMetrics, clean_orders_data
from src.data_loader import compute_file_sha256, load_raw_superstore
from src.report_generator import generate_data_quality_report


def run_cleaning_pipeline(
    raw_path: Path = RAW_CSV_PATH,
    cleaned_path: Path = CLEANED_CSV_PATH,
    report_path: Path = DATA_QUALITY_REPORT_PATH,
) -> CleaningReportMetrics:
    """Load raw data, run cleaning, save outputs, and verify raw file integrity."""
    bundle = load_raw_superstore(raw_path)
    cleaned_df, metrics = clean_orders_data(bundle.orders_df, raw_bundle=bundle)

    cleaned_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(cleaned_path, index=False, encoding="utf-8")

    # Verify the original raw CSV was not altered during processing
    metrics.raw_sha256_after = compute_file_sha256(raw_path)
    if metrics.raw_sha256_before != metrics.raw_sha256_after:
        raise RuntimeError("Raw CSV checksum changed unexpectedly!")

    generate_data_quality_report(metrics, report_path)
    return metrics


def main() -> None:
    """Run the cleaning pipeline and print a beginner-friendly summary."""
    metrics = run_cleaning_pipeline()

    print("=== Sales Performance Analytics - Data Cleaning Complete ===")
    print(f"Raw CSV rows (all sections)   : {metrics.raw_file_rows:,}")
    print(f"Trailing non-order rows       : {metrics.trailing_non_order_rows:,}")
    print(f"Orders rows before cleaning   : {metrics.orders_rows_before:,}")
    print(f"Exact duplicates removed      : {metrics.exact_duplicates_removed:,}")
    print(f"Orders rows after cleaning    : {metrics.orders_rows_after:,}")
    print(f"Text cells normalized         : {metrics.text_cells_normalized:,}")
    print(f"Postal codes zero-padded      : {metrics.postal_codes_zero_padded:,}")
    print(f"Postal codes missing (kept NA): {metrics.postal_codes_missing:,}")
    print(f"Negative Profit rows (kept)   : {metrics.negative_profit_count:,}")
    print(f"Zero Profit rows (kept)       : {metrics.zero_profit_count:,}")
    print(f"Product ID multi-name cases   : {metrics.product_id_multi_name_count:,}")
    print(f"Unique Product Keys created   : {metrics.unique_product_keys:,}")
    print(f"Total Sales before cleaning   : {metrics.total_sales_before:,.4f}")
    print(f"Total Sales after cleaning    : {metrics.total_sales_after:,.4f}")
    print(f"Raw file SHA-256 unchanged    : {metrics.raw_sha256_before == metrics.raw_sha256_after}")
    print(f"Saved cleaned CSV             : {CLEANED_CSV_PATH}")
    print(f"Saved data quality report     : {DATA_QUALITY_REPORT_PATH}")


if __name__ == "__main__":
    main()
