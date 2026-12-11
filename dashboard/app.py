
from pathlib import Path
import sys

import pandas as pd
import streamlit as st
import plotly.express as px

# ==========================================================
# PROJECT PATH
# ==========================================================

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils import load_sales_data
from bill_count_analysis.execution_monitor import track_run
from mail_utils import send_sales_summary_email


# ==========================================================
# STREAMLIT CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="Retail Sales | Midnight Neon",
    page_icon="📊",
    layout="wide"
)


# ==========================================================
# MIDNIGHT NEON THEME
# ==========================================================

st.markdown("""
<style>

.stApp {
    background: radial-gradient(
        circle at top left,
        #172554 0%,
        #090d1a 42%,
        #050711 100%
    );
    color: #e5e7eb;
}

[data-testid="stSidebar"] {
    background: #0b1224;
    border-right: 1px solid #26365c;
}

[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        #111c36,
        #172554
    );
    border: 1px solid #334b7d;
    padding: 18px;
    border-radius: 14px;
    box-shadow: 0 0 18px #06b6d422;
}

h1, h2, h3 {
    color: #67e8f9 !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #334b7d;
    border-radius: 12px;
}

.stButton > button {
    background: linear-gradient(90deg, #0891b2, #6366f1);
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: bold;
    padding: 10px 18px;
}

.stButton > button:hover {
    border: 1px solid #67e8f9;
    color: white;
    box-shadow: 0 0 15px #06b6d455;
}

</style>
""", unsafe_allow_html=True)


# ==========================================================
# DASHBOARD HEADER
# ==========================================================

st.title("⚡ RETAIL SALES INTELLIGENCE")

st.caption(
    "MIDNIGHT NEON • Pandas Analytics • MySQL Data Source"
)

st.divider()


# ==========================================================
# LOAD DATA
# ==========================================================

@st.cache_data(ttl=60)
def get_data():
    df = load_sales_data()

    if df is None:
        raise ValueError("Database returned no data.")

    if not isinstance(df, pd.DataFrame):
        df = pd.DataFrame(df)

    if not df.empty:
        df["Order_Date"] = pd.to_datetime(
            df["Order_Date"],
            errors="coerce"
        )

    return df


try:
    # Track dashboard execution once per browser session.
    if "dashboard_run_logged" not in st.session_state:

        with track_run(
            "dashboard/app.py",
            send_email=False
        ) as run:

            df = get_data()
            run["rows"] = len(df)

        st.session_state.dashboard_run_logged = True

    else:
        df = get_data()

except Exception as exc:
    st.error(f"Unable to load sales data: {exc}")
    st.stop()


if df.empty:
    st.warning("No records found in sales_data.")
    st.stop()


# ==========================================================
# DATA VALIDATION
# ==========================================================

