"""Reusable data cleaning and validation functions for sales records."""

from dataclasses import dataclass, field
import re
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from src.config import (
    CLEANED_COLUMNS,
    DATE_COLUMNS,
    REQUIRED_RAW_COLUMNS,
    TEXT_COLUMNS,
)
from src.data_loader import RawDatasetBundle


@dataclass
class CleaningReportMetrics:
    """Structured metrics collected before, during, and after cleaning."""

    raw_file_rows: int = 0
    raw_file_columns: int = 0
    trailing_non_order_rows: int = 0
    people_rows: int = 0
    returns_rows: int = 0
    returns_unique_orders: int = 0
    orders_rows_before: int = 0
    orders_rows_after: int = 0
    exact_duplicates_removed: int = 0
    removed_duplicate_details: List[Dict[str, Any]] = field(default_factory=list)
    order_product_pair_duplicates_kept: int = 0
    invalid_records_removed: int = 0
    invalid_record_reasons: List[str] = field(default_factory=list)
    missing_before_full_csv: Dict[str, int] = field(default_factory=dict)
    missing_before_orders: Dict[str, int] = field(default_factory=dict)
    missing_after: Dict[str, int] = field(default_factory=dict)
    text_cells_normalized: int = 0
    postal_codes_zero_padded: int = 0
    postal_codes_missing: int = 0
    invalid_order_dates: int = 0
    invalid_ship_dates: int = 0
    ship_before_order_count: int = 0
    invalid_sales_count: int = 0
    non_positive_sales_count: int = 0
    invalid_quantity_count: int = 0
    non_positive_quantity_count: int = 0
    negative_profit_count: int = 0
    zero_profit_count: int = 0
    product_id_multi_name_count: int = 0
    product_name_multi_id_count: int = 0
    unique_product_keys: int = 0
    total_sales_before: float = 0.0
    total_sales_after: float = 0.0
    total_quantity_before: int = 0
    total_quantity_after: int = 0
    total_profit_before: float = 0.0
    total_profit_after: float = 0.0
    raw_sha256_before: str = ""
    raw_sha256_after: str = ""


