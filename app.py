
import streamlit as st

st.set_page_config(
    page_title="E-Commerce Data Warehouse",
    page_icon="🛒",
    layout="wide"
)

# Website heading
st.title("🛒 E-Commerce Data Warehouse")
st.subheader("Real-Time and Batch Business Analytics")

st.markdown("""
Welcome to the E-Commerce Data Warehouse Analytics Platform.

Explore sales, products, customers, dynamic pricing,
cart conversion, logistics, and pipeline monitoring.
""")

st.divider()

# Sidebar navigation
st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select a Section",
    [
        "Home",
        "Sales Analytics",
        "Product Analytics",
        "Dynamic Pricing",
        "Cart Analytics",
        "Logistics",
        "Real-Time Analytics",
        "Data Monitoring"
    ]
)

if page == "Home":
    st.header("Project Overview")

    col1, col2 = st.columns(2)

    with col1:
        st.info("Batch Data Processing")
        st.write("Analyze orders, products, customers and payments.")

    with col2:
        st.info("Real-Time Data Processing")
        st.write("Monitor simulated real-time order events.")

    st.success("Welcome to your E-Commerce Analytics Website!")




elif page == "Sales Analytics":
    st.header("Sales Analytics")

    from databricks_connection import run_query
    import pandas as pd
    import plotly.express as px

    try:
        query = """
        SELECT
            COUNT(DISTINCT order_id) AS total_orders,
            ROUND(SUM(total_amount), 2) AS total_revenue,
            COUNT(DISTINCT CASE
                WHEN order_status = 'Completed'
                THEN order_id
            END) AS completed_orders,
            ROUND(
                SUM(total_amount) /
                NULLIF(COUNT(DISTINCT order_id), 0),
                2
            ) AS average_order_value
        FROM ecommerce_catalog.silver.orders
        """

        columns, rows = run_query(query)
        summary = pd.DataFrame(rows, columns=columns)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Orders", summary.iloc[0]["total_orders"])
        col2.metric(
            "Total Revenue",
            f"₹{summary.iloc[0]['total_revenue']:,.2f}"
        )
        col3.metric(
            "Completed Orders",
            summary.iloc[0]["completed_orders"]
        )
        col4.metric(
            "Average Order Value",
            f"₹{summary.iloc[0]['average_order_value']:,.2f}"
        )

        st.divider()

        sales_query = """
        SELECT
            order_id,
            customer_id,
            order_date,
            order_status,
            total_amount
        FROM ecommerce_catalog.silver.orders
        ORDER BY order_date DESC
        """

        columns, rows = run_query(sales_query)
        df = pd.DataFrame(rows, columns=columns)

        st.subheader("Sales Records")
        st.dataframe(df, use_container_width=True)

        st.subheader("Revenue by Order Status")

        status_query = """
        SELECT
            order_status,
            ROUND(SUM(total_amount), 2) AS revenue
        FROM ecommerce_catalog.silver.orders
        GROUP BY order_status
        """

        columns, rows = run_query(status_query)
        status_df = pd.DataFrame(rows, columns=columns)

        fig = px.pie(
            status_df,
            names="order_status",
            values="revenue",
            title="Revenue Distribution by Order Status"
        )

        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.error("Unable to load sales analytics.")
        st.code(str(e))




