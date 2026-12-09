from pathlib import Path
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed" / "supermarket_sales_cleaned.csv"
st.set_page_config(page_title="Supermarket Analytics", page_icon="📊", layout="wide")
st.title("Supermarket Sales & Customer Analytics")
st.caption("Portfolio dashboard | Python · NumPy · Pandas · Matplotlib")
df = pd.read_csv(DATA, parse_dates=["Order_Date"])
with st.sidebar:
    st.header("Dashboard filters")
    cities = st.multiselect("City", sorted(df.City.dropna().unique()), default=sorted(df.City.dropna().unique()))
    categories = st.multiselect("Category", sorted(df.Category.dropna().unique()), default=sorted(df.Category.dropna().unique()))
    date_min, date_max = df.Order_Date.min().date(), df.Order_Date.max().date()
    date_range = st.date_input("Order date range", value=(date_min, date_max), min_value=date_min, max_value=date_max)
filtered = df[df.City.isin(cities) & df.Category.isin(categories)].copy()
if isinstance(date_range, tuple) and len(date_range)==2:
    filtered = filtered[filtered.Order_Date.dt.date.between(date_range[0], date_range[1])]
sales = filtered.Total_Sales_INR.sum()
profit = filtered.Profit_INR.sum()
orders = filtered.Order_ID.nunique()
customers = filtered.Customer_ID.nunique()
aov = sales/orders if orders else 0
k1,k2,k3,k4,k5 = st.columns(5)
k1.metric("Total Sales", f"₹{sales:,.0f}")
k2.metric("Total Profit", f"₹{profit:,.0f}")
k3.metric("Orders", f"{orders:,}")
k4.metric("Customers", f"{customers:,}")
k5.metric("Average Order Value", f"₹{aov:,.0f}")
st.divider()
left,right=st.columns(2)
with left:
    st.subheader("Sales by category")
    cat=filtered.groupby("Category").Total_Sales_INR.sum().sort_values()
    fig,ax=plt.subplots(figsize=(7,4)); cat.plot(kind="barh",ax=ax); ax.set_xlabel("Sales (INR)"); ax.set_ylabel("")
    st.pyplot(fig); plt.close(fig)
with right:
    st.subheader("Sales by city")
    city=filtered.groupby("City").Total_Sales_INR.sum().sort_values()
    fig,ax=plt.subplots(figsize=(7,4)); city.plot(kind="bar",ax=ax); ax.set_ylabel("Sales (INR)"); ax.tick_params(axis="x",rotation=25)
    st.pyplot(fig); plt.close(fig)
left,right=st.columns(2)
with left:
    st.subheader("Monthly sales trend")
    monthly=filtered.groupby(filtered.Order_Date.dt.to_period("M").astype(str)).Total_Sales_INR.sum()
    fig,ax=plt.subplots(figsize=(7,4)); monthly.plot(marker="o",ax=ax); ax.set_ylabel("Sales (INR)"); ax.set_xlabel("Month")
    st.pyplot(fig); plt.close(fig)
with right:
    st.subheader("Payment mode mix")
    payment=filtered.groupby("Payment_Mode").Total_Sales_INR.sum()
    fig,ax=plt.subplots(figsize=(7,4)); payment.plot(kind="pie",autopct="%1.1f%%",ax=ax); ax.set_ylabel("")
    st.pyplot(fig); plt.close(fig)
st.subheader("Top products")
products=filtered.groupby("Product").agg(Units=("Quantity","sum"),Sales=("Total_Sales_INR","sum"),Profit=("Profit_INR","sum")).sort_values("Sales",ascending=False)
st.dataframe(products, use_container_width=True)
st.subheader("Transaction-level data")
st.dataframe(filtered.sort_values("Order_Date",ascending=False),use_container_width=True)
st.caption("Note: This is a small sample dataset. Treat patterns as exploratory, not as a reliable forecast.")
