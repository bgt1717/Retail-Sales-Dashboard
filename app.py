
import streamlit as st
import pandas as pd
import plotly.express as px

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="Retail Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------
# CUSTOM DARK THEME
# -----------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }

    [data-testid="stSidebar"] {
        background-color: #161B22;
    }

    [data-testid="stMetric"] {
        background-color: #1C2430;
        border: 1px solid #303846;
        padding: 15px;
        border-radius: 10px;
    }

    [data-testid="stMetricLabel"] {
        color: #AAB4C3;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF;
    }

    h1, h2, h3 {
        color: #FFFFFF;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1rem;
    }

    div[data-testid="stPlotlyChart"] {
        background-color: #161B22;
        border-radius: 10px;
        padding: 5px;
    }

    hr {
        border-color: #303846;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------------------
# LOAD DATA
# -----------------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("data/retail_sales.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    return df


df = load_data()


# -----------------------------------------
# SIDEBAR FILTERS
# -----------------------------------------

st.sidebar.title("📊 Retail Analytics")
st.sidebar.caption("Dashboard Filters")

st.sidebar.divider()

# Date range
min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Product category
categories = st.sidebar.multiselect(
    "Product Category",
    options=sorted(df["Product Category"].dropna().unique()),
    default=sorted(df["Product Category"].dropna().unique())
)

# Gender
genders = st.sidebar.multiselect(
    "Customer Gender",
    options=sorted(df["Gender"].dropna().unique()),
    default=sorted(df["Gender"].dropna().unique())
)


# -----------------------------------------
# APPLY FILTERS
# -----------------------------------------

if len(date_range) == 2:

    start_date, end_date = date_range

    filtered_df = df[
        (df["Date"].dt.date >= start_date) &
        (df["Date"].dt.date <= end_date) &
        (df["Product Category"].isin(categories)) &
        (df["Gender"].isin(genders))
    ].copy()

else:
    filtered_df = df.iloc[0:0].copy()


# -----------------------------------------
# DASHBOARD HEADER
# -----------------------------------------

st.title("Retail Sales Analytics")

if len(date_range) == 2:
    st.caption(
        f"Retail performance | {start_date} – {end_date}"
    )

st.divider()


# -----------------------------------------
# KPI CALCULATIONS
# -----------------------------------------

total_revenue = filtered_df["Total Amount"].sum()

total_transactions = len(filtered_df)

total_units = filtered_df["Quantity"].sum()

average_transaction = filtered_df["Total Amount"].mean()


# -----------------------------------------
# KPI CARDS
# -----------------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"${total_revenue:,.2f}"
)

col2.metric(
    "Transactions",
    f"{total_transactions:,}"
)

col3.metric(
    "Units Sold",
    f"{total_units:,}"
)

col4.metric(
    "Average Sale",
    f"${average_transaction:,.2f}" if pd.notna(average_transaction) else "$0.00"
)


st.divider()


# -----------------------------------------
# CHART 1: REVENUE BY CATEGORY
# -----------------------------------------

category_sales = (
    filtered_df.groupby("Product Category")["Total Amount"]
    .sum()
    .reset_index()
)

fig = px.bar(
    category_sales,
    x="Product Category",
    y="Total Amount",
    title="Revenue by Product Category",
    text_auto=",.0f"
)

fig.update_layout(
    template="plotly_dark",
    height=300,
    margin=dict(l=20, r=20, t=50, b=20),
    paper_bgcolor="#161B22",
    plot_bgcolor="#161B22",
    showlegend=False
)

fig.update_traces(
    marker_color="#3984CE",
    textposition="outside"
)


# -----------------------------------------
# CHART 2: MONTHLY REVENUE
# -----------------------------------------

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
    title="Monthly Revenue Trends",
    markers=True
)

monthly_fig.update_layout(
    template="plotly_dark",
    height=300,
    margin=dict(l=20, r=20, t=50, b=20),
    paper_bgcolor="#161B22",
    plot_bgcolor="#161B22",
    hovermode="x unified"
)

monthly_fig.update_traces(
    line_color="#16A085",
    line_width=3
)


# Display charts side by side
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.plotly_chart(monthly_fig, use_container_width=True)


# -----------------------------------------
# CUSTOMER DEMOGRAPHICS
# -----------------------------------------

st.divider()

st.subheader("Customer Demographics")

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

# Revenue by age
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
    text_auto=",.0f"
)

age_fig.update_layout(
    template="plotly_dark",
    height=280,
    margin=dict(l=20, r=20, t=50, b=20),
    paper_bgcolor="#161B22",
    plot_bgcolor="#161B22",
    showlegend=False
)

age_fig.update_traces(
    marker_color="#3984CE"
)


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
    hole=0.55
)

gender_fig.update_layout(
    template="plotly_dark",
    height=280,
    margin=dict(l=20, r=20, t=50, b=20),
    paper_bgcolor="#161B22",
    plot_bgcolor="#161B22"
)


# Display demographics side by side
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(age_fig, use_container_width=True)

with col2:
    st.plotly_chart(gender_fig, use_container_width=True)


# -----------------------------------------
# AVERAGE TRANSACTION VALUE
# -----------------------------------------

st.divider()

st.subheader("Average Transaction Value by Category")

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
    title="Average Sale by Product Category",
    text_auto="$.2f"
)

avg_fig.update_layout(
    template="plotly_dark",
    height=280,
    margin=dict(l=20, r=20, t=50, b=20),
    paper_bgcolor="#161B22",
    plot_bgcolor="#161B22",
    showlegend=False
)

avg_fig.update_traces(
    marker_color="#16A085",
    textposition="outside"
)

st.plotly_chart(avg_fig, use_container_width=True)


# -----------------------------------------
# TRANSACTION SUMMARY
# -----------------------------------------

with st.expander("View Category Performance Details"):

    st.dataframe(
        category_metrics,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download Category Data",
        data=category_metrics.to_csv(index=False),
        file_name="category_performance.csv",
        mime="text/csv"
    )


# -----------------------------------------
# FOOTER
# -----------------------------------------

st.divider()

st.caption(
    "Retail Sales Analytics Dashboard | Built with Python, Pandas, Streamlit & Plotly"
)
