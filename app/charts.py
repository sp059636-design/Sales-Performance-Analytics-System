"""Plotly chart builders for the Sales Performance Analytics Streamlit app."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

COLOR_PALETTE = ["#1E40AF", "#0D9488", "#D97706", "#7C3AED", "#0284C7", "#DC2626"]


def _apply_readable_layout(
    fig: go.Figure,
    title: str,
    xaxis_title: str = "",
    yaxis_title: str = "",
    height: int = 420,
    show_legend: bool = True,
) -> go.Figure:
    """Apply consistent light-background, high-contrast typography to all charts."""
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=height,
        font=dict(
            family="Segoe UI, Inter, Arial, sans-serif",
            size=13,
            color="#1E293B",
        ),
        title=dict(
            text=f"<b>{title}</b>",
            font=dict(size=16, color="#0F172A"),
            x=0.01,
            xanchor="left",
        ),
        showlegend=show_legend,
        legend=dict(
            font=dict(size=12, color="#1E293B"),
            bgcolor="rgba(255, 255, 255, 0.85)",
        ),
        xaxis=dict(
            title=dict(text=xaxis_title, font=dict(size=13, color="#334155")),
            tickfont=dict(size=12, color="#334155"),
            gridcolor="#E2E8F0",
            automargin=True,
        ),
        yaxis=dict(
            title=dict(text=yaxis_title, font=dict(size=13, color="#334155")),
            tickfont=dict(size=12, color="#334155"),
            gridcolor="#E2E8F0",
            automargin=True,
        ),
        margin=dict(l=24, r=24, t=60, b=28),
    )
    return fig


def build_monthly_trend_chart(monthly_df: pd.DataFrame) -> go.Figure:
    """Create a line chart showing monthly sales and profit trends."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly_df["YearMonth"],
            y=monthly_df["Sales"],
            mode="lines+markers",
            name="Monthly Sales",
            line=dict(color="#1E40AF", width=3),
            marker=dict(size=6),
            hovertemplate="<b>%{x}</b><br>Sales: $%{y:,.2f}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=monthly_df["YearMonth"],
            y=monthly_df["Profit"],
            mode="lines+markers",
            name="Monthly Profit",
            line=dict(color="#0D9488", width=2.5, dash="dot"),
            marker=dict(size=5),
            hovertemplate="<b>%{x}</b><br>Profit: $%{y:,.2f}<extra></extra>",
        )
    )
    _apply_readable_layout(
        fig,
        title="Monthly Sales & Profit Trend",
        xaxis_title="Month",
        yaxis_title="Amount (USD)",
        height=430,
    )
    fig.update_layout(
        hovermode="x unified",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=12, color="#1E293B"),
        ),
    )
    fig.update_xaxes(tickangle=-35, nticks=16)
    fig.update_yaxes(tickprefix="$", separatethousands=True)
    return fig


def build_top_products_chart(top_products_df: pd.DataFrame) -> go.Figure:
    """Create a horizontal bar chart of Top 10 products by Sales."""
    ordered = top_products_df.sort_values("Sales", ascending=True).copy()
    ordered["Short Name"] = ordered["Product Name"].str.slice(0, 42) + ordered[
        "Product Name"
    ].apply(lambda s: "..." if len(s) > 42 else "")

    fig = px.bar(
        ordered,
        x="Sales",
        y="Short Name",
        color="Category",
        orientation="h",
        color_discrete_sequence=COLOR_PALETTE,
        hover_data={
            "Product Name": True,
            "Short Name": False,
            "Sales": ":,.2f",
            "Profit": ":,.2f",
            "Quantity": True,
        },
    )
    _apply_readable_layout(
        fig,
        title="Top 10 Products by Sales",
        xaxis_title="Total Sales (USD)",
        yaxis_title="",
        height=460,
    )
    fig.update_xaxes(tickprefix="$", separatethousands=True)
    return fig


def build_regional_chart(regional_df: pd.DataFrame) -> go.Figure:
    """Create a grouped bar chart comparing Regional Sales and Profit."""
    melted = regional_df.melt(
        id_vars="Region",
        value_vars=["Sales", "Profit"],
        var_name="Metric",
        value_name="Amount",
    )
    fig = px.bar(
        melted,
        x="Region",
        y="Amount",
        color="Metric",
        barmode="group",
        color_discrete_map={"Sales": "#1E40AF", "Profit": "#0D9488"},
        text_auto=".3s",
    )
    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=12, color="#0F172A"),
    )
    _apply_readable_layout(
        fig,
        title="Regional Sales vs. Profit",
        xaxis_title="Region",
        yaxis_title="Amount (USD)",
        height=430,
    )
    fig.update_yaxes(tickprefix="$", separatethousands=True)
    return fig


def build_category_donut_chart(category_df: pd.DataFrame) -> go.Figure:
    """Create a donut chart showing Category-wise Sales share."""
    fig = px.pie(
        category_df,
        names="Category",
        values="Sales",
        hole=0.52,
        color_discrete_sequence=COLOR_PALETTE,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        textfont=dict(size=13, color="#FFFFFF"),
        hovertemplate="<b>%{label}</b><br>Sales: $%{value:,.2f}<br>Share: %{percent}<extra></extra>",
    )
    _apply_readable_layout(
        fig,
        title="Sales Share by Category",
        height=440,
    )
    return fig


def build_subcategory_profit_chart(subcat_df: pd.DataFrame) -> go.Figure:
    """Create a horizontal bar chart showing Sub-Category Profit colored by Category."""
    ordered = subcat_df.sort_values("Profit", ascending=True)
    fig = px.bar(
        ordered,
        x="Profit",
        y="Sub-Category",
        color="Category",
        orientation="h",
        color_discrete_sequence=COLOR_PALETTE,
        hover_data={"Sales": ":,.2f", "Profit": ":,.2f", "Avg Discount %": ":.1f"},
    )
    _apply_readable_layout(
        fig,
        title="Sub-Category Profitability Analysis",
        xaxis_title="Total Profit (USD)",
        yaxis_title="",
        height=500,
    )
    fig.update_xaxes(tickprefix="$", separatethousands=True)
    return fig


def build_segment_chart(segment_df: pd.DataFrame) -> go.Figure:
    """Create a bar chart comparing Sales across Customer Segments."""
    fig = px.bar(
        segment_df,
        x="Segment",
        y="Sales",
        color="Segment",
        color_discrete_sequence=COLOR_PALETTE,
        text_auto=".3s",
        hover_data={"Profit": ":,.2f", "Orders": True, "Customers": True},
    )
    fig.update_traces(
        textposition="outside",
        cliponaxis=False,
        textfont=dict(size=12, color="#0F172A"),
    )
    _apply_readable_layout(
        fig,
        title="Sales by Customer Segment",
        xaxis_title="Customer Segment",
        yaxis_title="Total Sales (USD)",
        height=430,
        show_legend=False,
    )
    fig.update_yaxes(tickprefix="$", separatethousands=True)
    return fig
