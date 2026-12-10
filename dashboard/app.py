from pathlib import Path
import sys
import streamlit as st
import pandas as pd
import plotly.express as px

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from utils import load_sales_data
from execution_monitor import track_run

st.set_page_config(page_title="Retail Sales | Midnight Neon", page_icon="📊", layout="wide")
st.markdown("""
<style>
.stApp {background: radial-gradient(circle at top left, #172554 0%, #090d1a 42%, #050711 100%); color:#e5e7eb;}
[data-testid="stSidebar"] {background:#0b1224; border-right:1px solid #26365c;}
[data-testid="stMetric"] {background:linear-gradient(135deg,#111c36,#172554); border:1px solid #334b7d; padding:18px; border-radius:14px; box-shadow:0 0 18px #06b6d422;}
h1,h2,h3 {color:#67e8f9 !important;}
[data-testid="stDataFrame"] {border:1px solid #334b7d; border-radius:12px;}
</style>
""", unsafe_allow_html=True)

st.title("⚡ RETAIL SALES INTELLIGENCE")
st.caption("MIDNIGHT NEON • Pandas Analytics • MySQL Data Source")

@st.cache_data(ttl=60)
def get_data():
    return load_sales_data()

try:
    # Streamlit reruns the script on filter changes. Log only once per browser session.
    if "dashboard_run_logged" not in st.session_state:
        with track_run("dashboard/app.py") as run:
            df = get_data()
            run["rows"] = len(df)
        st.session_state.dashboard_run_logged = True
    else:
        df = get_data()
except Exception as exc:
    st.error(f"Unable to load data: {exc}")
    st.stop()

if df.empty:
    st.warning("No rows found in sales_data.")
    st.stop()

st.sidebar.header("🎛️ Dashboard Controls")
branches = sorted(df["Branch"].dropna().unique().tolist())
categories = sorted(df["Category"].dropna().unique().tolist())
selected_branches = st.sidebar.multiselect("Branches", branches, default=branches)
selected_categories = st.sidebar.multiselect("Categories", categories, default=categories)
min_date, max_date = df["Order_Date"].min().date(), df["Order_Date"].max().date()
dates = st.sidebar.date_input("Order date range", (min_date, max_date), min_value=min_date, max_value=max_date)

filtered = df[df["Branch"].isin(selected_branches) & df["Category"].isin(selected_categories)].copy()
if isinstance(dates, (tuple, list)) and len(dates) == 2:
    filtered = filtered[filtered["Order_Date"].dt.date.between(dates[0], dates[1])]
if filtered.empty:
    st.warning("No records match these filters.")
    st.stop()

bills = filtered["Order_ID"].nunique()
gross = filtered["Revenue"].sum()
returns_value = filtered["Return_Value"].sum()
net = filtered["Net_Revenue"].sum()
k1,k2,k3,k4 = st.columns(4)
k1.metric("TOTAL BILLS", f"{bills:,}")
k2.metric("GROSS REVENUE", f"₹{gross:,.0f}")
k3.metric("RETURN VALUE", f"₹{returns_value:,.0f}")
k4.metric("NET REVENUE", f"₹{net:,.0f}")
st.divider()

c1,c2 = st.columns(2)
with c1:
    st.subheader("📈 Daily Revenue")
    daily = filtered.groupby("Order_Date", as_index=False)["Revenue"].sum()
    fig = px.area(daily, x="Order_Date", y="Revenue", template="plotly_dark", color_discrete_sequence=["#22d3ee"])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
with c2:
    st.subheader("🏬 Branch Revenue")
    branch = filtered.groupby("Branch", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
    fig = px.bar(branch, x="Branch", y="Revenue", color="Branch", template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

c3,c4 = st.columns(2)
with c3:
    st.subheader("↩️ Returns by Branch")
    ret = filtered.groupby("Branch", as_index=False)["Return_Value"].sum().sort_values("Return_Value", ascending=True)
    fig = px.bar(ret, x="Return_Value", y="Branch", orientation="h", color="Return_Value", template="plotly_dark", color_continuous_scale="Teal")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
with c4:
    st.subheader("🧾 Return Status")
    status = filtered.groupby("Bill_Status", as_index=False)["Order_ID"].nunique().rename(columns={"Order_ID":"Bill_Count"})
    fig = px.pie(status, names="Bill_Status", values="Bill_Count", hole=.55, template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

c5,c6 = st.columns(2)
with c5:
    st.subheader("📅 Monthly Bill Count")
    monthly = filtered.groupby("Month")["Order_ID"].nunique().reset_index(name="Bill_Count")
    fig = px.bar(monthly, x="Month", y="Bill_Count", text_auto=True, template="plotly_dark", color_discrete_sequence=["#a78bfa"])
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
with c6:
    st.subheader("💳 Payment Method")
    payment = filtered.groupby("Payment_Method")["Order_ID"].nunique().reset_index(name="Bill_Count")
    fig = px.pie(payment, names="Payment_Method", values="Bill_Count", hole=.45, template="plotly_dark")
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("🏆 Product Revenue")
product = filtered.groupby(["Category","Product"], as_index=False)["Revenue"].sum()
fig = px.treemap(product, path=["Category","Product"], values="Revenue", template="plotly_dark", color="Revenue", color_continuous_scale="Tealgrn")
fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("📋 Filtered Sales Records")
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.caption(f"Showing {len(filtered):,} of {len(df):,} source rows • Dashboard data refreshes every 60 seconds")
