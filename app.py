import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta
import random

# ── Generate Sample Business Data ─────────────────────────────
@st.cache_data
def generate_data():
    random.seed(42)
    np.random.seed(42)

    categories = ['Electronics', 'Clothing', 'Food', 'Books', 'Sports']
    regions = ['North', 'South', 'East', 'West', 'Central']
    cities = ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Kolkata',
              'Hyderabad', 'Pune', 'Jaipur', 'Ahmedabad', 'Lucknow']

    n = 1000
    start_date = datetime(2024, 1, 1)

    data = {
        'Date': [start_date + timedelta(days=random.randint(0, 364)) for _ in range(n)],
        'Category': [random.choice(categories) for _ in range(n)],
        'Region': [random.choice(regions) for _ in range(n)],
        'City': [random.choice(cities) for _ in range(n)],
        'Sales': [round(random.uniform(500, 50000), 2) for _ in range(n)],
        'Profit': [round(random.uniform(50, 10000), 2) for _ in range(n)],
        'Orders': [random.randint(1, 100) for _ in range(n)],
        'Customer_Rating': [round(random.uniform(1, 5), 1) for _ in range(n)],
    }

    df = pd.DataFrame(data)
    df['Month'] = df['Date'].dt.strftime('%B')
    df['Month_Num'] = df['Date'].dt.month
    return df

# ── App Config ─────────────────────────────────────────────────
st.set_page_config(
    page_title="Business Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Real-Time Business Dashboard")
st.caption("Day 5 of 30-Day AI/ML Challenge by Udit Narayan Mohanty")
st.divider()

df = generate_data()

# ── Sidebar Filters ────────────────────────────────────────────
st.sidebar.title("🔧 Filters")
st.sidebar.write("Use filters to explore data!")

selected_category = st.sidebar.multiselect(
    "📦 Category",
    options=df['Category'].unique(),
    default=df['Category'].unique()
)

selected_region = st.sidebar.multiselect(
    "🗺️ Region",
    options=df['Region'].unique(),
    default=df['Region'].unique()
)

selected_city = st.sidebar.multiselect(
    "🏙️ City",
    options=df['City'].unique(),
    default=df['City'].unique()
)

# Filter data
filtered_df = df[
    (df['Category'].isin(selected_category)) &
    (df['Region'].isin(selected_region)) &
    (df['City'].isin(selected_city))
]

# ── KPI Cards ──────────────────────────────────────────────────
st.subheader("📈 Key Performance Indicators")
col1, col2, col3, col4 = st.columns(4)

with col1:
    total_sales = filtered_df['Sales'].sum()
    st.metric("💰 Total Sales", f"₹{total_sales:,.0f}", "+12.5%")

with col2:
    total_profit = filtered_df['Profit'].sum()
    st.metric("📈 Total Profit", f"₹{total_profit:,.0f}", "+8.3%")

with col3:
    total_orders = filtered_df['Orders'].sum()
    st.metric("📦 Total Orders", f"{total_orders:,}", "+5.1%")

with col4:
    avg_rating = filtered_df['Customer_Rating'].mean()
    st.metric("⭐ Avg Rating", f"{avg_rating:.1f}/5.0", "+0.2")

st.divider()

# ── Charts Row 1 ───────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏷️ Sales by Category")
    cat_sales = filtered_df.groupby('Category')['Sales'].sum().reset_index()
    fig1 = px.bar(
        cat_sales, x='Category', y='Sales',
        color='Category',
        color_discrete_sequence=px.colors.qualitative.Set3,
        template='plotly_dark'
    )
    fig1.update_layout(showlegend=False, height=350)
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("🗺️ Sales by Region")
    reg_sales = filtered_df.groupby('Region')['Sales'].sum().reset_index()
    fig2 = px.pie(
        reg_sales, values='Sales', names='Region',
        color_discrete_sequence=px.colors.qualitative.Pastel,
        template='plotly_dark', hole=0.4
    )
    fig2.update_layout(height=350)
    st.plotly_chart(fig2, use_container_width=True)

# ── Charts Row 2 ───────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📅 Monthly Sales Trend")
    monthly = filtered_df.groupby('Month_Num')['Sales'].sum().reset_index()
    monthly = monthly.sort_values('Month_Num')
    month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
                   7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
    monthly['Month'] = monthly['Month_Num'].map(month_names)
    fig3 = px.line(
        monthly, x='Month', y='Sales',
        markers=True,
        color_discrete_sequence=['#00F7FF'],
        template='plotly_dark'
    )
    fig3.update_layout(height=350)
    st.plotly_chart(fig3, use_container_width=True)

with col2:
    st.subheader("🏙️ Top 5 Cities by Sales")
    city_sales = filtered_df.groupby('City')['Sales'].sum().reset_index()
    city_sales = city_sales.nlargest(5, 'Sales')
    fig4 = px.bar(
        city_sales, x='Sales', y='City',
        orientation='h',
        color='Sales',
        color_continuous_scale='Viridis',
        template='plotly_dark'
    )
    fig4.update_layout(height=350, showlegend=False)
    st.plotly_chart(fig4, use_container_width=True)

# ── Charts Row 3 ───────────────────────────────────────────────
st.subheader("💰 Sales vs Profit by Category")
fig5 = px.scatter(
    filtered_df, x='Sales', y='Profit',
    color='Category', size='Orders',
    hover_data=['City', 'Region'],
    color_discrete_sequence=px.colors.qualitative.Bold,
    template='plotly_dark'
)
fig5.update_layout(height=400)
st.plotly_chart(fig5, use_container_width=True)

# ── Data Table ─────────────────────────────────────────────────
st.divider()
st.subheader("📋 Raw Data")
if st.checkbox("Show Raw Data"):
    st.dataframe(
        filtered_df.sort_values('Sales', ascending=False).head(50),
        use_container_width=True
    )

st.divider()
st.caption("Built with Python + Streamlit + Plotly | Udit Narayan Mohanty")