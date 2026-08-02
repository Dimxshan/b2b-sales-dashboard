import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="B2B Sales Dashboard",
    page_icon="🏭",
    layout="wide"
)

# --- FASE 1: LOAD DATA ---
@st.cache_data
def load_data():
    df = pd.read_csv("data/b2b_sales.csv")
    return df

df = load_data()

# 2. Header Dashboard
st.title("🏭 B2B Industrial Sales Performance")
st.markdown("Dashboard interaktif untuk memantau performa penjualan B2B sektor industri.")
st.divider()

# --- FASE 1.5: SETUP SIDEBAR & FILTER DATA ---
# (Kita pindahin ke sini biar datanya disaring duluan sebelum dihitung)
st.sidebar.header("🎯 Filter Data")

industry_filter = st.sidebar.multiselect(
    "Pilih Industri:",
    options=df["Industry"].unique(),
    default=df["Industry"].unique() 
)

client_filter = st.sidebar.multiselect(
    "Pilih Klien:",
    options=df["Client_Name"].unique(),
    default=df["Client_Name"].unique()
)

# Terapkan filter untuk membuat dataframe baru (df_selection)
df_selection = df.query(
    "Industry == @industry_filter & Client_Name == @client_filter"
)

# --- FASE 2: KALKULASI METRIK (BUSINESS LOGIC) ---
# Kita amankan data filter dengan .copy() biar nggak kena warning Pandas
df_selection = df_selection.copy()

total_revenue = df_selection["Total_Revenue"].sum()
total_orders = len(df_selection)

if not df_selection.empty:
    top_client = df_selection.groupby("Client_Name")["Total_Revenue"].sum().idxmax()
else:
    top_client = "Tidak ada data"

# --- LOGIC MONTH-OVER-MONTH (MoM) GROWTH ---
# 1. Pastikan kolom Date bertipe datetime
df_selection['Date'] = pd.to_datetime(df_selection['Date'])

# 2. Ekstrak format Tahun-Bulan dan agregasi total revenue per bulan
df_selection['YearMonth'] = df_selection['Date'].dt.to_period('M')
monthly_sales = df_selection.groupby('YearMonth')['Total_Revenue'].sum()

# 3. Kalkulasi persentase growth (Bulan Terakhir vs Bulan Sebelumnya)
mom_delta = None
if len(monthly_sales) >= 2:
    current_month_rev = monthly_sales.iloc[-1]
    prev_month_rev = monthly_sales.iloc[-2]
    
    # Mencegah error pembagian dengan nol (division by zero)
    if prev_month_rev > 0:
        growth_pct = ((current_month_rev - prev_month_rev) / prev_month_rev) * 100
        mom_delta = f"{growth_pct:.1f}% vs Last Month"
    else:
        mom_delta = "N/A"

# 4. Tampilkan Metrik ke Layar
col1, col2, col3 = st.columns(3)

with col1:
    # Parameter 'delta' ini yang bakal nge-generate panah indikator pertumbuhan
    st.metric(label="Total Revenue", value=f"${total_revenue:,.0f}", delta=mom_delta)
with col2:
    st.metric(label="Total Orders", value=f"{total_orders:,}")
with col3:
    st.metric(label="Top Client", value=top_client)
    
# --- FASE 3: VISUALISASI DATA ---
st.markdown("---")
# Membungkus dataframe hasil filter dengan Expander
with st.expander("🔍 View Raw Data Detail"):
    st.dataframe(df_selection, use_container_width=True)
    
st.subheader("📈 Analytics Overview")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    # 1. Line Chart untuk Revenue Trend
    # Pakai .copy() biar aman dari warning Pandas
    df_chart = df_selection.copy() 
    df_chart['Month'] = pd.to_datetime(df_chart['Date']).dt.to_period('M').astype(str)
    monthly_revenue = df_chart.groupby('Month')['Total_Revenue'].sum().reset_index()
    
    fig_trend = px.line(
        monthly_revenue, 
        x="Month", 
        y="Total_Revenue", 
        title="Monthly Revenue Trend",
        markers=True,
        template="plotly_dark" 
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with chart_col2:
    # 2. Bar Chart untuk Distribusi per Industri
    industry_revenue = df_selection.groupby('Industry')['Total_Revenue'].sum().reset_index()
    industry_revenue = industry_revenue.sort_values(by="Total_Revenue", ascending=False)
    
    fig_bar = px.bar(
        industry_revenue, 
        x="Industry", 
        y="Total_Revenue", 
        title="Revenue Distribution by Industry",
        color="Industry",
        template="plotly_dark"
    )
    st.plotly_chart(fig_bar, use_container_width=True)