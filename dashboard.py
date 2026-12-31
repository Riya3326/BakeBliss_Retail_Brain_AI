
import pandas as pd
import streamlit as st

from modules.charts import (
    show_sales_trend,
    show_monthly_sales,
    show_store_sales,
    show_product_sales,
    show_payment_sales,
    show_channel_sales,
    show_weekly_sales,
    show_quantity_sales
)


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


def money(value):
    return f"₹{value:,.0f}"


def apply_filter(data, column, selected_value):

    if column is None or selected_value == "All":
        return data

    return data[data[column] == selected_value]


# --------------------------------------------------
# DASHBOARD FILTERS
# --------------------------------------------------

def show_filter_section(data):

    original = data.copy()
    filtered = data.copy()

    date_col = get_column(data, "Date")
    store_col = get_column(data, "Store_ID")
    product_col = get_column(data, "Product_Name")
    channel_col = get_column(data, "Channel")
    payment_col = get_column(data, "Payment_Method")
    order_col = get_column(data, "Order_Type")
    week_col = get_column(data, "Weeks")

    if date_col:
        original[date_col] = pd.to_datetime(
            original[date_col], errors="coerce"
        )
        filtered[date_col] = pd.to_datetime(
            filtered[date_col], errors="coerce"
        )

    st.markdown("## Sales Filters")

    st.caption(
        "Select any filter independently. "
        "Keep it as All if you do not want to filter by that category."
    )

    # First row
    col1, col2, col3 = st.columns(3)

    with col1:

        if store_col:

            stores = sorted(
                original[store_col].dropna().unique().tolist(),
                key=str
            )

            selected_store = st.selectbox(
                "Store",
                ["All"] + stores,
                key="dashboard_store",
                help="Choose a bakery store to see its sales."
            )

            filtered = apply_filter(
                filtered, store_col, selected_store
            )

    with col2:

        if date_col:

            months = sorted(
                original[date_col]
                .dropna()
                .dt.strftime("%B %Y")
                .unique()
                .tolist()
            )

            selected_month = st.selectbox(
                "Month",
                ["All"] + months,
                key="dashboard_month",
                help="Choose a month to see its sales."
            )

            if selected_month != "All":

                filtered = filtered[
                    filtered[date_col].dt.strftime("%B %Y")
                    == selected_month
                ]

    with col3:

        if week_col:

            weeks = sorted(
                original[week_col].dropna().unique().tolist(),
                key=str
            )

            selected_week = st.selectbox(
                "Week",
                ["All"] + weeks,
                key="dashboard_week",
                help="Choose a week to see its sales."
            )

            filtered = apply_filter(
                filtered, week_col, selected_week
            )

    # Second row
    col4, col5, col6 = st.columns(3)

    with col4:

        if product_col:

            products = sorted(
                original[product_col].dropna().unique().tolist(),
                key=str
            )

            selected_product = st.selectbox(
                "Product",
                ["All"] + products,
                key="dashboard_product",
                help="Choose a product to analyse its sales."
            )

            filtered = apply_filter(
                filtered, product_col, selected_product
            )

    with col5:

        if channel_col:

            channels = sorted(
                original[channel_col].dropna().unique().tolist(),
                key=str
            )

            selected_channel = st.selectbox(
                "Sales Channel",
                ["All"] + channels,
                key="dashboard_channel",
                help="Compare online and walk-in sales."
            )

            filtered = apply_filter(
                filtered, channel_col, selected_channel
            )

    with col6:

        if payment_col:

            payments = sorted(
                original[payment_col].dropna().unique().tolist(),
                key=str
            )

            selected_payment = st.selectbox(
                "Payment Method",
                ["All"] + payments,
                key="dashboard_payment",
                help="Filter transactions by payment method."
            )

            filtered = apply_filter(
                filtered, payment_col, selected_payment
            )

    # Third row
    col7, col8 = st.columns(2)

    with col7:

        if order_col:

            order_types = sorted(
                original[order_col].dropna().unique().tolist(),
                key=str
            )

            selected_order = st.selectbox(
                "Order Type",
                ["All"] + order_types,
                key="dashboard_order",
                help="Filter by the type of order."
            )

            filtered = apply_filter(
                filtered, order_col, selected_order
            )

    with col8:

        if date_col:

            valid_dates = original[date_col].dropna()

            if not valid_dates.empty:

                min_date = valid_dates.min().date()
                max_date = valid_dates.max().date()

                selected_dates = st.date_input(
                    "Custom Date Range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    key="dashboard_date_range",
                    help="Choose a start date and end date."
                )

                if (
                    isinstance(selected_dates, (tuple, list))
                    and len(selected_dates) == 2
                ):

                    start_date, end_date = selected_dates

                    filtered = filtered[
                        filtered[date_col].dt.date.between(
                            start_date,
                            end_date
                        )
                    ]

    st.divider()

    st.caption(
        f"Showing {len(filtered):,} records out of "
        f"{len(original):,} total records."
    )

    return filtered


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

def show_kpis(data):

    revenue_col = get_column(data, "Net_Amount")
    gross_col = get_column(data, "Gross_Amount")
    discount_col = get_column(data, "Discount")
    qty_col = get_column(data, "Qty")

    revenue = (
        pd.to_numeric(data[revenue_col], errors="coerce").sum()
        if revenue_col else 0
    )

    gross = (
        pd.to_numeric(data[gross_col], errors="coerce").sum()
        if gross_col else 0
    )

    discount = (
        pd.to_numeric(data[discount_col], errors="coerce").sum()
        if discount_col else 0
    )

    quantity = (
        pd.to_numeric(data[qty_col], errors="coerce").sum()
        if qty_col else 0
    )

    st.markdown("## Business Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Net Revenue",
        money(revenue),
        help="Revenue after discounts."
    )

    col2.metric(
        "Gross Revenue",
        money(gross),
        help="Revenue before discounts."
    )

    col3.metric(
        "Discount Given",
        money(discount),
        help="Total discounts provided."
    )

    col4.metric(
        "Quantity Sold",
        f"{quantity:,.0f}",
        help="Total quantity of products sold."
    )


# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

def show_dashboard(data):

    st.markdown("""
    <div class="dashboard-heading">
        <h1>BAKE BLISS</h1>
        <p>Sales Analytics & Business Intelligence</p>
    </div>
    """, unsafe_allow_html=True)

    if data.empty:

        st.warning(
            "No sales records match the selected filters. "
            "Try changing or clearing a filter."
        )
        return

    show_kpis(data)

    st.divider()

    st.markdown("## Revenue Trends")

    col1, col2 = st.columns(2)

    with col1:
        show_sales_trend(data)

    with col2:
        show_monthly_sales(data)

    st.divider()

    st.markdown("## Store & Product Performance")

    col1, col2 = st.columns(2)

    with col1:
        show_store_sales(data)

    with col2:
        show_product_sales(data)

    st.divider()

    st.markdown("## Sales Distribution")

    col1, col2 = st.columns(2)

    with col1:
        show_payment_sales(data)

    with col2:
        show_channel_sales(data)

    st.divider()

    st.markdown("## Weekly & Quantity Analysis")

    col1, col2 = st.columns(2)

    with col1:
        show_weekly_sales(data)

    with col2:
        show_quantity_sales(data)

    st.divider()

    with st.expander("View Filtered Transaction Records"):

        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

def dashboard_page(data):

    filtered_data = show_filter_section(data)

    show_dashboard(filtered_data)
