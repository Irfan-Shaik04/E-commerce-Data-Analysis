"""Interactive e-commerce sales analysis dashboard."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


ROOT = Path(__file__).parent
SAMPLE_FILE = ROOT / "sample_data" / "orders_sample.csv"
REQUIRED_COLUMNS = {
    "order_id", "customer_id", "order_date", "category", "product",
    "quantity", "unit_price", "discount_pct", "payment_method", "region",
}

st.set_page_config(page_title="E-commerce Data Analysis", page_icon="🛍️", layout="wide")
st.title("🛍️ E-commerce Data Analysis")
st.caption("Explore customer purchase behavior, category performance, and revenue trends.")

with st.sidebar:
    st.header("Your data")
    uploaded = st.file_uploader("Upload an order-line CSV", type=["csv"])

try:
    data = pd.read_csv(uploaded) if uploaded is not None else pd.read_csv(SAMPLE_FILE)
except (UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError) as exc:
    st.error(f"I couldn't read that CSV: {exc}")
    st.stop()

missing_columns = REQUIRED_COLUMNS.difference(data.columns)
if missing_columns:
    st.error("This file is missing required columns: " + ", ".join(sorted(missing_columns)))
    st.markdown("Use the included sample CSV as a template. Its required columns are also listed in the README.")
    st.stop()
if data.empty:
    st.warning("This file has headers but no order rows.")
    st.stop()

data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
for column in ["quantity", "unit_price", "discount_pct"]:
    data[column] = pd.to_numeric(data[column], errors="coerce")
bad_rows = data[["order_date", "quantity", "unit_price", "discount_pct"]].isna().any(axis=1)
if bad_rows.any():
    st.warning(f"Skipped {int(bad_rows.sum())} row(s) with an invalid date, quantity, price, or discount.")
    data = data.loc[~bad_rows].copy()
if data.empty:
    st.error("There are no usable rows after checking the dates and numeric values.")
    st.stop()

data["quantity"] = data["quantity"].clip(lower=0)
data["unit_price"] = data["unit_price"].clip(lower=0)
data["discount_pct"] = data["discount_pct"].clip(lower=0, upper=100)
data["gross_revenue"] = data["quantity"] * data["unit_price"]
data["revenue"] = data["gross_revenue"] * (1 - data["discount_pct"] / 100)
data["order_day"] = data["order_date"].dt.date
data["month"] = data["order_date"].dt.to_period("M").dt.to_timestamp()

with st.sidebar:
    st.divider()
    st.header("Filters")
    min_day = data["order_date"].min().date()
    max_day = data["order_date"].max().date()
    chosen_dates = st.date_input("Order date range", value=(min_day, max_day), min_value=min_day, max_value=max_day)
    categories = sorted(data["category"].dropna().astype(str).unique().tolist())
    chosen_categories = st.multiselect("Categories", categories, default=categories)
    regions = sorted(data["region"].dropna().astype(str).unique().tolist())
    chosen_regions = st.multiselect("Regions", regions, default=regions)

if isinstance(chosen_dates, (tuple, list)) and len(chosen_dates) == 2:
    start_date, end_date = chosen_dates
else:
    start_date, end_date = min_day, max_day
filtered = data[
    data["order_day"].between(start_date, end_date)
    & data["category"].astype(str).isin(chosen_categories)
    & data["region"].astype(str).isin(chosen_regions)
].copy()

if filtered.empty:
    st.info("No orders match these filters. Try widening the date range or selecting more categories and regions.")
    st.stop()

# Aggregate order-line records into orders before calculating order-level metrics.
orders = filtered.groupby(["order_id", "customer_id"], as_index=False).agg(
    order_date=("order_date", "min"), revenue=("revenue", "sum"), units=("quantity", "sum")
)
customer_orders = orders.groupby("customer_id").agg(order_count=("order_id", "nunique"), customer_revenue=("revenue", "sum"))
repeat_customers = int((customer_orders["order_count"] > 1).sum())
customer_count = int(customer_orders.shape[0])
repeat_rate = repeat_customers / customer_count * 100 if customer_count else 0

st.caption(f"Showing {len(filtered):,} order lines across {len(orders):,} orders. Revenue is after discounts.")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Net revenue", f"${orders['revenue'].sum():,.2f}")
k2.metric("Orders", f"{orders['order_id'].nunique():,}")
k3.metric("Average order value", f"${orders['revenue'].mean():,.2f}")
k4.metric("Customers", f"{customer_count:,}")
k5.metric("Repeat customer rate", f"{repeat_rate:.1f}%")

left, right = st.columns(2)
with left:
    st.subheader("Revenue over time")
    monthly = orders.set_index("order_date").resample("MS").agg(revenue=("revenue", "sum"), orders=("order_id", "nunique")).reset_index()
    fig = px.line(monthly, x="order_date", y="revenue", markers=True, labels={"order_date": "Month", "revenue": "Net revenue ($)"})
    fig.update_layout(margin=dict(l=10, r=10, t=20, b=10), hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("Best-selling categories")
    category_sales = filtered.groupby("category", as_index=False).agg(units_sold=("quantity", "sum"), revenue=("revenue", "sum"))
    category_sales = category_sales.sort_values("units_sold", ascending=True)
    fig = px.bar(category_sales, x="units_sold", y="category", orientation="h", color="revenue", color_continuous_scale="Tealgrn", labels={"units_sold": "Units sold", "category": "Category", "revenue": "Net revenue ($)"})
    fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

left2, right2 = st.columns(2)
with left2:
    st.subheader("Customer purchase behavior")
    frequency = customer_orders["order_count"].value_counts().sort_index().rename_axis("Orders per customer").reset_index(name="Customers")
    fig = px.bar(frequency, x="Orders per customer", y="Customers", labels={"Orders per customer": "Orders placed", "Customers": "Number of customers"}, text="Customers")
    fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)
with right2:
    st.subheader("Order value distribution")
    fig = px.histogram(orders, x="revenue", nbins=20, labels={"revenue": "Net order value ($)"}, color_discrete_sequence=["#0f766e"])
    fig.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Category performance")
category_table = filtered.groupby("category", as_index=False).agg(
    orders=("order_id", "nunique"), units_sold=("quantity", "sum"), net_revenue=("revenue", "sum"),
    average_line_value=("revenue", "mean"),
).sort_values("net_revenue", ascending=False)
st.dataframe(category_table.style.format({"net_revenue": "${:,.2f}", "average_line_value": "${:,.2f}", "units_sold": "{:,.0f}"}), use_container_width=True, hide_index=True)

with st.expander("Customer summary"):
    customer_table = customer_orders.reset_index().sort_values("customer_revenue", ascending=False)
    st.dataframe(customer_table.style.format({"customer_revenue": "${:,.2f}"}), use_container_width=True, hide_index=True)
with st.expander("Preview filtered order lines"):
    st.dataframe(filtered.drop(columns=["gross_revenue", "order_day", "month"]), use_container_width=True, hide_index=True)

csv_bytes = filtered.drop(columns=["gross_revenue", "order_day", "month"]).to_csv(index=False).encode("utf-8-sig")
st.download_button("Download filtered order lines", csv_bytes, "filtered_ecommerce_orders.csv", "text/csv")
st.caption("Sample data is synthetic and intended for learning. Revenue reflects the listed discount and does not include shipping, tax, returns, or other costs.")
