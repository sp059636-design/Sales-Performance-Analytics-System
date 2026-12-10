"""Reusable data loading, filtering, and KPI calculation helpers for Streamlit."""

from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable, Optional, Tuple

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CLEANED_CSV = PROJECT_ROOT / "data" / "processed" / "superstore_cleaned.csv"


@dataclass
class DashboardKPIs:
    """Aggregated business metrics for the active filter selection."""

    total_sales: float
    total_orders: int
    total_quantity: int
    avg_order_value: float
    total_profit: float
    profit_margin_pct: float
    total_line_items: int


def load_cleaned_sales(csv_path: Path = DEFAULT_CLEANED_CSV) -> pd.DataFrame:
    """Load the cleaned dataset and parse dates for dashboard filtering."""
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found at '{csv_path}'. "
            "Run `python -m src.run_cleaning` first to generate it."
        )

    df = pd.read_csv(csv_path, dtype={"Postal Code": "string"}, encoding="utf-8")
    if df.empty:
        return df

    df["Order Date"] = pd.to_datetime(df["Order Date"], format="%Y-%m-%d", errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="%Y-%m-%d", errors="coerce")
    df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)
    return df


def filter_sales_data(
    df: pd.DataFrame,
    date_range: Optional[Tuple[date, date]] = None,
    regions: Optional[Iterable[str]] = None,
    categories: Optional[Iterable[str]] = None,
    sub_categories: Optional[Iterable[str]] = None,
    segments: Optional[Iterable[str]] = None,
    ship_modes: Optional[Iterable[str]] = None,
) -> pd.DataFrame:
    """Apply interactive sidebar filters to the sales DataFrame safely."""
    if df.empty:
        return df.copy()

    mask = pd.Series(True, index=df.index)

    if date_range is not None and len(date_range) == 2:
        start_dt = pd.Timestamp(date_range[0])
        end_dt = pd.Timestamp(date_range[1])
        mask &= (df["Order Date"] >= start_dt) & (df["Order Date"] <= end_dt)

    filter_pairs = [
        ("Region", regions),
        ("Category", categories),
        ("Sub-Category", sub_categories),
        ("Segment", segments),
        ("Ship Mode", ship_modes),
    ]
    for col, selected in filter_pairs:
        if selected is not None:
            selected_list = list(selected)
            mask &= df[col].isin(selected_list)

    return df.loc[mask].copy()


def compute_kpis(df: pd.DataFrame) -> DashboardKPIs:
    """Compute core KPIs, handling empty DataFrames without division errors."""
    if df.empty:
        return DashboardKPIs(
            total_sales=0.0,
            total_orders=0,
            total_quantity=0,
            avg_order_value=0.0,
            total_profit=0.0,
            profit_margin_pct=0.0,
            total_line_items=0,
        )

    total_sales = float(df["Sales"].sum())
    total_orders = int(df["Order ID"].nunique())
    total_quantity = int(df["Quantity"].sum())
    total_profit = float(df["Profit"].sum())
    avg_order_value = total_sales / total_orders if total_orders > 0 else 0.0
    profit_margin_pct = (total_profit / total_sales * 100.0) if total_sales > 0 else 0.0

    return DashboardKPIs(
        total_sales=total_sales,
        total_orders=total_orders,
        total_quantity=total_quantity,
        avg_order_value=avg_order_value,
        total_profit=total_profit,
        profit_margin_pct=profit_margin_pct,
        total_line_items=len(df),
    )


def get_monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate monthly Sales, Profit, Orders, and MoM Growth %."""
    if df.empty:
        return pd.DataFrame(
            columns=["YearMonth", "Sales", "Profit", "Orders", "MoM Growth %"]
        )

    monthly = (
        df.groupby("YearMonth", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("YearMonth")
        .reset_index(drop=True)
    )
    monthly["MoM Growth %"] = monthly["Sales"].pct_change() * 100.0
    return monthly


def get_top_products(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Return Top N products ranked by Total Sales."""
    if df.empty:
        return pd.DataFrame(
            columns=["Product Key", "Product Name", "Category", "Sales", "Profit", "Quantity"]
        )

    return (
        df.groupby(["Product Key", "Product Name", "Category"], as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum"),
        )
        .sort_values("Sales", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )


def get_regional_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate Sales, Profit, Orders, and Profit Margin % by Region."""
    if df.empty:
        return pd.DataFrame(
            columns=["Region", "Sales", "Profit", "Orders", "Quantity", "Margin %"]
        )

    regional = (
        df.groupby("Region", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
            Quantity=("Quantity", "sum"),
        )
        .sort_values("Sales", ascending=False)
        .reset_index(drop=True)
    )
    regional["Margin %"] = (regional["Profit"] / regional["Sales"]) * 100.0
    return regional


def get_category_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate Sales, Profit, Quantity, and Margin % by Category."""
    if df.empty:
        return pd.DataFrame(columns=["Category", "Sales", "Profit", "Quantity", "Margin %"])

    cat = (
        df.groupby("Category", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum"),
        )
        .sort_values("Sales", ascending=False)
        .reset_index(drop=True)
    )
    cat["Margin %"] = (cat["Profit"] / cat["Sales"]) * 100.0
    return cat


def get_subcategory_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate Sales, Profit, Quantity, and Average Discount by Category/Sub-Category."""
    if df.empty:
        return pd.DataFrame(
            columns=["Category", "Sub-Category", "Sales", "Profit", "Quantity", "Avg Discount %"]
        )

    sub = (
        df.groupby(["Category", "Sub-Category"], as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum"),
            Avg_Discount=("Discount", "mean"),
        )
        .sort_values("Sales", ascending=False)
        .reset_index(drop=True)
    )
    sub["Avg Discount %"] = sub["Avg_Discount"] * 100.0
    return sub.drop(columns=["Avg_Discount"])


def get_segment_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate Sales, Profit, Orders, and Customers by Segment."""
    if df.empty:
        return pd.DataFrame(columns=["Segment", "Sales", "Profit", "Orders", "Customers"])

    return (
        df.groupby("Segment", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
            Customers=("Customer ID", "nunique"),
        )
        .sort_values("Sales", ascending=False)
        .reset_index(drop=True)
    )


def get_top_customers(df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """Return Top N customers ranked by Total Sales."""
    if df.empty:
        return pd.DataFrame(
            columns=["Customer ID", "Customer Name", "Segment", "Sales", "Profit", "Orders"]
        )

    return (
        df.groupby(["Customer ID", "Customer Name", "Segment"], as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("Sales", ascending=False)
        .head(top_n)
        .reset_index(drop=True)
    )
