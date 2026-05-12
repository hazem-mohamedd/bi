import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. Config
st.set_page_config(page_title="Olist Retail Dashboard", layout="wide", page_icon="📊")

# Custom CSS for premium look
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stMetric { background-color: #161b22; padding: 20px; border-radius: 10px; border: 1px solid #30363d; }
    </style>
""", unsafe_allow_html=True)

# 2. Load Data
def load_data():
    df = pd.read_parquet('olist_master_data.parquet')
    return df

df = load_data()

# 3. Sidebar Filters
st.sidebar.header("🎯 Filters")
selected_year = st.sidebar.multiselect("Select Year", options=df['purchase_year'].unique(), default=df['purchase_year'].unique())
selected_category = st.sidebar.multiselect("Select Product Category", options=df['product_category_name_english'].unique()[:10], default=df['product_category_name_english'].unique()[:5])

# Filter Data
filtered_df = df[(df['purchase_year'].isin(selected_year))]
if selected_category:
    filtered_df = filtered_df[filtered_df['product_category_name_english'].isin(selected_category)]

# 4. Main Header
st.title("📊 Olist Retail Performance Dashboard")
st.markdown("---")

# 5. KPI Metrics
col1, col2, col3, col4 = st.columns(4)
total_rev = filtered_df['payment_value'].sum()
avg_order = filtered_df['payment_value'].mean()
avg_review = filtered_df['review_score'].mean()
late_rate = (filtered_df['is_late'].mean()) * 100

with col1:
    st.metric("💰 Total Revenue", f"R$ {total_rev:,.0f}")
with col2:
    st.metric("💵 Avg Order Value", f"R$ {avg_order:.2f}")
with col3:
    st.metric("⭐ Avg Review Score", f"{avg_review:.2f}")
with col4:
    st.metric("🚚 Late Delivery Rate", f"{late_rate:.1f}%")

st.markdown("---")

# 6. Charts Row 1
c1, c2 = st.columns(2)

with c1:
    st.subheader("📈 Monthly Revenue Trend")
    monthly_sales = filtered_df.groupby('purchase_month_period')['payment_value'].sum().reset_index()
    fig_line = px.line(monthly_sales, x='purchase_month_period', y='payment_value', 
                       labels={'payment_value': 'Revenue (R$)', 'purchase_month_period': 'Month'},
                       template="plotly_dark", color_discrete_sequence=['#00f2fe'])
    st.plotly_chart(fig_line, use_container_width=True)

with c2:
    st.subheader("📦 Top Product Categories by Sales")
    cat_sales = filtered_df.groupby('product_category_name_english')['payment_value'].sum().sort_values(ascending=False).head(10).reset_index()
    fig_bar = px.bar(cat_sales, x='payment_value', y='product_category_name_english', orientation='h',
                     template="plotly_dark", color_discrete_sequence=['#4facfe'])
    st.plotly_chart(fig_bar, use_container_width=True)

# 7. Charts Row 2
c3, c4 = st.columns(2)

with c3:
    st.subheader("💳 Payment Methods Distribution")
    pay_dist = filtered_df['payment_type'].value_counts().reset_index()
    fig_pie = px.pie(pay_dist, values='count', names='payment_type', hole=0.4, template="plotly_dark")
    st.plotly_chart(fig_pie, use_container_width=True)

with c4:
    st.subheader("🕒 Delivery Time Distribution (Days)")
    fig_hist = px.histogram(filtered_df, x="delivery_time", nbins=50, template="plotly_dark", color_discrete_sequence=['#f472b6'])
    st.plotly_chart(fig_hist, use_container_width=True)

# 8. Data Table
st.subheader("📋 Sample Data Records")
st.dataframe(filtered_df[['order_id', 'customer_unique_id', 'payment_value', 'review_score', 'order_status']].head(50), use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.info("Developed by Big Zuma - Olist Project")
