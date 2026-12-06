"""
streamlit_app.py - Bonus B2: Interactive 4-Page Streamlit Web App Alternative to Power BI.
Run with: streamlit run dashboard/streamlit_app.py
"""

from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"

st.set_page_config(page_title="Bluestock MF Analytics", layout="wide")
st.title("Bluestock Fintech — Mutual Fund Analytics Platform")

page = st.sidebar.radio(
    "Navigation",
    ["Page 1: Industry Overview", "Page 2: Fund Performance", "Page 3: Investor Analytics", "Page 4: SIP & Market Trends"],
)

if page == "Page 1: Industry Overview":
    df_aum = pd.read_csv(DATA_DIR / "03_aum_by_fund_house.csv")
    df_sip = pd.read_csv(DATA_DIR / "04_monthly_sip_inflows.csv")
    df_fol = pd.read_csv(DATA_DIR / "06_industry_folio_count.csv")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Industry AUM", "₹81.00 L Cr")
    c2.metric("Monthly SIP Inflows", f"₹{int(df_sip['sip_inflow_crore'].max()):,} Cr")
    c3.metric("Total Folios", f"{df_fol['total_folios_crore'].max():.2f} Cr")
    c4.metric("Active Schemes", "1,908")
    aum_trend = df_aum.groupby("date", as_index=False)["aum_lakh_crore"].sum()
    st.plotly_chart(px.line(aum_trend, x="date", y="aum_lakh_crore", markers=True, title="Top-10 AMC Combined AUM Trend"), use_container_width=True)
    latest = df_aum[df_aum["date"] == df_aum["date"].max()].sort_values("aum_lakh_crore")
    st.plotly_chart(px.bar(latest, x="aum_lakh_crore", y="fund_house", orientation="h", title="AUM by Fund House (Dec 2025)"), use_container_width=True)

elif page == "Page 2: Fund Performance":
    df_sc = pd.read_csv(DATA_DIR / "fund_scorecard.csv")
    df_perf = pd.read_csv(DATA_DIR / "07_scheme_performance.csv")
    df_m = df_sc.merge(df_perf[["amfi_code", "std_dev_ann_pct"]], on="amfi_code")
    fh = st.sidebar.multiselect("Fund House", sorted(df_m["fund_house"].unique()), default=sorted(df_m["fund_house"].unique()))
    cat = st.sidebar.multiselect("Category", sorted(df_m["category"].unique()), default=sorted(df_m["category"].unique()))
    plan = st.sidebar.multiselect("Plan", sorted(df_m["plan"].unique()), default=sorted(df_m["plan"].unique()))
    filt = df_m[df_m["fund_house"].isin(fh) & df_m["category"].isin(cat) & df_m["plan"].isin(plan)]
    st.plotly_chart(px.scatter(filt, x="cagr_3yr_pct", y="std_dev_ann_pct", size="aum_crore", color="category", hover_name="scheme_name", title="Return vs Risk"), use_container_width=True)
    st.dataframe(filt[["overall_rank", "scheme_name", "cagr_3yr_pct", "sharpe_ratio", "alpha_ann_pct", "composite_score"]], use_container_width=True)

elif page == "Page 3: Investor Analytics":
    df_tx = pd.read_csv(DATA_DIR / "08_investor_transactions.csv")
    states = st.sidebar.multiselect("State", sorted(df_tx["state"].unique()), default=sorted(df_tx["state"].unique()))
    tiers = st.sidebar.multiselect("City Tier", ["T30", "B30"], default=["T30", "B30"])
    filt = df_tx[df_tx["state"].isin(states) & df_tx["city_tier"].isin(tiers)]
    st.plotly_chart(px.bar(filt.groupby("state", as_index=False)["amount_inr"].sum(), x="state", y="amount_inr", title="Transaction Value by State"), use_container_width=True)
    st.plotly_chart(px.pie(filt, names="transaction_type", hole=0.45, title="Transaction Type Split"), use_container_width=True)

else:
    df_sip = pd.read_csv(DATA_DIR / "04_monthly_sip_inflows.csv").sort_values("month")
    df_cat = pd.read_csv(DATA_DIR / "05_category_inflows.csv")
    st.plotly_chart(px.bar(df_sip, x="month", y="sip_inflow_crore", title="Monthly SIP Inflows (2022–2025)"), use_container_width=True)
    piv = df_cat.pivot(index="category", columns="month", values="net_inflow_crore")
    st.plotly_chart(px.imshow(piv, title="FY25 Category Net Inflows Heatmap"), use_container_width=True)
