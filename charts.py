
import pandas as pd
import plotly.express as px
import streamlit as st


# --------------------------------------------------
# CHART COLOURS
# --------------------------------------------------

COLORS = [
    "#0D9488",
    "#2563EB",
    "#F59E0B",
    "#8B5CF6",
    "#E76F51",
    "#64748B",
    "#DB2777",
    "#16A34A"
]

NAVY = "#172033"
TEXT = "#334155"
GRID = "#E2E8F0"


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def get_column(data, name):

    target = name.lower().replace("_", "").replace(" ", "")

    for column in data.columns:

        current = str(column).lower().replace("_", "").replace(" ", "")

        if current == target:
            return column

    return None
    
def prepare_chart(fig, title):

    fig.update_layout(
        template="plotly_white",

        title=dict(
            text=title,
            font=dict(
                family="Arial",
                size=20,
                color="#172033"
            ),
            x=0.02
        ),

        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Arial",
            size=13,
            color="#263445"
        ),

        margin=dict(
            l=65,
            r=30,
            t=75,
            b=65
        ),

        legend=dict(
            font=dict(
                family="Arial",
                size=13,
                color="#172033"
            ),
            bgcolor="#FFFFFF",
            borderwidth=0
        ),

        hoverlabel=dict(
            bgcolor="#172033",
            font_color="#FFFFFF",
            font_size=13
        )
    )

    # X-axis: make labels and values dark
    fig.update_xaxes(
        title_font=dict(
            family="Arial",
            size=14,
            color="#172033"
        ),
        tickfont=dict(
            family="Arial",
            size=12,
            color="#263445"
        ),
        showgrid=False,
        showline=True,
        linecolor="#CBD5E1",
        linewidth=1,
        zeroline=False,
        automargin=True
    )

    # Y-axis: make labels and values dark
    fig.update_yaxes(
        title_font=dict(
            family="Arial",
            size=14,
            color="#172033"
        ),
        tickfont=dict(
            family="Arial",
            size=12,
            color="#263445"
        ),
        showgrid=True,
        gridcolor="#E2E8F0",
        gridwidth=1,
        showline=False,
        zeroline=False,
        automargin=True
    )

    return fig


    fig.update_xaxes(
        title_font=dict(size=13, color=NAVY),
        tickfont=dict(size=12, color=TEXT),
        showgrid=False,
        linecolor=GRID
    )

    fig.update_yaxes(
        title_font=dict(size=13, color=NAVY),
        tickfont=dict(size=12, color=TEXT),
        showgrid=True,
        gridcolor=GRID,
        zeroline=False
    )

    return fig


def show_chart(fig):

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "displaylogo": False,
            "responsive": True
        }
    )


# --------------------------------------------------
# DAILY SALES TREND
# --------------------------------------------------

def show_sales_trend(data):

    date_col = get_column(data, "Date")
    revenue_col = get_column(data, "Net_Amount")

    if date_col is None or revenue_col is None:
        st.info("Date or Net Amount column is unavailable.")
        return

    temp = data.copy()

    temp[date_col] = pd.to_datetime(
        temp[date_col], errors="coerce"
    )

    temp[revenue_col] = pd.to_numeric(
        temp[revenue_col], errors="coerce"
    )

    result = (
        temp.dropna(subset=[date_col])
        .groupby(date_col)[revenue_col]
        .sum()
        .reset_index()
        .sort_values(date_col)
    )

    fig = px.line(
        result,
        x=date_col,
        y=revenue_col,
        markers=True,
        color_discrete_sequence=["#2563EB"]
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=7),
        hovertemplate="Date: %{x|%d %b %Y}<br>Revenue: ₹%{y:,.0f}<extra></extra>"
    )

    fig = prepare_chart(fig, "Daily Sales Trend")

    fig.update_xaxes(title="Date")
    fig.update_yaxes(title="Net Revenue (₹)")

    show_chart(fig)


# --------------------------------------------------
# MONTHLY SALES
# --------------------------------------------------

def show_monthly_sales(data):

    date_col = get_column(data, "Date")
    revenue_col = get_column(data, "Net_Amount")

    if date_col is None or revenue_col is None:
        return

    temp = data.copy()

    temp[date_col] = pd.to_datetime(
        temp[date_col], errors="coerce"
    )

    temp[revenue_col] = pd.to_numeric(
        temp[revenue_col], errors="coerce"
    )

    temp = temp.dropna(subset=[date_col])

    temp["Month"] = temp[date_col].dt.to_period("M")

    result = (
        temp.groupby("Month")[revenue_col]
        .sum()
        .reset_index()
    )

    result["Month"] = result["Month"].astype(str)

    fig = px.bar(
        result,
        x="Month",
        y=revenue_col,
        text_auto=".2s",
        color_discrete_sequence=["#0D9488"]
    )

    fig.update_traces(
        textfont=dict(color=NAVY, size=11),
        hovertemplate="Month: %{x}<br>Revenue: ₹%{y:,.0f}<extra></extra>"
    )

    fig = prepare_chart(fig, "Monthly Revenue")

    fig.update_xaxes(title="Month")
    fig.update_yaxes(title="Net Revenue (₹)")

    show_chart(fig)


# --------------------------------------------------
# STORE-WISE SALES
# --------------------------------------------------