elif page == "Product Analytics":
    st.header("Product Analytics")

    from databricks_connection import run_query
    import pandas as pd
    import plotly.express as px

    try:
        query = """
        SELECT
            COUNT(DISTINCT product_id) AS total_products,
            SUM(total_quantity_sold) AS units_sold,
            ROUND(SUM(total_revenue), 2) AS total_revenue,
            SUM(total_order_items) AS total_order_items
        FROM ecommerce_catalog.gold.gold_product_performance
        """

        columns, rows = run_query(query)
        summary = pd.DataFrame(rows, columns=columns)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Products",
            summary.iloc[0]["total_products"]
        )
        col2.metric(
            "Units Sold",
            summary.iloc[0]["units_sold"]
        )
        col3.metric(
            "Total Revenue",
            f"₹{summary.iloc[0]['total_revenue']:,.2f}"
        )
        col4.metric(
            "Order Items",
            summary.iloc[0]["total_order_items"]
        )

        st.divider()

        columns, rows = run_query("""
            SELECT *
            FROM ecommerce_catalog.gold.gold_product_performance
            ORDER BY total_revenue DESC
        """)

        df = pd.DataFrame(rows, columns=columns)

        st.subheader("Product Performance Records")
        st.dataframe(df, use_container_width=True)

        st.subheader("Revenue by Product")

        fig = px.bar(
            df,
            x="product_name",
            y="total_revenue",
            color="category",
            title="Product-wise Revenue",
            labels={
                "product_name": "Product",
                "total_revenue": "Revenue (₹)"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Quantity Sold by Product")

        fig2 = px.bar(
            df,
            x="product_name",
            y="total_quantity_sold",
            color="category",
            title="Product-wise Quantity Sold"
        )

        st.plotly_chart(fig2, use_container_width=True)

    except Exception as e:
        st.error("Unable to load product analytics.")
        st.code(str(e))



elif page == "Dynamic Pricing":
    st.header("Dynamic Pricing Analysis")

    from databricks_connection import run_query
    import pandas as pd
    import plotly.express as px

    try:
        query = """
        SELECT
            COUNT(*) AS total_products,
            ROUND(AVG(current_price), 2) AS average_current_price,
            ROUND(AVG(recommended_price), 2) AS average_recommended_price,
            COUNT(CASE
                WHEN pricing_action = 'Increase' THEN 1
            END) AS products_to_increase,
            COUNT(CASE
                WHEN pricing_action = 'Decrease' THEN 1
            END) AS products_to_decrease
        FROM ecommerce_catalog.gold.dynamic_pricing
        """

        columns, rows = run_query(query)
        summary = pd.DataFrame(rows, columns=columns)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Products",
            summary.iloc[0]["total_products"]
        )
        col2.metric(
            "Average Current Price",
            f"₹{summary.iloc[0]['average_current_price']:,.2f}"
        )
        col3.metric(
            "Average Recommended Price",
            f"₹{summary.iloc[0]['average_recommended_price']:,.2f}"
        )

        st.divider()

        col4, col5 = st.columns(2)

        col4.metric(
            "Products to Increase",
            summary.iloc[0]["products_to_increase"]
        )
        col5.metric(
            "Products to Decrease",
            summary.iloc[0]["products_to_decrease"]
        )

        columns, rows = run_query("""
            SELECT *
            FROM ecommerce_catalog.gold.dynamic_pricing
            ORDER BY product_id
        """)

        df = pd.DataFrame(rows, columns=columns)

        st.subheader("Dynamic Pricing Recommendations")
        st.dataframe(df, use_container_width=True)

        st.subheader("Current Price vs Recommended Price")

        fig = px.bar(
            df,
            x="product_name",
            y=["current_price", "recommended_price"],
            barmode="group",
            title="Price Comparison by Product",
            labels={
                "value": "Price (₹)",
                "product_name": "Product",
                "variable": "Price Type"
            }
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Pricing Action Distribution")

        action_counts = (
            df["pricing_action"]
            .value_counts()
            .reset_index()
        )

        action_counts.columns = ["pricing_action", "product_count"]

        fig2 = px.pie(
            action_counts,
            names="pricing_action",
            values="product_count",
            title="Products by Pricing Action"
        )

        st.plotly_chart(fig2, use_container_width=True)

    except Exception as e:
        st.error("Unable to load dynamic pricing analytics.")
        st.code(str(e))



elif page == "Cart Analytics":
    st.header("Cart Conversion and Abandonment Analytics")

    from databricks_connection import run_query
    import pandas as pd
    import plotly.express as px

    try:
        query = """
        SELECT
            total_cart_customers,
            converted_customers,
            abandoned_customers,
            conversion_rate,
            abandonment_rate,
            analysis_timestamp
        FROM ecommerce_catalog.gold.cart_conversion_analysis
        ORDER BY analysis_timestamp DESC
        LIMIT 1
        """

        columns, rows = run_query(query)
        df = pd.DataFrame(rows, columns=columns)

        if not df.empty:
            data = df.iloc[0]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Cart Customers",
                data["total_cart_customers"]
            )
            col2.metric(
                "Converted Customers",
                data["converted_customers"]
            )
            col3.metric(
                "Abandoned Customers",
                data["abandoned_customers"]
            )

            col4, col5 = st.columns(2)

            col4.metric(
                "Conversion Rate",
                f"{data['conversion_rate']}%"
            )
            col5.metric(
                "Abandonment Rate",
                f"{data['abandonment_rate']}%"
            )

            st.divider()

            st.subheader("Cart Conversion Overview")

            chart_df = pd.DataFrame({
                "Cart Status": ["Converted", "Abandoned"],
                "Customers": [
                    data["converted_customers"],
                    data["abandoned_customers"]
                ]
            })

            fig = px.pie(
                chart_df,
                names="Cart Status",
                values="Customers",
                title="Converted vs Abandoned Customers"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Cart Analytics Record")
            st.dataframe(df, use_container_width=True)

        else:
            st.warning("No cart analytics records found.")

    except Exception as e:
        st.error("Unable to load cart analytics.")
        st.code(str(e))



elif page == "Logistics":
    st.header("Logistics Tracking Dashboard")

    from databricks_connection import run_query
    import pandas as pd
    import plotly.express as px

    try:
        query = """
        SELECT
            COUNT(*) AS total_shipments,
            COUNT(DISTINCT delivery_partner) AS total_partners,
            COUNT(CASE
                WHEN LOWER(latest_delivery_status) = 'delivered'
                THEN 1
            END) AS delivered_shipments,
            COUNT(CASE
                WHEN LOWER(latest_delivery_status) = 'in_transit'
                THEN 1
            END) AS in_transit_shipments
        FROM ecommerce_catalog.gold.logistics_tracking_summary
        """

        columns, rows = run_query(query)
        summary = pd.DataFrame(rows, columns=columns)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Shipments",
            summary.iloc[0]["total_shipments"]
        )
        col2.metric(
            "Delivery Partners",
            summary.iloc[0]["total_partners"]
        )
        col3.metric(
            "Delivered Shipments",
            summary.iloc[0]["delivered_shipments"]
        )
        col4.metric(
            "In Transit",
            summary.iloc[0]["in_transit_shipments"]
        )

        st.divider()

        columns, rows = run_query("""
            SELECT *
            FROM ecommerce_catalog.gold.logistics_tracking_summary
            ORDER BY last_event_timestamp DESC
        """)

        df = pd.DataFrame(rows, columns=columns)

        st.subheader("Shipment Tracking Records")
        st.dataframe(df, use_container_width=True)

        st.subheader("Shipment Status Distribution")

        status_df = (
            df["latest_delivery_status"]
            .value_counts()
            .reset_index()
        )

        status_df.columns = ["delivery_status", "shipments"]

        fig = px.pie(
            status_df,
            names="delivery_status",
            values="shipments",
            title="Shipment Status Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Shipments by Delivery Partner")

        partner_df = (
            df.groupby("delivery_partner")
            .size()
            .reset_index(name="shipments")
        )

        fig2 = px.bar(
            partner_df,
            x="delivery_partner",
            y="shipments",
            title="Delivery Partner Performance"
        )

        st.plotly_chart(fig2, use_container_width=True)

    except Exception as e:
        st.error("Unable to load logistics analytics.")
        st.code(str(e))



elif page == "Real-Time Analytics":
    st.header("Real-Time Sales Analytics")

    from databricks_connection import run_query
    import pandas as pd

    try:
        query = """
        SELECT
            total_orders,
            total_revenue,
            total_quantity_sold,
            average_order_value,
            total_customers,
            latest_order_timestamp
        FROM ecommerce_catalog.gold.realtime_sales_summary
        """

        columns, rows = run_query(query)
        df = pd.DataFrame(rows, columns=columns)

        if not df.empty:
            data = df.iloc[0]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Orders",
                data["total_orders"]
            )
            col2.metric(
                "Total Revenue",
                f"₹{data['total_revenue']:,.2f}"
            )
            col3.metric(
                "Quantity Sold",
                data["total_quantity_sold"]
            )

            col4, col5 = st.columns(2)

            col4.metric(
                "Average Order Value",
                f"₹{data['average_order_value']:,.2f}"
            )
            col5.metric(
                "Total Customers",
                data["total_customers"]
            )

            st.divider()

            st.subheader("Latest Order Information")

            st.write(
                "Latest Order Timestamp:",
                data["latest_order_timestamp"]
            )

            st.subheader("Real-Time Sales Summary")
            st.dataframe(df, use_container_width=True)

            if st.button("Refresh Analytics"):
                st.rerun()

        else:
            st.warning("No real-time sales records found.")

    except Exception as e:
        st.error("Unable to load real-time analytics.")
        st.code(str(e))



