
import streamlit as st
import pandas as pd
import plotly.express as px

# Configure dashboard
st.set_page_config(
    page_title="Retail Sales Analytics",
    page_icon="📊",
    layout="wide"
)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("data/retail_sales.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df


df = load_data()

# Dashboard heading
st.title("Retail Sales & Pricing Analytics")
st.caption("Retail performance analysis | 2023–2024")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

# Date range filter
min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Product category filter
categories = st.sidebar.multiselect(
    "Product Category",
    options=df["Product Category"].unique(),
    default=df["Product Category"].unique()
)

# Gender filter
genders = st.sidebar.multiselect(
    "Customer Gender",
    options=df["Gender"].dropna().unique(),
    default=df["Gender"].dropna().unique()
)

# Apply filters
if len(date_range) == 2:
    start_date, end_date = date_range

    filtered_df = df[
        (df["Date"].dt.date >= start_date) &
        (df["Date"].dt.date <= end_date) &
        (df["Product Category"].isin(categories)) &
        (df["Gender"].isin(genders))
    ].copy()

else:
    filtered_df = df[
        (df["Product Category"].isin(categories)) &
        (df["Gender"].isin(genders))
    ].copy()

# Display selected date range
if len(date_range) == 2:
    st.caption(f"Showing data from {start_date} to {end_date}")

# KPI calculations
total_revenue = filtered_df["Total Amount"].sum()
total_transactions = len(filtered_df)
total_units = filtered_df["Quantity"].sum()
average_transaction = filtered_df["Total Amount"].mean()

# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"${total_revenue:,.2f}")
col2.metric("Transactions", f"{total_transactions:,}")
col3.metric("Units Sold", f"{total_units:,}")
col4.metric(
    "Average Sale",
    f"${average_transaction:,.2f}" if pd.notna(average_transaction) else "$0.00"
)

st.divider()

# Revenue by category
st.subheader("Revenue by Product Category")

category_sales = (
    filtered_df.groupby("Product Category")["Total Amount"]
    .sum()
    .reset_index()
)

fig = px.bar(
    category_sales,
    x="Product Category",
    y="Total Amount",
    title="Revenue by Category",
    labels={
        "Total Amount": "Revenue ($)",
        "Product Category": "Category"
    },
    text_auto=",.0f"
)

st.plotly_chart(fig, use_container_width=True)

# Monthly Revenue Trends
st.divider()

st.subheader("Monthly Revenue Trends")

monthly_sales = (
    filtered_df
    .groupby(filtered_df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
    .reset_index()
)

monthly_sales["Date"] = monthly_sales["Date"].astype(str)

monthly_fig = px.line(
    monthly_sales,
    x="Date",
    y="Total Amount",
    title="Monthly Revenue",
    markers=True,
    labels={
        "Date": "Month",
        "Total Amount": "Revenue ($)"
    }
)

monthly_fig.update_layout(
    xaxis_title="Month",
    yaxis_title="Revenue ($)",
    hovermode="x unified"
)

st.plotly_chart(monthly_fig, use_container_width=True)

# Customer Demographics Analysis
st.divider()

st.header("Customer Demographics")

# Create age groups
filtered_df["Age Group"] = pd.cut(
    filtered_df["Age"],
    bins=[0, 25, 35, 45, 55, 100],
    labels=[
        "18-25",
        "26-35",
        "36-45",
        "46-55",
        "56+"
    ]
)

# Calculate revenue by age group
age_sales = (
    filtered_df.groupby("Age Group", observed=False)["Total Amount"]
    .sum()
    .reset_index()
)

age_fig = px.bar(
    age_sales,
    x="Age Group",
    y="Total Amount",
    title="Revenue by Customer Age Group",
    labels={
        "Age Group": "Customer Age",
        "Total Amount": "Revenue ($)"
    },
    text_auto=",.0f"
)

st.plotly_chart(age_fig, use_container_width=True)

# Revenue by gender
gender_sales = (
    filtered_df.groupby("Gender")["Total Amount"]
    .sum()
    .reset_index()
)

gender_fig = px.pie(
    gender_sales,
    names="Gender",
    values="Total Amount",
    title="Revenue by Customer Gender",
    hole=0.4
)

st.plotly_chart(gender_fig, use_container_width=True)

# Average Transaction Value by Category
st.divider()

st.header("Average Transaction Value")

category_metrics = (
    filtered_df.groupby("Product Category")
    .agg(
        Total_Revenue=("Total Amount", "sum"),
        Transactions=("Transaction ID", "count"),
        Average_Sale=("Total Amount", "mean")
    )
    .reset_index()
)

avg_fig = px.bar(
    category_metrics,
    x="Product Category",
    y="Average_Sale",
    title="Average Transaction Value by Category",
    labels={
        "Product Category": "Category",
        "Average_Sale": "Average Sale ($)"
    },
    text_auto="$.2f"
)

st.plotly_chart(avg_fig, use_container_width=True)

# Display metrics
st.dataframe(
    category_metrics,
    use_container_width=True,
    hide_index=True
)
