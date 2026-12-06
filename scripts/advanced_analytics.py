"""
advanced_analytics.py - Day 6: Historical VaR/CVaR, Rolling 90-Day Sharpe,
Investor Cohort Analysis, SIP Continuity, and Portfolio Sector HHI Concentration.
Author: Bluestock Fintech Capstone Project
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
mpl_cache = BASE_DIR / ".matplotlib_cache"
mpl_cache.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(mpl_cache)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns

DATA_DIR = BASE_DIR / "data" / "processed"
CHART_DIR = BASE_DIR / "reports" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

TRADING_DAYS_PER_YEAR = 252


def run_advanced_analytics():
    """Compute tail risk, investor cohorts, SIP continuity, and sector HHI."""
    print("=" * 80)
    print("BLUESTOCK FINTECH - DAY 6: ADVANCED ANALYTICS & RISK METRICS")
    print("=" * 80)

    df_fund = pd.read_csv(DATA_DIR / "01_fund_master.csv")
    df_nav = pd.read_csv(DATA_DIR / "02_nav_history.csv", parse_dates=["date"])
    df_tx = pd.read_csv(DATA_DIR / "08_investor_transactions.csv", parse_dates=["transaction_date"])
    df_port = pd.read_csv(DATA_DIR / "09_portfolio_holdings.csv")

    df_nav = df_nav.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    df_nav["daily_return"] = df_nav.groupby("amfi_code")["nav"].pct_change()
    df_ret = df_nav.dropna(subset=["daily_return"]).copy()

    # -------------------------------------------------------------------------
    # 1. Historical VaR (95%) & CVaR (Expected Shortfall) for all 40 schemes
    # -------------------------------------------------------------------------
    print("\n[1/5] Computing Historical VaR (95%) and CVaR for all 40 schemes...")
    var_rows = []
    for code, grp in df_ret.groupby("amfi_code"):
        r = grp["daily_return"].values
        var_95 = np.percentile(r, 5)  # 5th percentile
        tail = r[r <= var_95]
        cvar_95 = tail.mean() if len(tail) > 0 else var_95
        var_rows.append({
            "amfi_code": code,
            "var_95_daily_pct": round(var_95 * 100.0, 3),
            "cvar_95_daily_pct": round(cvar_95 * 100.0, 3),
            "var_95_1lakh_loss_inr": round(abs(var_95) * 100000.0, 2),
            "cvar_95_1lakh_loss_inr": round(abs(cvar_95) * 100000.0, 2),
            "tail_observations": int(len(tail)),
        })

    df_var = df_fund[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan"]].merge(
        pd.DataFrame(var_rows), on="amfi_code"
    ).sort_values("var_95_daily_pct").reset_index(drop=True)

    df_var.to_csv(DATA_DIR / "var_cvar_report.csv", index=False)
    df_var.to_csv(BASE_DIR / "var_cvar_report.csv", index=False)
    print(f"  -> Saved var_cvar_report.csv (40 schemes). Highest 95% VaR: {df_var.iloc[0]['scheme_name']} ({df_var.iloc[0]['var_95_daily_pct']}%)")

    # -------------------------------------------------------------------------
    # 2. Rolling 90-Day Sharpe Ratio for 5 Key Funds
    # -------------------------------------------------------------------------
    print("\n[2/5] Plotting Rolling 90-Day Sharpe Ratio for 5 key funds...")
    key_5 = {
        125497: "HDFC Top 100 Direct",
        119552: "SBI Bluechip Direct",
        120504: "ICICI Pru Bluechip Direct",
        118633: "Nippon India Large Cap Direct",
        119093: "Axis Bluechip Direct",
    }
    roll_df = df_ret[df_ret["amfi_code"].isin(key_5.keys())].copy()
    roll_df["label"] = roll_df["amfi_code"].map(key_5)
    roll_df["rolling_sharpe_90d"] = roll_df.groupby("amfi_code")["daily_return"].transform(
        lambda s: (s.rolling(90).mean() / s.rolling(90).std()) * np.sqrt(TRADING_DAYS_PER_YEAR)
    )

    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(13.5, 6))
    for label, grp in roll_df.dropna(subset=["rolling_sharpe_90d"]).groupby("label"):
        ax.plot(grp["date"], grp["rolling_sharpe_90d"], linewidth=1.8, label=label)
    ax.axhline(0.0, color="#c0392b", linestyle="--", linewidth=1.3, label="Zero Sharpe Threshold")
    ax.set_title("Rolling 90-Day Annualized Sharpe Ratio — 5 Key Large Cap Direct Funds (2022–2026)", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("Date", fontsize=11)
    ax.set_ylabel("Rolling 90-Day Sharpe Ratio", fontsize=11)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.legend(loc="upper left", ncol=2, frameon=True)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "rolling_sharpe_chart.png", dpi=300, bbox_inches="tight")
    plt.savefig(BASE_DIR / "rolling_sharpe_chart.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("  -> Saved rolling_sharpe_chart.png (root & reports/charts/)")

    # -------------------------------------------------------------------------
    # 3. Investor Cohort Analysis (First Transaction Year: 2024 vs 2025)
    # -------------------------------------------------------------------------
    print("\n[3/5] Performing Investor Cohort Analysis...")
    first_tx = df_tx.groupby("investor_id")["transaction_date"].min().dt.year.rename("cohort_year")
    tx_coh = df_tx.merge(first_tx, on="investor_id").merge(df_fund[["amfi_code", "scheme_name"]], on="amfi_code")

    cohort_rows = []
    for yr, grp in tx_coh.groupby("cohort_year"):
        sip_sub = grp[grp["transaction_type"] == "SIP"]
        top_fund = grp.groupby("scheme_name")["amount_inr"].sum().idxmax()
        cohort_rows.append({
            "cohort_year": int(yr),
            "unique_investors": int(grp["investor_id"].nunique()),
            "total_transactions": int(len(grp)),
            "avg_sip_amount_inr": round(sip_sub["amount_inr"].mean(), 2) if not sip_sub.empty else 0.0,
            "total_invested_crore": round(grp[grp["transaction_type"] != "Redemption"]["amount_inr"].sum() / 1e7, 2),
            "total_volume_crore": round(grp["amount_inr"].sum() / 1e7, 2),
            "top_fund_preference": top_fund,
        })

    df_cohort = pd.DataFrame(cohort_rows).sort_values("cohort_year").reset_index(drop=True)
    df_cohort.to_csv(DATA_DIR / "cohort_analysis.csv", index=False)
    print("  -> Saved cohort_analysis.csv:")
    print(df_cohort.to_string(index=False))

    # -------------------------------------------------------------------------
    # 4. SIP Continuity Analysis (Investors with 6+ SIPs, Flag gap > 35 days)
    # -------------------------------------------------------------------------
    print("\n[4/5] Performing SIP Continuity Analysis (6+ SIPs, gap > 35 days = 'at-risk')...")
    sip_tx = df_tx[df_tx["transaction_type"] == "SIP"].sort_values(["investor_id", "transaction_date"]).copy()
    sip_counts = sip_tx.groupby("investor_id")["transaction_date"].count()
    eligible_ids = sip_counts[sip_counts >= 6].index

    sip_elig = sip_tx[sip_tx["investor_id"].isin(eligible_ids)].copy()
    sip_elig["gap_days"] = sip_elig.groupby("investor_id")["transaction_date"].diff().dt.days

    cont_df = sip_elig.groupby("investor_id").agg(
        sip_count=("transaction_date", "count"),
        avg_gap_days=("gap_days", "mean"),
        max_gap_days=("gap_days", "max"),
        total_sip_inr=("amount_inr", "sum"),
    ).reset_index()
    cont_df["avg_gap_days"] = cont_df["avg_gap_days"].round(2)
    cont_df["continuity_status"] = np.where(cont_df["avg_gap_days"] > 35.0, "at-risk", "consistent")
    cont_df.to_csv(DATA_DIR / "sip_continuity.csv", index=False)

    at_risk_cnt = (cont_df["continuity_status"] == "at-risk").sum()
    print(f"  -> Saved sip_continuity.csv ({len(cont_df)} eligible investors; {at_risk_cnt} flagged 'at-risk' [{at_risk_cnt/len(cont_df)*100:.1f}%])")

    # -------------------------------------------------------------------------
    # 5. Sector HHI Concentration Across All Equity Funds
    # -------------------------------------------------------------------------
    print("\n[5/5] Computing Sector Herfindahl-Hirschman Index (HHI) across Equity Funds...")
    sec_w = df_port.groupby(["amfi_code", "sector"], as_index=False)["weight_pct"].sum()
    sec_w["weight_sq"] = sec_w["weight_pct"] ** 2

    hhi_df = sec_w.groupby("amfi_code").agg(
        sector_count=("sector", "count"),
        total_weight_pct=("weight_pct", "sum"),
        sector_hhi=("weight_sq", "sum"),
    ).reset_index()

    top_sec = sec_w.sort_values("weight_pct", ascending=False).groupby("amfi_code").first().reset_index()[["amfi_code", "sector", "weight_pct"]]
    top_sec.columns = ["amfi_code", "top_sector", "top_sector_weight_pct"]

    hhi_full = (
        df_fund[["amfi_code", "scheme_name", "fund_house", "sub_category", "plan"]]
        .merge(hhi_df, on="amfi_code")
        .merge(top_sec, on="amfi_code")
        .sort_values("sector_hhi", ascending=False)
        .reset_index(drop=True)
    )
    hhi_full["sector_hhi"] = hhi_full["sector_hhi"].round(2)
    hhi_full["concentration_level"] = pd.cut(
        hhi_full["sector_hhi"], bins=[0, 1500, 2500, 10000], labels=["Diversified (<1500)", "Moderate (1500-2500)", "Concentrated (>2500)"]
    )
    hhi_full.to_csv(DATA_DIR / "sector_hhi.csv", index=False)

    # Plot Sector HHI comparison across top/bottom equity funds
    fig, ax = plt.subplots(figsize=(12.5, 6.5))
    hhi_plot = hhi_full.drop_duplicates(subset=["scheme_name"]).head(15).sort_values("sector_hhi", ascending=True)
    hhi_plot["short"] = hhi_plot["scheme_name"].str.slice(0, 36)
    colors_hhi = ["#c0392b" if v > 2500 else ("#f39c12" if v > 1500 else "#117864") for v in hhi_plot["sector_hhi"]]
    bars = ax.barh(hhi_plot["short"], hhi_plot["sector_hhi"], color=colors_hhi)
    ax.axvline(1500, color="#117864", linestyle="--", linewidth=1.2, label="Diversified Threshold (1,500)")
    ax.axvline(2500, color="#c0392b", linestyle="--", linewidth=1.2, label="High Concentration Threshold (2,500)")
    for b in bars:
        w = b.get_width()
        ax.text(w + 25, b.get_y() + b.get_height()/2, f"{w:,.0f}", va="center", fontsize=8.5, fontweight="bold")
    ax.set_xlim(0, hhi_plot["sector_hhi"].max() * 1.15)
    ax.set_title("Top 15 Most Sector-Concentrated Equity Funds (Herfindahl-Hirschman Index)", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("Sector HHI Score (Sum of Squared Sector Weights %)")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "19_sector_hhi_concentration.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  -> Saved sector_hhi.csv ({len(hhi_full)} equity funds) and 19_sector_hhi_concentration.png")
    print("=" * 80)
    print("DAY 6 ADVANCED ANALYTICS COMPLETED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    run_advanced_analytics()