elif page == "Data Monitoring":
    st.header("Data Quality and Pipeline Monitoring")

    from databricks_connection import run_query
    import pandas as pd
    import plotly.express as px

    try:
        query = """
        SELECT
            COUNT(*) AS total_pipelines,
            COUNT(CASE
                WHEN LOWER(pipeline_status) = 'success'
                THEN 1
            END) AS successful_pipelines,
            COUNT(CASE
                WHEN LOWER(pipeline_status) = 'failed'
                THEN 1
            END) AS failed_pipelines,
            SUM(total_records) AS total_records
        FROM ecommerce_catalog.gold.pipeline_health
        """

        columns, rows = run_query(query)
        summary = pd.DataFrame(rows, columns=columns)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Pipelines",
            summary.iloc[0]["total_pipelines"]
        )
        col2.metric(
            "Successful Pipelines",
            summary.iloc[0]["successful_pipelines"]
        )
        col3.metric(
            "Failed Pipelines",
            summary.iloc[0]["failed_pipelines"]
        )
        col4.metric(
            "Total Records Processed",
            summary.iloc[0]["total_records"]
        )

        st.divider()

        columns, rows = run_query("""
            SELECT *
            FROM ecommerce_catalog.gold.pipeline_health
            ORDER BY last_updated DESC
        """)

        df = pd.DataFrame(rows, columns=columns)

        st.subheader("Pipeline Health Records")
        st.dataframe(df, use_container_width=True)

        st.subheader("Pipeline Status Distribution")

        status_df = (
            df["pipeline_status"]
            .value_counts()
            .reset_index()
        )

        status_df.columns = ["pipeline_status", "count"]

        fig = px.pie(
            status_df,
            names="pipeline_status",
            values="count",
            title="Pipeline Status Distribution"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Records Processed by Source Table")

        fig2 = px.bar(
            df,
            x="source_table",
            y="total_records",
            color="pipeline_status",
            title="Records Processed by Table"
        )

        st.plotly_chart(fig2, use_container_width=True)

    except Exception as e:
        st.error("Unable to load data monitoring.")
        st.code(str(e))



# Databricks connection test

from databricks_connection import run_query

st.divider()
st.header("Databricks Connection")

if st.button("Test Databricks Connection"):
    try:
        columns, rows = run_query("SELECT 1 AS connection_test")

        st.success("Connected to Databricks successfully!")
        st.write("Connection test result:")
        st.write(rows)

    except Exception as e:
        st.error("Databricks connection failed.")
        st.code(str(e))
