"""Validation, edge-case, and Streamlit dashboard service tests."""

from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from app.charts import (
    build_category_donut_chart,
    build_monthly_trend_chart,
    build_regional_chart,
    build_segment_chart,
    build_subcategory_profit_chart,
    build_top_products_chart,
)
from app.data_service import (
    compute_kpis,
    filter_sales_data,
    get_category_summary,
    get_monthly_trend,
    get_regional_summary,
    get_segment_summary,
    get_subcategory_summary,
    get_top_customers,
    get_top_products,
    load_cleaned_sales,
)
from src.config import REQUIRED_RAW_COLUMNS
from src.data_cleaner import clean_orders_data


def _sample_row(**overrides):
    """Build a valid single-row raw order dictionary for edge-case unit tests."""
    row = {
        "Row ID": "1",
        "Order ID": "CA-2018-100001",
        "Order Date": "11/8/2018",
        "Ship Date": "11/11/2018",
        "Ship Mode": "Standard Class",
        "Customer ID": "CG-12520",
        "Customer Name": "Claire Gute",
        "Segment": "Consumer",
        "Country": "United States",
        "City": "Los Angeles",
        "State": "California",
        "Postal Code": "90036",
        "Region": "West",
        "Product ID": "TEC-PH-10002275",
        "Category": "Technology",
        "Sub-Category": "Phones",
        "Product Name": "Test Phone",
        "Sales": "500.0",
        "Quantity": "2",
        "Discount": "0.1",
        "Profit": "75.0",
    }
    row.update(overrides)
    return row


def test_missing_columns_raises_value_error():
    """Verify cleaner fails explicitly when required columns are missing."""
    df = pd.DataFrame([_sample_row()]).drop(columns=["Sales"])
    with pytest.raises(ValueError, match="Missing required columns"):
        clean_orders_data(df)


def test_empty_dataset_handling():
    """Verify cleaner and dashboard helpers handle empty DataFrames gracefully."""
    empty_raw = pd.DataFrame(columns=REQUIRED_RAW_COLUMNS)
    cleaned, metrics = clean_orders_data(empty_raw)
    assert cleaned.empty
    assert metrics.orders_rows_before == 0
    assert metrics.orders_rows_after == 0

    kpis = compute_kpis(cleaned)
    assert kpis.total_sales == 0.0
    assert kpis.total_orders == 0
    assert kpis.avg_order_value == 0.0
    assert get_monthly_trend(cleaned).empty
    assert get_top_products(cleaned).empty


def test_invalid_dates_quantities_and_incorrect_types_removed():
    """Verify invalid dates, invalid quantities, and bad numeric strings are caught."""
    df = pd.DataFrame(
        [
            _sample_row(
                **{
                    "Row ID": "1",
                    "Order Date": "invalid-date",
                    "Sales": "100.0",
                    "Quantity": "2",
                }
            ),
            _sample_row(
                **{
                    "Row ID": "2",
                    "Order ID": "CA-2018-100002",
                    "Sales": "not-a-number",
                    "Quantity": "2",
                }
            ),
            _sample_row(
                **{
                    "Row ID": "3",
                    "Order ID": "CA-2018-100003",
                    "Sales": "120.0",
                    "Quantity": "0",
                }
            ),
            _sample_row(
                **{
                    "Row ID": "4",
                    "Order ID": "CA-2018-100004",
                    "Sales": "250.0",
                    "Quantity": "-3",
                }
            ),
            _sample_row(
                **{
                    "Row ID": "5",
                    "Order ID": "CA-2018-100005",
                    "Sales": "300.0",
                    "Quantity": "3",
                    "Profit": "-45.5",
                }
            ),
        ]
    )

    cleaned, metrics = clean_orders_data(df)
    assert len(cleaned) == 1
    assert metrics.invalid_records_removed == 4
    assert int(cleaned.iloc[0]["Row ID"]) == 5
    assert float(cleaned.iloc[0]["Profit"]) == -45.5


def test_missing_cleaned_file_raises_helpful_error(tmp_path: Path):
    """Verify dashboard loader raises a clear FileNotFoundError on missing CSV."""
    missing = tmp_path / "does_not_exist.csv"
    with pytest.raises(FileNotFoundError, match="run_cleaning"):
        load_cleaned_sales(missing)


def test_reconciliation_and_aggregations():
    """Verify cleaned CSV totals reconcile exactly across dashboard aggregations."""
    df = load_cleaned_sales()
    kpis = compute_kpis(df)

    # Exact totals reconciliation
    assert kpis.total_line_items == 9993
    assert kpis.total_orders == 5009
    assert kpis.total_quantity == 37871
    assert kpis.total_sales == pytest.approx(2296919.4883, rel=1e-6)
    assert kpis.total_profit == pytest.approx(286409.0805, rel=1e-6)

    # Regional totals sum exactly to overall total sales
    reg_df = get_regional_summary(df)
    assert len(reg_df) == 4
    assert reg_df["Sales"].sum() == pytest.approx(kpis.total_sales, rel=1e-6)
    assert reg_df.iloc[0]["Region"] == "West"

    # Category totals sum exactly to overall total sales
    cat_df = get_category_summary(df)
    assert len(cat_df) == 3
    assert cat_df["Sales"].sum() == pytest.approx(kpis.total_sales, rel=1e-6)
    assert cat_df.iloc[0]["Category"] == "Technology"

    # Monthly trend covers 48 months (2015-01 to 2018-12) and sums to total sales
    monthly_df = get_monthly_trend(df)
    assert len(monthly_df) == 48
    assert monthly_df["Sales"].sum() == pytest.approx(kpis.total_sales, rel=1e-6)
    assert monthly_df.sort_values("Sales", ascending=False).iloc[0]["YearMonth"] == "2018-11"

    # Top 10 products check
    top10 = get_top_products(df, top_n=10)
    assert len(top10) == 10
    assert top10.iloc[0]["Product Name"] == "Canon imageCLASS 2200 Advanced Copier"
    assert top10.iloc[0]["Sales"] == pytest.approx(61599.824, rel=1e-6)

    # Segment and customer checks
    seg_df = get_segment_summary(df)
    assert len(seg_df) == 3
    assert seg_df["Sales"].sum() == pytest.approx(kpis.total_sales, rel=1e-6)
    assert len(get_top_customers(df, top_n=10)) == 10


def test_filter_functionality_and_chart_builders():
    """Verify sidebar filter combinations and Plotly figure generation."""
    df = load_cleaned_sales()

    filtered = filter_sales_data(
        df,
        date_range=(date(2018, 1, 1), date(2018, 12, 31)),
        regions=["West"],
        categories=["Technology"],
        segments=["Consumer"],
    )
    assert not filtered.empty
    assert (filtered["Order Date"].dt.year == 2018).all()
    assert (filtered["Region"] == "West").all()
    assert (filtered["Category"] == "Technology").all()
    assert (filtered["Segment"] == "Consumer").all()

    # Build all 6 Plotly charts on filtered data to confirm zero runtime errors
    assert build_monthly_trend_chart(get_monthly_trend(filtered)).data
    assert build_top_products_chart(get_top_products(filtered)).data
    assert build_regional_chart(get_regional_summary(filtered)).data
    assert build_category_donut_chart(get_category_summary(filtered)).data
    assert build_subcategory_profit_chart(get_subcategory_summary(filtered)).data
    assert build_segment_chart(get_segment_summary(filtered)).data
