
import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path

st.set_page_config(page_title="AI Inventory Intelligence", page_icon="📦", layout="wide")
st.title("📦 AI Inventory Intelligence System")
st.caption("Inventory analytics • Reorder alerts • Demand forecasting • AI-assisted summaries")

DATA = Path(__file__).parent / "data" / "inventory_sample.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA, parse_dates=["date"])

df = load_data()
uploaded = st.sidebar.file_uploader("Upload your inventory CSV (optional)", type=["csv"])
if uploaded:
    df = pd.read_csv(uploaded, parse_dates=["date"])

required = {"date", "product", "category", "opening_stock", "received", "sold", "unit_cost", "reorder_level"}
if not required.issubset(df.columns):
    st.error(f"CSV must contain: {', '.join(sorted(required))}")
    st.stop()

df["closing_stock"] = df["opening_stock"] + df["received"] - df["sold"]
df["stock_value"] = df["closing_stock"] * df["unit_cost"]
latest_date = df["date"].max()
latest = df[df["date"] == latest_date].copy()
stock = latest.groupby(["product", "category"], as_index=False).agg(
    closing_stock=("closing_stock", "sum"),
    reorder_level=("reorder_level", "max"),
    unit_cost=("unit_cost", "mean"),
    daily_sales=("sold", "mean")
)
stock["stock_value"] = stock["closing_stock"] * stock["unit_cost"]
stock["status"] = np.where(stock["closing_stock"] <= stock["reorder_level"], "REORDER", "Healthy")
stock["days_of_cover"] = np.where(stock["daily_sales"] > 0, stock["closing_stock"] / stock["daily_sales"], np.nan)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Products tracked", f"{stock['product'].nunique():,}")
c2.metric("Current stock units", f"{stock['closing_stock'].sum():,.0f}")
c3.metric("Inventory value", f"₹{stock['stock_value'].sum():,.0f}")
c4.metric("Reorder alerts", int((stock["status"] == "REORDER").sum()))

st.subheader("Stock health")
left, right = st.columns(2)
with left:
    st.bar_chart(stock.set_index("product")["closing_stock"])
with right:
    st.dataframe(stock[["product", "category", "closing_stock", "reorder_level", "status", "days_of_cover"]]
                 .sort_values("days_of_cover"), use_container_width=True, hide_index=True)

st.subheader("Demand trend")
trend = df.groupby("date", as_index=False)["sold"].sum().sort_values("date")
st.line_chart(trend.set_index("date")["sold"])

st.subheader("Suggested replenishment")
stock["suggested_order_qty"] = np.maximum(stock["reorder_level"] * 2 - stock["closing_stock"], 0).round().astype(int)
st.dataframe(stock.loc[stock["suggested_order_qty"] > 0,
    ["product", "closing_stock", "reorder_level", "suggested_order_qty", "unit_cost"]],
    use_container_width=True, hide_index=True)

st.subheader("AI-style inventory briefing")
alerts = stock[stock["status"] == "REORDER"]
top = trend.tail(7)["sold"].mean()
previous = trend.tail(14).head(7)["sold"].mean()
change = ((top - previous) / previous * 100) if previous else 0
brief = (f"On {latest_date.date()}, {len(alerts)} products are at or below their reorder level. "
         f"Total stock value is ₹{stock['stock_value'].sum():,.0f}. "
         f"Average daily sales over the latest 7 days are {top:.1f} units; "
         f"this is {change:+.1f}% versus the previous 7 days. "
         "Prioritise products with the lowest days of cover and validate supplier lead times before ordering.")
st.info(brief)
st.download_button("Download inventory report CSV", stock.to_csv(index=False), "inventory_report.csv", "text/csv")

with st.expander("Data dictionary & assumptions"):
    st.write("The sample dataset is synthetic. Closing stock = opening stock + received − sold. "
             "The replenishment suggestion targets twice the reorder level; it is a planning aid, not an automatic purchase order.")