required_columns = [
    "Order_ID",
    "Order_Date",
    "Branch",
    "Category",
    "Product",
    "Revenue",
    "Return_Value",
    "Net_Revenue",
    "Bill_Status",
    "Month",
    "Payment_Method"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    st.error(
        "Missing required columns: "
        + ", ".join(missing_columns)
    )
    st.stop()


df = df.dropna(subset=["Order_Date"]).copy()


# ==========================================================
# SIDEBAR FILTERS
# ==========================================================

st.sidebar.header("🎛️ Dashboard Controls")

branches = sorted(
    df["Branch"].dropna().unique().tolist()
)

categories = sorted(
    df["Category"].dropna().unique().tolist()
)

selected_branches = st.sidebar.multiselect(
    "Select Branches",
    branches,
    default=branches
)

selected_categories = st.sidebar.multiselect(
    "Select Categories",
    categories,
    default=categories
)

min_date = df["Order_Date"].min().date()
max_date = df["Order_Date"].max().date()

dates = st.sidebar.date_input(
    "Order Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)


# ==========================================================
# APPLY FILTERS
# ==========================================================

filtered = df[
    df["Branch"].isin(selected_branches)
    & df["Category"].isin(selected_categories)
].copy()


if isinstance(dates, (tuple, list)) and len(dates) == 2:

    start_date, end_date = dates

    filtered = filtered[
        filtered["Order_Date"].dt.date.between(
            start_date,
            end_date
        )
    ]

elif dates:
    filtered = filtered[
        filtered["Order_Date"].dt.date == dates
    ]


if filtered.empty:
    st.warning("No records match the selected filters.")
    st.stop()


# ==========================================================
# KEY PERFORMANCE INDICATORS
# ==========================================================

bills = filtered["Order_ID"].nunique()

gross = filtered["Revenue"].sum()

returns_value = filtered["Return_Value"].sum()

net = filtered["Net_Revenue"].sum()

total_records = len(filtered)


st.subheader("📊 Key Performance Indicators")

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "TOTAL BILLS",
    f"{bills:,}"
)

k2.metric(
    "GROSS REVENUE",
    f"₹{gross:,.2f}"
)

k3.metric(
    "RETURN VALUE",
    f"₹{returns_value:,.2f}"
)

k4.metric(
    "NET REVENUE",
    f"₹{net:,.2f}"
)


# ==========================================================
# EMAIL SALES REPORT
# ==========================================================

st.divider()

st.subheader("📧 Email Sales Report")

st.write(
    "Send the current filtered sales summary to your configured Gmail address."
)

if st.button(
    "📨 Send Sales Report to Gmail",
    type="primary"
):

    try:

        with st.spinner("Sending sales report..."):

            result = send_sales_summary_email(
                bills=bills,
                gross=gross,
                returns_value=returns_value,
                net=net,
                total_records=total_records
            )

        if result is False:
            st.error("Email function did not confirm successful delivery.")
        else:
            st.success("Sales report email sent successfully!")

    except Exception as exc:

        st.error(
            f"Email sending failed: {exc}"
        )


# ==========================================================
# DAILY REVENUE
# ==========================================================

st.divider()

c1, c2 = st.columns(2)

with c1:

    st.subheader("📈 Daily Revenue")

    daily = (
        filtered.groupby("Order_Date", as_index=False)["Revenue"]
        .sum()
    )

    fig = px.area(
        daily,
        x="Order_Date",
        y="Revenue",
        template="plotly_dark",
        color_discrete_sequence=["#22d3ee"],
        title="Date-wise Revenue"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================================
# BRANCH REVENUE
# ==========================================================

with c2:

    st.subheader("🏬 Branch Revenue")

    branch = (
        filtered.groupby("Branch", as_index=False)["Revenue"]
        .sum()
        .sort_values("Revenue", ascending=False)
    )

    fig = px.bar(
        branch,
        x="Branch",
        y="Revenue",
        color="Branch",
        template="plotly_dark",
        title="Branch-wise Revenue"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================================
# RETURNS BY BRANCH
# ==========================================================

c3, c4 = st.columns(2)

with c3:

    st.subheader("↩️ Returns by Branch")

    ret = (
        filtered.groupby("Branch", as_index=False)["Return_Value"]
        .sum()
        .sort_values("Return_Value", ascending=True)
    )

    fig = px.bar(
        ret,
        x="Return_Value",
        y="Branch",
        orientation="h",
        color="Return_Value",
        template="plotly_dark",
        color_continuous_scale="Teal",
        title="Branch-wise Return Value"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================================
# RETURN STATUS
# ==========================================================

with c4:

    st.subheader("🧾 Return Status")

    status = (
        filtered.groupby("Bill_Status")["Order_ID"]
        .nunique()
        .reset_index(name="Bill_Count")
    )

    fig = px.pie(
        status,
        names="Bill_Status",
        values="Bill_Count",
        hole=0.55,
        template="plotly_dark",
        title="Bill Status Distribution"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================================
# MONTHLY BILL COUNT
# ==========================================================

c5, c6 = st.columns(2)

with c5:

    st.subheader("📅 Monthly Bill Count")

    monthly = (
        filtered.groupby("Month")["Order_ID"]
        .nunique()
        .reset_index(name="Bill_Count")
    )

    fig = px.bar(
        monthly,
        x="Month",
        y="Bill_Count",
        text_auto=True,
        template="plotly_dark",
        color_discrete_sequence=["#a78bfa"],
        title="Month-wise Bill Count"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================================
# PAYMENT METHOD
# ==========================================================

with c6:

    st.subheader("💳 Payment Method")

    payment = (
        filtered.groupby("Payment_Method")["Order_ID"]
        .nunique()
        .reset_index(name="Bill_Count")
    )

    fig = px.pie(
        payment,
        names="Payment_Method",
        values="Bill_Count",
        hole=0.45,
        template="plotly_dark",
        title="Payment Method Distribution"
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )


# ==========================================================
# PRODUCT REVENUE
# ==========================================================

st.divider()

st.subheader("🏆 Product Revenue")

product = (
    filtered.groupby(
        ["Category", "Product"],
        as_index=False
    )["Revenue"]
    .sum()
)

fig = px.treemap(
    product,
    path=["Category", "Product"],
    values="Revenue",
    template="plotly_dark",
    color="Revenue",
    color_continuous_scale="Tealgrn",
    title="Category and Product Revenue"
)

fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)"
)

st.plotly_chart(
    fig,
    width="stretch"
)


# ==========================================================
# FILTERED SALES RECORDS
# ==========================================================

st.divider()

st.subheader("📋 Filtered Sales Records")

st.dataframe(
    filtered,
    width="stretch",
    hide_index=True
)


# ==========================================================
# FOOTER
# ==========================================================

st.caption(
    f"Showing {len(filtered):,} of {len(df):,} source rows "
    "• Dashboard data refreshes every 60 seconds"
)

st.caption(
    "RETAIL SALES INTELLIGENCE | MIDNIGHT NEON"
)
