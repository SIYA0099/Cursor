import pandas as pd
import streamlit as st

CUSTOMERS_CSV = "customers.csv"
PRODUCTS_CSV = "products.csv"
ORDERS_CSV = "orders.csv"
ORDER_ITEMS_CSV = "order_items.csv"
REVIEWS_CSV = "reviews.csv"


@st.cache_data
def load_data():
    customers = pd.read_csv(CUSTOMERS_CSV, parse_dates=["signup_date"])
    products = pd.read_csv(PRODUCTS_CSV)
    orders = pd.read_csv(ORDERS_CSV, parse_dates=["order_date"])
    order_items = pd.read_csv(ORDER_ITEMS_CSV)
    reviews = pd.read_csv(REVIEWS_CSV, parse_dates=["review_date"])

    orders_items_join = (
        order_items.merge(orders, on="order_id")
        .merge(products, on="product_id")
        .merge(customers, on="customer_id")
    )

    return {
        "customers": customers,
        "products": products,
        "orders": orders,
        "order_items": order_items,
        "reviews": reviews,
        "orders_items_join": orders_items_join,
    }


def main():
    st.set_page_config(page_title="E-commerce Overview", layout="wide")
    data = load_data()
    orders_items_join = data["orders_items_join"]

    st.title("E-commerce Dashboard")

    total_revenue = orders_items_join["line_total"].sum()
    total_orders = data["orders"]["order_id"].nunique()
    total_customers = data["customers"]["customer_id"].nunique()
    avg_order_value = total_revenue / total_orders if total_orders else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", f"${total_revenue:,.2f}")
    col2.metric("Orders", total_orders)
    col3.metric("Customers", total_customers)
    col4.metric("Avg Order Value", f"${avg_order_value:,.2f}")

    st.markdown("---")

    st.subheader("Revenue by Category")
    revenue_by_category = (
        orders_items_join.groupby("category")["line_total"].sum().sort_values(ascending=False)
    )
    st.bar_chart(revenue_by_category)

    st.subheader("Top Products by Revenue")
    top_products = (
        orders_items_join.groupby(["product_id", "name"])["line_total"]
        .sum()
        .reset_index()
        .sort_values("line_total", ascending=False)
    )
    st.dataframe(top_products.rename(columns={"name": "product_name", "line_total": "revenue"}))

    st.subheader("Orders by Loyalty Tier")
    orders_by_tier = (
        orders_items_join.groupby("loyalty_tier")["order_id"]
        .nunique()
        .sort_values(ascending=False)
    )
    st.bar_chart(orders_by_tier)

    st.subheader("Recent Reviews")
    st.table(
        data["reviews"]
        .merge(data["customers"], on="customer_id")
        .merge(data["products"], on="product_id")
        .sort_values("review_date", ascending=False)[
            ["review_date", "first_name", "last_name", "name", "rating", "review_text"]
        ]
        .rename(columns={"name": "product_name"})
    )


if __name__ == "__main__":
    main()

