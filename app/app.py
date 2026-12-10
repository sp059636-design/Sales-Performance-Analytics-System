"""Streamlit interactive dashboard for the Sales Performance Analytics System."""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# Ensure project root is on sys.path so `app.*` imports work cleanly via `streamlit run app/app.py`
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.charts import (  # noqa: E402
    build_category_donut_chart,
    build_monthly_trend_chart,
    build_regional_chart,
    build_segment_chart,
    build_subcategory_profit_chart,
    build_top_products_chart,
)
from app.data_service import (  # noqa: E402
    DEFAULT_CLEANED_CSV,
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

st.set_page_config(
    page_title="Sales Performance Analytics System",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# High-contrast styling for KPI cards (dark readable text on light card surfaces)
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.25rem;
        }
        div[data-testid="stMetric"] {
            background-color: #F8FAFC;
            border: 1px solid #CBD5E1;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.06);
            min-height: 102px;
        }
        div[data-testid="stMetricLabel"],
        div[data-testid="stMetricLabel"] p,
        div[data-testid="stMetricLabel"] label {
            color: #475569 !important;
            font-size: 0.9rem !important;
            font-weight: 600 !important;
            white-space: normal !important;
            overflow: visible !important;
        }
        div[data-testid="stMetricValue"],
        div[data-testid="stMetricValue"] > div {
            color: #0F172A !important;
            font-size: clamp(1.35rem, 1.9vw, 1.85rem) !important;
            font-weight: 700 !important;
            line-height: 1.25 !important;
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: unset !important;
        }
        div[data-testid="stVerticalBlock"] > div:has(div[data-testid="stMetric"]) {
            margin-bottom: 0.25rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Loading cleaned sales data...")
def cached_load_data(csv_path: str) -> pd.DataFrame:
    """Cache the cleaned dataset in memory for fast interactive filtering."""
    return load_cleaned_sales(Path(csv_path))


def render_kpi_row(filtered_df: pd.DataFrame) -> None:
    """Render top KPI summary cards in two responsive 3-column rows."""
    kpis = compute_kpis(filtered_df)

    # Two 3-column rows give currency values plenty of width so numbers never truncate
    row1_c1, row1_c2, row1_c3 = st.columns(3, gap="medium")
    row1_c1.metric("Total Sales", f"${kpis.total_sales:,.2f}")
    row1_c2.metric("Total Profit", f"${kpis.total_profit:,.2f}")
    row1_c3.metric("Profit Margin", f"{kpis.profit_margin_pct:.2f}%")

    row2_c1, row2_c2, row2_c3 = st.columns(3, gap="medium")
    row2_c1.metric("Total Orders", f"{kpis.total_orders:,}")
    row2_c2.metric("Total Quantity", f"{kpis.total_quantity:,}")
    row2_c3.metric("Avg Order Value", f"${kpis.avg_order_value:,.2f}")


def main() -> None:
    """Main entry point for the Streamlit dashboard."""
    st.title("📊 Sales Performance Analytics System")
    st.caption(
        "Interactive retail sales analytics powered by Python, Pandas, Plotly, and Streamlit."
    )

    try:
        raw_df = cached_load_data(str(DEFAULT_CLEANED_CSV))
    except FileNotFoundError as exc:
        st.error(str(exc))
        st.info(
            "Please run `python -m src.run_cleaning` from the `sales-performance-analytics-system/` "
            "folder to generate `data/processed/superstore_cleaned.csv`, then refresh this page."
        )
        st.stop()
    except Exception as exc:  # pragma: no cover - defensive UI guard
        st.error(f"Unable to load cleaned dataset: {exc}")
        st.stop()

    if raw_df.empty:
        st.warning("The cleaned dataset is empty. No records to display.")
        st.stop()

    # --- Sidebar Filters ---
    st.sidebar.header("Filter Sales Data")

    min_date = raw_df["Order Date"].min().date()
    max_date = raw_df["Order Date"].max().date()
    selected_dates = st.sidebar.date_input(
        "Order Date Range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if not isinstance(selected_dates, tuple) or len(selected_dates) != 2:
        selected_dates = (min_date, max_date)

    region_options = sorted(raw_df["Region"].dropna().unique().tolist())
    selected_regions = st.sidebar.multiselect(
        "Region", options=region_options, default=region_options
    )

    category_options = sorted(raw_df["Category"].dropna().unique().tolist())
    selected_categories = st.sidebar.multiselect(
        "Category", options=category_options, default=category_options
    )

    subcat_options = sorted(
        raw_df.loc[raw_df["Category"].isin(selected_categories), "Sub-Category"]
        .dropna()
        .unique()
        .tolist()
    )
    selected_subcats = st.sidebar.multiselect(
        "Sub-Category", options=subcat_options, default=subcat_options
    )

    segment_options = sorted(raw_df["Segment"].dropna().unique().tolist())
    selected_segments = st.sidebar.multiselect(
        "Customer Segment", options=segment_options, default=segment_options
    )

    ship_options = sorted(raw_df["Ship Mode"].dropna().unique().tolist())
    selected_ship_modes = st.sidebar.multiselect(
        "Ship Mode", options=ship_options, default=ship_options
    )

    filtered_df = filter_sales_data(
        raw_df,
        date_range=selected_dates,
        regions=selected_regions,
        categories=selected_categories,
        sub_categories=selected_subcats,
        segments=selected_segments,
        ship_modes=selected_ship_modes,
    )

    if filtered_df.empty:
        st.warning("No transactions match the selected filters. Adjust sidebar filters to view results.")
        st.stop()

    render_kpi_row(filtered_df)
    st.divider()

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            "📈 Trends & Top Products",
            "📦 Category Analysis",
            "🌎 Regional & Customers",
            "🗂️ Data Overview",
            "💡 Business Insights",
            "ℹ️ About Project",
        ]
    )

    with tab1:
        monthly_df = get_monthly_trend(filtered_df)
        st.plotly_chart(build_monthly_trend_chart(monthly_df), width="stretch")

        top_products_df = get_top_products(filtered_df, top_n=10)
        col_left, col_right = st.columns([3, 2])
        with col_left:
            st.plotly_chart(
                build_top_products_chart(top_products_df), width="stretch"
            )
        with col_right:
            st.subheader("Top 10 Products Table")
            st.dataframe(
                top_products_df[["Product Name", "Category", "Sales", "Profit", "Quantity"]],
                width="stretch",
                hide_index=True,
            )

    with tab2:
        cat_df = get_category_summary(filtered_df)
        subcat_df = get_subcategory_summary(filtered_df)

        c_left, c_right = st.columns([1, 1])
        with c_left:
            st.plotly_chart(build_category_donut_chart(cat_df), width="stretch")
        with c_right:
            st.plotly_chart(
                build_subcategory_profit_chart(subcat_df), width="stretch"
            )

        st.subheader("Sub-Category Sales & Profit Breakdown")
        st.dataframe(subcat_df, width="stretch", hide_index=True)

    with tab3:
        regional_df = get_regional_summary(filtered_df)
        segment_df = get_segment_summary(filtered_df)
        top_customers_df = get_top_customers(filtered_df, top_n=10)

        r_left, r_right = st.columns([1, 1])
        with r_left:
            st.plotly_chart(build_regional_chart(regional_df), width="stretch")
        with r_right:
            st.plotly_chart(build_segment_chart(segment_df), width="stretch")

        st.subheader("Regional Summary")
        st.dataframe(regional_df, width="stretch", hide_index=True)

        st.subheader("Top 10 Customers by Sales")
        st.dataframe(top_customers_df, width="stretch", hide_index=True)

    with tab4:
        st.subheader("Filtered Dataset Overview")
        m1, m2, m3, m4 = st.columns(4, gap="medium")
        m1.metric("Filtered Line Items", f"{len(filtered_df):,}")
        m2.metric("Columns", f"{filtered_df.shape[1] - 1}")  # excluding helper YearMonth
        m3.metric("Unique Products", f"{filtered_df['Product Key'].nunique():,}")
        m4.metric("Unique Customers", f"{filtered_df['Customer ID'].nunique():,}")

        preview_cols = [c for c in filtered_df.columns if c != "YearMonth"]
        st.dataframe(filtered_df[preview_cols].head(100), width="stretch")

        csv_bytes = filtered_df[preview_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Filtered Data (CSV)",
            data=csv_bytes,
            file_name="superstore_filtered.csv",
            mime="text/csv",
        )

    with tab5:
        st.subheader("Key Business Insights (Computed from Current Selection)")
        reg = get_regional_summary(filtered_df)
        cat = get_category_summary(filtered_df)
        sub = get_subcategory_summary(filtered_df)
        seg = get_segment_summary(filtered_df)
        monthly = get_monthly_trend(filtered_df)

        best_region = reg.iloc[0]
        best_cat = cat.iloc[0]
        best_seg = seg.iloc[0]
        top_month = monthly.sort_values("Sales", ascending=False).iloc[0]
        loss_subcats = sub[sub["Profit"] < 0]

        st.markdown(
            f"""
            - **Leading Region**: **{best_region['Region']}** leads revenue with
              **${best_region['Sales']:,.2f}** and **${best_region['Profit']:,.2f}** profit
              ({best_region['Margin %']:.2f}% margin).
            - **Top Product Category**: **{best_cat['Category']}** contributes
              **${best_cat['Sales']:,.2f}** in sales with **{best_cat['Margin %']:.2f}%** profit margin.
            - **Dominant Customer Segment**: **{best_seg['Segment']}** generates
              **${best_seg['Sales']:,.2f}** across **{best_seg['Orders']:,}** orders.
            - **Peak Sales Month**: **{top_month['YearMonth']}** achieved the highest monthly
              sales at **${top_month['Sales']:,.2f}**.
            - **Profitability Risk Check**: **{(filtered_df['Profit'] < 0).sum():,}** line items
              in the current selection are loss-making (`Profit < 0`).
            """
        )
        if not loss_subcats.empty:
            names = ", ".join(loss_subcats["Sub-Category"].tolist())
            st.warning(
                f"Sub-categories with net negative profit in the current selection: **{names}**."
            )

    with tab6:
        st.subheader("About Sales Performance Analytics System")
        st.markdown(
            """
            **Sales Performance Analytics System** is an end-to-end retail analytics project
            designed to clean raw transactional data, model it in Oracle SQL, and deliver
            actionable KPIs via Power BI and Streamlit.

            - **Tech Stack**: Python, Pandas, NumPy, Oracle SQL, Power BI, Streamlit, Plotly, Pytest
            - **Dataset**: Sample Superstore US Retail Sales (`data/processed/superstore_cleaned.csv`)
            - **Architecture**:
              1. Raw data ingestion & automated quality cleaning (`src/`)
              2. Star schema modeling & analytical views (`sql/`)
              3. Executive BI reporting (`powerbi/`)
              4. Interactive web analytics dashboard (`app/`)
            - **Security**: No credentials or secrets are stored in source code; Oracle connection
              parameters are configured exclusively via `.env`.
            """
        )


if __name__ == "__main__":
    main()