def validate_required_columns(df: pd.DataFrame) -> None:
    """Ensure all required columns are present in the input DataFrame."""
    missing_cols = [col for col in REQUIRED_RAW_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")


def _normalize_single_text(value: Any) -> Any:
    """Normalize non-breaking spaces and repeated whitespace in one text value."""
    if pd.isna(value):
        return pd.NA
    text = str(value).replace("\xa0", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text if text != "" else pd.NA


def clean_text_columns(
    df: pd.DataFrame, text_columns: List[str]
) -> Tuple[pd.DataFrame, int]:
    """Normalize whitespace and non-breaking spaces across all text columns.

    Returns:
        Tuple of (updated DataFrame, count of cells whose text changed).
    """
    cleaned = df.copy()
    changed_cells = 0

    for col in text_columns:
        if col not in cleaned.columns:
            continue
        original = cleaned[col].astype("object")
        normalized = original.apply(_normalize_single_text)
        # Count differences where original string differs from normalized value
        diff_mask = original.fillna("") != normalized.fillna("")
        changed_cells += int(diff_mask.sum())
        cleaned[col] = normalized

    return cleaned, changed_cells


def clean_postal_codes(series: pd.Series) -> Tuple[pd.Series, int, int]:
    """Preserve missing postal codes and zero-pad 4-digit US ZIP codes to 5 chars.

    Returns:
        Tuple of (cleaned Series, count zero-padded, count missing).
    """
    zero_padded_count = 0
    missing_count = 0
    cleaned_values: List[Any] = []

    for val in series:
        if pd.isna(val) or str(val).strip() == "":
            cleaned_values.append(pd.NA)
            missing_count += 1
            continue

        text = str(val).strip()
        # Handle float-like strings such as "42420.0" if loaded numerically
        if re.fullmatch(r"\d+\.0+", text):
            text = text.split(".", maxsplit=1)[0]

        if text.isdigit() and len(text) < 5:
            zero_padded_count += 1
            text = text.zfill(5)

        cleaned_values.append(text)

    return pd.Series(cleaned_values, index=series.index, dtype="object"), zero_padded_count, missing_count


def _parse_date_series(series: pd.Series) -> pd.Series:
    """Parse date strings reliably (M/D/YYYY primary, ISO fallback)."""
    stripped = series.astype("string").str.strip()
    parsed = pd.to_datetime(stripped, format="%m/%d/%Y", errors="coerce")
    unparsed_mask = parsed.isna() & stripped.notna() & (stripped != "")
    if unparsed_mask.any():
        fallback = pd.to_datetime(stripped[unparsed_mask], format="mixed", errors="coerce")
        parsed.loc[unparsed_mask] = fallback
    return parsed


def parse_and_validate_dates(
    df: pd.DataFrame, date_columns: List[str]
) -> Tuple[pd.DataFrame, Dict[str, int], int]:
    """Parse date columns and check for invalid dates or Ship Date < Order Date."""
    cleaned = df.copy()
    invalid_counts: Dict[str, int] = {}

    for col in date_columns:
        parsed = _parse_date_series(cleaned[col])
        invalid_counts[col] = int(parsed.isna().sum())
        cleaned[col] = parsed

    ship_before_order = 0
    if "Order Date" in cleaned.columns and "Ship Date" in cleaned.columns:
        valid_both = cleaned["Order Date"].notna() & cleaned["Ship Date"].notna()
        ship_before_order = int(
            (cleaned.loc[valid_both, "Ship Date"] < cleaned.loc[valid_both, "Order Date"]).sum()
        )

    return cleaned, invalid_counts, ship_before_order


def convert_and_validate_numerics(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Convert numeric columns and gather validation counts without altering Profit."""
    cleaned = df.copy()

    cleaned["Row ID"] = pd.to_numeric(cleaned["Row ID"], errors="coerce")
    cleaned["Quantity"] = pd.to_numeric(cleaned["Quantity"], errors="coerce")
    cleaned["Sales"] = pd.to_numeric(cleaned["Sales"], errors="coerce")
    cleaned["Discount"] = pd.to_numeric(cleaned["Discount"], errors="coerce")
    cleaned["Profit"] = pd.to_numeric(cleaned["Profit"], errors="coerce")

    stats = {
        "invalid_sales": int(cleaned["Sales"].isna().sum()),
        "non_positive_sales": int((cleaned["Sales"] <= 0).sum()),
        "invalid_quantity": int(cleaned["Quantity"].isna().sum()),
        "non_positive_quantity": int((cleaned["Quantity"] <= 0).sum()),
        "negative_profit": int((cleaned["Profit"] < 0).sum()),
        "zero_profit": int((cleaned["Profit"] == 0).sum()),
    }

    # Cast integer columns cleanly when no NaNs exist
    if cleaned["Row ID"].notna().all():
        cleaned["Row ID"] = cleaned["Row ID"].astype("int64")
    if cleaned["Quantity"].notna().all():
        cleaned["Quantity"] = cleaned["Quantity"].astype("int64")

    return cleaned, stats


def remove_exact_order_duplicates(
    df: pd.DataFrame,
) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """Remove duplicate sales rows where every business field matches (ignoring Row ID).

    Distinct line items that share (Order ID, Product ID) but differ in Quantity,
    Sales, Discount, or Profit are preserved.
    """
    business_columns = [col for col in df.columns if col != "Row ID"]
    dup_mask = df.duplicated(subset=business_columns, keep="first")

    removed_details: List[Dict[str, Any]] = []
    if dup_mask.any():
        for _, row in df.loc[dup_mask].iterrows():
            removed_details.append(
                {
                    "Row ID": int(row["Row ID"]) if pd.notna(row["Row ID"]) else None,
                    "Order ID": row["Order ID"],
                    "Product ID": row["Product ID"],
                    "Sales": float(row["Sales"]) if pd.notna(row["Sales"]) else 0.0,
                    "Quantity": int(row["Quantity"]) if pd.notna(row["Quantity"]) else 0,
                    "Profit": float(row["Profit"]) if pd.notna(row["Profit"]) else 0.0,
                }
            )

    deduped = df.loc[~dup_mask].copy().reset_index(drop=True)
    return deduped, removed_details


def add_disambiguated_product_key(
    df: pd.DataFrame,
) -> Tuple[pd.DataFrame, int, int, int]:
    """Create a 1-to-1 `Product Key` without modifying original Product ID or Name.

    When a `Product ID` maps to multiple distinct `Product Name`s, assigns a
    deterministic suffix (`<Product ID>-1`, `<Product ID>-2`, ...) sorted by
    `Product Name`. Single-name Product IDs keep `Product Key == Product ID`.
    """
    cleaned = df.copy()

    pid_name_pairs = (
        cleaned[["Product ID", "Product Name"]]
        .drop_duplicates()
        .sort_values(["Product ID", "Product Name"], kind="mergesort")
        .reset_index(drop=True)
    )

    name_counts_per_id = pid_name_pairs.groupby("Product ID")["Product Name"].transform("count")
    pid_name_pairs["seq"] = pid_name_pairs.groupby("Product ID").cumcount() + 1

    pid_name_pairs["Product Key"] = np.where(
        name_counts_per_id > 1,
        pid_name_pairs["Product ID"] + "-" + pid_name_pairs["seq"].astype(str),
        pid_name_pairs["Product ID"],
    )

    multi_name_ids = int(
        (cleaned.groupby("Product ID")["Product Name"].nunique() > 1).sum()
    )
    multi_id_names = int(
        (cleaned.groupby("Product Name")["Product ID"].nunique() > 1).sum()
    )

    cleaned = cleaned.merge(
        pid_name_pairs[["Product ID", "Product Name", "Product Key"]],
        on=["Product ID", "Product Name"],
        how="left",
        validate="many_to_one",
    )

    unique_keys = int(cleaned["Product Key"].nunique())
    return cleaned, multi_name_ids, multi_id_names, unique_keys


def _count_missing_values(df: pd.DataFrame) -> Dict[str, int]:
    """Count missing or blank string values per column."""
    counts: Dict[str, int] = {}
    for col in df.columns:
        series = df[col]
        is_na = series.isna()
        if pd.api.types.is_string_dtype(series) or series.dtype == "object":
            is_blank = series.fillna("").astype(str).str.strip() == ""
            counts[col] = int((is_na | is_blank).sum())
        else:
            counts[col] = int(is_na.sum())
    return counts


def clean_orders_data(
    orders_df: pd.DataFrame,
    raw_bundle: Optional[RawDatasetBundle] = None,
) -> Tuple[pd.DataFrame, CleaningReportMetrics]:
    """Execute the complete cleaning and validation pipeline on the Orders table.

    Args:
        orders_df: DataFrame containing only the 21-column Orders records.
        raw_bundle: Optional RawDatasetBundle for full-file before/after metrics.

    Returns:
        Tuple of (cleaned DataFrame, CleaningReportMetrics).
    """
    validate_required_columns(orders_df)
    metrics = CleaningReportMetrics()

    if raw_bundle is not None:
        metrics.raw_file_rows = raw_bundle.raw_total_rows
        metrics.raw_file_columns = raw_bundle.raw_column_count
        metrics.trailing_non_order_rows = raw_bundle.trailing_row_count
        metrics.people_rows = len(raw_bundle.people_df)
        metrics.returns_rows = len(raw_bundle.returns_df)
        metrics.returns_unique_orders = (
            int(raw_bundle.returns_df["Order ID"].nunique())
            if not raw_bundle.returns_df.empty
            else 0
        )
        metrics.raw_sha256_before = raw_bundle.raw_sha256
        # Missing counts in full raw CSV if trailing 2-col rows are padded across 21 cols
        orders_missing = _count_missing_values(orders_df)
        full_missing: Dict[str, int] = {}
        for idx, col in enumerate(orders_df.columns):
            extra = raw_bundle.trailing_row_count if idx >= 2 else 0
            full_missing[col] = orders_missing[col] + extra
        metrics.missing_before_full_csv = full_missing
    else:
        metrics.raw_file_rows = len(orders_df)
        metrics.raw_file_columns = len(orders_df.columns)
        metrics.missing_before_full_csv = _count_missing_values(orders_df)

    metrics.orders_rows_before = len(orders_df)
    metrics.missing_before_orders = _count_missing_values(orders_df)

    # 1. Numeric conversion first on raw copy to measure pre-cleaning totals accurately
    working = orders_df.copy()
    working, num_stats = convert_and_validate_numerics(working)
    metrics.total_sales_before = float(working["Sales"].sum())
    metrics.total_quantity_before = int(working["Quantity"].sum())
    metrics.total_profit_before = float(working["Profit"].sum())

    # 2. Clean text columns (non-breaking spaces, repeated whitespace, leading/trailing spaces)
    working, text_changed = clean_text_columns(working, TEXT_COLUMNS)
    metrics.text_cells_normalized = text_changed

    # 3. Clean Postal Code while preserving leading zeros and leaving missing values as NA
    cleaned_postal, zero_padded, postal_missing = clean_postal_codes(working["Postal Code"])
    working["Postal Code"] = cleaned_postal
    metrics.postal_codes_zero_padded = zero_padded
    metrics.postal_codes_missing = postal_missing

    # 4. Parse and validate dates
    working, invalid_date_counts, ship_before_order = parse_and_validate_dates(
        working, DATE_COLUMNS
    )
    metrics.invalid_order_dates = invalid_date_counts.get("Order Date", 0)
    metrics.invalid_ship_dates = invalid_date_counts.get("Ship Date", 0)
    metrics.ship_before_order_count = ship_before_order

    # Record invalid rows if any exist (drop only genuinely invalid rows with documented reason)
    invalid_mask = (
        working["Order Date"].isna()
        | working["Ship Date"].isna()
        | working["Sales"].isna()
        | (working["Sales"] <= 0)
        | working["Quantity"].isna()
        | (working["Quantity"] <= 0)
        | (working["Ship Date"] < working["Order Date"])
    )
    if invalid_mask.any():
        metrics.invalid_records_removed = int(invalid_mask.sum())
        metrics.invalid_record_reasons.append(
            f"Removed {metrics.invalid_records_removed} row(s) with invalid dates, "
            "non-positive Sales/Quantity, or Ship Date < Order Date."
        )
        working = working.loc[~invalid_mask].copy().reset_index(drop=True)

    metrics.invalid_sales_count = num_stats["invalid_sales"]
    metrics.non_positive_sales_count = num_stats["non_positive_sales"]
    metrics.invalid_quantity_count = num_stats["invalid_quantity"]
    metrics.non_positive_quantity_count = num_stats["non_positive_quantity"]

    # 5. Remove exact duplicate order rows (ignoring Row ID)
    working, removed_dups = remove_exact_order_duplicates(working)
    metrics.exact_duplicates_removed = len(removed_dups)
    metrics.removed_duplicate_details = removed_dups

    # Count remaining multi-line (Order ID, Product ID) pairs intentionally retained
    op_counts = working.groupby(["Order ID", "Product ID"]).size()
    metrics.order_product_pair_duplicates_kept = int((op_counts[op_counts > 1] - 1).sum())

    # 6. Disambiguate Product ID -> multiple Product Names via Product Key
    working, multi_name_ids, multi_id_names, unique_keys = add_disambiguated_product_key(
        working
    )
    metrics.product_id_multi_name_count = multi_name_ids
    metrics.product_name_multi_id_count = multi_id_names
    metrics.unique_product_keys = unique_keys

    # Reorder columns consistently and format dates as ISO YYYY-MM-DD for CSV storage
    working = working[CLEANED_COLUMNS].copy()
    for date_col in DATE_COLUMNS:
        working[date_col] = working[date_col].dt.strftime("%Y-%m-%d")

    # 7. Final post-cleaning summary metrics
    metrics.orders_rows_after = len(working)
    metrics.missing_after = _count_missing_values(working)
    metrics.negative_profit_count = int((working["Profit"] < 0).sum())
    metrics.zero_profit_count = int((working["Profit"] == 0).sum())
    metrics.total_sales_after = float(working["Sales"].sum())
    metrics.total_quantity_after = int(working["Quantity"].sum())
    metrics.total_profit_after = float(working["Profit"].sum())

    return working, metrics