def show_store_sales(data):

    store_col = get_column(data, "Store_ID")
    revenue_col = get_column(data, "Net_Amount")

    if store_col is None or revenue_col is None:
        return

    result = (
        data.groupby(store_col)[revenue_col]
        .sum()
        .reset_index()
        .sort_values(revenue_col, ascending=False)
    )

    fig = px.bar(
        result,
        x=store_col,
        y=revenue_col,
        text_auto=".2s",
        color=store_col,
        color_discrete_sequence=COLORS
    )

    fig.update_traces(
        textfont=dict(color=NAVY),
        hovertemplate="Store: %{x}<br>Revenue: ₹%{y:,.0f}<extra></extra>"
    )

    fig = prepare_chart(fig, "Store-wise Revenue")

    fig.update_xaxes(title="Store")
    fig.update_yaxes(title="Net Revenue (₹)")

    show_chart(fig)


# --------------------------------------------------
# PRODUCT-WISE SALES
# --------------------------------------------------

def show_product_sales(data):

    product_col = get_column(data, "Product_Name")
    revenue_col = get_column(data, "Net_Amount")

    if product_col is None or revenue_col is None:
        return

    result = (
        data.groupby(product_col)[revenue_col]
        .sum()
        .reset_index()
        .sort_values(revenue_col, ascending=False)
        .head(10)
    )

    fig = px.bar(
        result,
        x=revenue_col,
        y=product_col,
        orientation="h",
        text_auto=".2s",
        color_discrete_sequence=["#8B5CF6"]
    )

    fig.update_traces(
        textfont=dict(color=NAVY),
        hovertemplate="Product: %{y}<br>Revenue: ₹%{x:,.0f}<extra></extra>"
    )

    fig.update_yaxes(categoryorder="total ascending")

    fig = prepare_chart(fig, "Top 10 Products by Revenue")

    fig.update_xaxes(title="Net Revenue (₹)")
    fig.update_yaxes(title="Product")

    show_chart(fig)


# --------------------------------------------------
# PAYMENT METHOD
# --------------------------------------------------

def show_payment_sales(data):

    payment_col = get_column(data, "Payment_Method")
    revenue_col = get_column(data, "Net_Amount")

    if payment_col is None or revenue_col is None:
        return

    result = (
        data.groupby(payment_col)[revenue_col]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        result,
        names=payment_col,
        values=revenue_col,
        hole=0.55,
        color_discrete_sequence=COLORS
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        textfont=dict(color="#FFFFFF", size=12),
        hovertemplate="%{label}<br>Revenue: ₹%{value:,.0f}<br>Share: %{percent}<extra></extra>"
    )

    fig = prepare_chart(fig, "Payment Method Distribution")

    show_chart(fig)


# --------------------------------------------------
# CHANNEL-WISE SALES
# --------------------------------------------------

def show_channel_sales(data):

    channel_col = get_column(data, "Channel")
    revenue_col = get_column(data, "Net_Amount")

    if channel_col is None or revenue_col is None:
        return

    result = (
        data.groupby(channel_col)[revenue_col]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        result,
        names=channel_col,
        values=revenue_col,
        hole=0.55,
        color_discrete_sequence=COLORS
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        textfont=dict(color="#FFFFFF", size=12),
        hovertemplate="%{label}<br>Revenue: ₹%{value:,.0f}<br>Share: %{percent}<extra></extra>"
    )

    fig = prepare_chart(fig, "Channel-wise Sales")

    show_chart(fig)


# --------------------------------------------------
# WEEKLY SALES
# --------------------------------------------------

def show_weekly_sales(data):

    week_col = get_column(data, "Weeks")
    revenue_col = get_column(data, "Net_Amount")

    if week_col is None or revenue_col is None:
        st.info("Week column is unavailable.")
        return

    result = (
        data.groupby(week_col)[revenue_col]
        .sum()
        .reset_index()
    )

    result[week_col] = result[week_col].astype(str)

    fig = px.bar(
        result,
        x=week_col,
        y=revenue_col,
        text_auto=".2s",
        color_discrete_sequence=["#F59E0B"]
    )

    fig.update_traces(
        textfont=dict(color=NAVY),
        hovertemplate="Week: %{x}<br>Revenue: ₹%{y:,.0f}<extra></extra>"
    )

    fig = prepare_chart(fig, "Weekly Revenue Comparison")

    fig.update_xaxes(title="Week")
    fig.update_yaxes(title="Net Revenue (₹)")

    show_chart(fig)


# --------------------------------------------------
# QUANTITY SOLD
# --------------------------------------------------

def show_quantity_sales(data):

    product_col = get_column(data, "Product_Name")
    qty_col = get_column(data, "Qty")

    if product_col is None or qty_col is None:
        return

    temp = data.copy()

    temp[qty_col] = pd.to_numeric(
        temp[qty_col], errors="coerce"
    )

    result = (
        temp.groupby(product_col)[qty_col]
        .sum()
        .reset_index()
        .sort_values(qty_col, ascending=False)
        .head(10)
    )

    fig = px.bar(
        result,
        x=product_col,
        y=qty_col,
        text_auto=True,
        color_discrete_sequence=["#E76F51"]
    )

    fig.update_traces(
        textfont=dict(color=NAVY),
        hovertemplate="Product: %{x}<br>Quantity: %{y:,.0f}<extra></extra>"
    )

    fig = prepare_chart(fig, "Top 10 Products by Quantity Sold")

    fig.update_xaxes(title="Product")
    fig.update_yaxes(title="Quantity Sold")

    show_chart(fig)
