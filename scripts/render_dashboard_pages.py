"""
render_dashboard_pages.py - Generates 4 Bluestock-branded 16:9 Dashboard Page PNGs
and compiles them into Dashboard.pdf for Day 5 & Day 7 Final Report.
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
mpl_cache = BASE_DIR / ".matplotlib_cache"
mpl_cache.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(mpl_cache)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.gridspec import GridSpec
import seaborn as sns

DATA_DIR = BASE_DIR / "data" / "processed"
DASH_DIR = BASE_DIR / "dashboard"
CHART_DIR = BASE_DIR / "reports" / "charts"
DASH_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#0A2540"
BLUE = "#1B4F72"
TEAL = "#117864"
AMBER = "#F59E0B"
RED = "#C0392B"
BG = "#F1F5F9"
CARD_BG = "#FFFFFF"
BORDER = "#CBD5E1"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#64748B"


def add_header(fig, page_num: int, title: str, subtitle: str, slicers: list[str] | None = None):
    # Top banner
    """Add a branded page header and slicer summary to a figure."""
    banner = patches.Rectangle((0.0, 0.915), 1.0, 0.085, transform=fig.transFigure, facecolor=NAVY, zorder=10)
    fig.add_artist(banner)
    # Amber accent strip
    strip = patches.Rectangle((0.0, 0.910), 1.0, 0.005, transform=fig.transFigure, facecolor=AMBER, zorder=11)
    fig.add_artist(strip)

    # Logo emblem
    logo_box = patches.FancyBboxPatch((0.015, 0.928), 0.028, 0.055, boxstyle="round,pad=0.003",
                                      transform=fig.transFigure, facecolor=AMBER, edgecolor="none", zorder=12)
    fig.add_artist(logo_box)
    fig.text(0.029, 0.955, "B", transform=fig.transFigure, color=NAVY, fontsize=18, fontweight="bold",
             ha="center", va="center", zorder=13)

    fig.text(0.052, 0.964, f"BLUESTOCK FINTECH  |  PAGE {page_num}: {title.upper()}",
             transform=fig.transFigure, color="white", fontsize=14, fontweight="bold", va="center", zorder=12)
    fig.text(0.052, 0.934, subtitle, transform=fig.transFigure, color="#CBD5E1", fontsize=9.5, va="center", zorder=12)

    # Right badge
    fig.text(0.985, 0.955, "Mutual Fund Analytics Platform  •  Dec 2025 / May 2026",
             transform=fig.transFigure, color="#94A3B8", fontsize=9.5, ha="right", va="center", zorder=12)

    if slicers:
        y_s = 0.878
        fig.text(0.018, y_s, "SLICERS:", transform=fig.transFigure, color=TEXT_MUTED, fontsize=8.5, fontweight="bold", va="center")
        x_cur = 0.075
        for s in slicers:
            pill = patches.FancyBboxPatch((x_cur, y_s - 0.014), 0.16, 0.028, boxstyle="round,pad=0.003",
                                          transform=fig.transFigure, facecolor="white", edgecolor=BORDER, linewidth=1)
            fig.add_artist(pill)
            fig.text(x_cur + 0.08, y_s, s, transform=fig.transFigure, color=NAVY, fontsize=8.5, fontweight="bold",
                     ha="center", va="center")
            x_cur += 0.172


def draw_kpi_card(ax, title: str, value: str, sub: str, accent: str = BLUE):
    """Draw a formatted KPI card on a dashboard page."""
    ax.set_facecolor(CARD_BG)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor(BORDER)
        spine.set_linewidth(1.2)
    # Left accent bar
    bar = patches.Rectangle((0, 0), 0.035, 1.0, transform=ax.transAxes, facecolor=accent, edgecolor="none")
    ax.add_patch(bar)
    ax.text(0.09, 0.76, title.upper(), transform=ax.transAxes, fontsize=9, fontweight="bold", color=TEXT_MUTED)
    ax.text(0.09, 0.42, value, transform=ax.transAxes, fontsize=21, fontweight="bold", color=NAVY)
    ax.text(0.09, 0.14, sub, transform=ax.transAxes, fontsize=8.5, color=TEAL, fontweight="bold")


def render_page1(df_aum, df_sip, df_folios):
    """Render industry overview metrics and AUM charts."""
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    add_header(fig, 1, "Industry Overview", "Macro Industry AUM, Retail SIP Momentum & Top 10 AMC Market Share")

    gs = GridSpec(3, 4, figure=fig, top=0.87, bottom=0.08, left=0.05, right=0.97,
                  height_ratios=[0.21, 0.39, 0.40], hspace=0.42, wspace=0.42)

    # 4 KPI Cards
    kpis = [
        ("Total Industry AUM", "₹81.00 L Cr", "▲ +14.8% YoY (Dec 2025)", NAVY),
        ("Monthly SIP Inflows", "₹31,002 Cr", "All-Time High (Dec 2025)", TEAL),
        ("Total Investor Folios", "26.12 Cr", "▲ 97% Growth vs Jan 2022", BLUE),
        ("Active Mutual Fund Schemes", "1,908", "40 Core Schemes Tracked", AMBER),
    ]
    for i, (t, v, s, c) in enumerate(kpis):
        ax_k = fig.add_subplot(gs[0, i])
        draw_kpi_card(ax_k, t, v, s, c)

    # Left: Industry AUM Trend (Top-10 tracked AMCs sum 2022–2025)
    ax1 = fig.add_subplot(gs[1:, 0:2], facecolor=CARD_BG)
    aum_trend = df_aum.groupby("date", as_index=False)["aum_lakh_crore"].sum().sort_values("date")
    ax1.plot(aum_trend["date"], aum_trend["aum_lakh_crore"], color=NAVY, lw=2.8, marker="o", markersize=6)
    ax1.fill_between(aum_trend["date"], aum_trend["aum_lakh_crore"], color=BLUE, alpha=0.14)
    latest_aum = aum_trend.iloc[-1]
    ax1.annotate(f"Top-10 AMC AUM:\n₹{latest_aum['aum_lakh_crore']:.2f}L Cr",
                 xy=(latest_aum["date"], latest_aum["aum_lakh_crore"]),
                 xytext=(-145, -35), textcoords="offset points",
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.5),
                 fontsize=9.5, fontweight="bold", color=RED,
                 bbox=dict(boxstyle="round,pad=0.3", fc="#FEF3C7", ec=RED))
    ax1.set_title("Top-10 AMC Combined AUM Trajectory (2022–2025)", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax1.set_ylabel("AUM (₹ Lakh Crore)", fontsize=10)
    ax1.tick_params(axis="x", rotation=25)
    ax1.grid(True, alpha=0.35)

    # Right: AUM by AMC (Latest Dec 2025)
    ax2 = fig.add_subplot(gs[1:, 2:4], facecolor=CARD_BG)
    latest_dt = df_aum["date"].max()
    amc_latest = df_aum[df_aum["date"] == latest_dt].sort_values("aum_lakh_crore", ascending=True)
    bar_colors = [AMBER if "SBI" in x else BLUE for x in amc_latest["fund_house"]]
    bars = ax2.barh(amc_latest["fund_house"], amc_latest["aum_lakh_crore"], color=bar_colors)
    for b in bars:
        w = b.get_width()
        ax2.text(w + 0.18, b.get_y() + b.get_height()/2, f"₹{w:.2f}L Cr", va="center", fontsize=8.8, fontweight="bold", color=NAVY)
    ax2.set_xlim(0, 14.8)
    ax2.set_title("AUM by Asset Management Company (Dec 2025)", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax2.set_xlabel("AUM (₹ Lakh Crore)", fontsize=10)
    ax2.grid(True, axis="x", alpha=0.35)

    out_p = DASH_DIR / "page1_industry_overview.png"
    plt.savefig(out_p, dpi=200)
    plt.savefig(CHART_DIR / "dashboard_page1_industry_overview.png", dpi=200)
    plt.close(fig)
    return out_p


def render_page2(df_score, df_nav, df_bench):
    """Render fund performance and benchmark comparison visuals."""
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    add_header(fig, 2, "Fund Performance",
               "Risk vs. Return Scatter, Composite Scorecard Ranking & 3Y NAV vs. Benchmark",
               slicers=["Fund House: All (10)", "Category: All (Eq/Debt)", "Plan: Direct & Regular"])

    gs = GridSpec(2, 2, figure=fig, top=0.80, bottom=0.06, left=0.05, right=0.975, hspace=0.36, wspace=0.18)

    # Top-Left: Risk vs Return Scatter
    ax1 = fig.add_subplot(gs[0, 0], facecolor=CARD_BG)
    df_perf = pd.read_csv(DATA_DIR / "07_scheme_performance.csv")
    sc_m = df_score.merge(df_perf[["amfi_code", "std_dev_ann_pct"]], on="amfi_code")
    for cat, col in [("Equity", BLUE), ("Debt", TEAL)]:
        sub = sc_m[sc_m["category"] == cat]
        ax1.scatter(sub["cagr_3yr_pct"], sub["std_dev_ann_pct"], s=sub["aum_crore"]/90, alpha=0.75, color=col, edgecolors="white", label=cat)
    ax1.set_title("Return (3Y CAGR %) vs. Risk (Std Dev %) — Bubble = AUM", fontsize=11.5, fontweight="bold", color=NAVY)
    ax1.set_xlabel("3-Year CAGR (%)", fontsize=9.5)
    ax1.set_ylabel("Annualized Std Dev (%)", fontsize=9.5)
    ax1.legend(loc="upper left", frameon=True)
    ax1.grid(True, alpha=0.35)

    # Top-Right: Top 8 Fund Scorecard Table
    ax2 = fig.add_subplot(gs[0, 1], facecolor=CARD_BG)
    ax2.axis("off")
    ax2.set_title("Composite Fund Scorecard (Top 8 Schemes — Drill-Through Enabled)", fontsize=11.5, fontweight="bold", color=NAVY, pad=8)
    top8 = df_score.head(8)[["overall_rank", "scheme_name", "cagr_3yr_pct", "sharpe_ratio", "alpha_ann_pct", "composite_score"]].copy()
    top8["scheme_name"] = top8["scheme_name"].str.slice(0, 28)
    top8.columns = ["Rank", "Scheme Name", "3Y%", "Sharpe", "Alpha%", "Score"]
    tbl = ax2.table(cellText=top8.values, colLabels=top8.columns, loc="center", cellLoc="center",
                    colWidths=[0.08, 0.46, 0.11, 0.12, 0.12, 0.11])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.0)
    tbl.scale(1.0, 1.48)
    for (r, c), cell in tbl.get_celld().items():
        if r == 0:
            cell.set_facecolor(NAVY)
            cell.set_text_props(color="white", fontweight="bold")
        elif r % 2 == 1:
            cell.set_facecolor("#F8FAFC")
        cell.set_edgecolor(BORDER)

    # Bottom (Full Width): Top 3 Funds NAV vs NIFTY 100
    ax3 = fig.add_subplot(gs[1, :], facecolor=CARD_BG)
    top3_codes = df_score[df_score["category"] == "Equity"].head(3)["amfi_code"].tolist()
    dates_3y = sorted(df_nav["date"].unique())[-756:]
    start_3y = dates_3y[0]
    nav_sub = df_nav[(df_nav["amfi_code"].isin(top3_codes)) & (df_nav["date"] >= start_3y)].sort_values(["amfi_code", "date"]).copy()
    nav_sub = nav_sub.merge(df_score[["amfi_code", "scheme_name"]], on="amfi_code")
    nav_sub["idx"] = nav_sub.groupby("amfi_code")["nav"].transform(lambda s: s / s.iloc[0] * 100.0)
    for (c, g), col in zip(nav_sub.groupby("amfi_code"), [BLUE, TEAL, AMBER]):
        ax3.plot(g["date"], g["idx"], lw=2.1, color=col, label=g["scheme_name"].iloc[0].split(" - ")[0])

    n100 = df_bench[(df_bench["index_name"] == "NIFTY100") & (df_bench["date"] >= start_3y)].sort_values("date").copy()
    n100["idx"] = n100["close_value"] / n100["close_value"].iloc[0] * 100.0
    ax3.plot(n100["date"], n100["idx"], lw=2.3, color=RED, linestyle="--", label="NIFTY 100 (Benchmark)")
    ax3.set_title("3-Year Indexed NAV Performance: Top 3 Scorecard Equity Funds vs. NIFTY 100", fontsize=11.5, fontweight="bold", color=NAVY)
    ax3.set_ylabel("Indexed Value (Base = 100)", fontsize=9.5)
    ax3.legend(loc="upper left", ncol=4, fontsize=9)
    ax3.grid(True, alpha=0.35)

    out_p = DASH_DIR / "page2_fund_performance.png"
    plt.savefig(out_p, dpi=200)
    plt.savefig(CHART_DIR / "dashboard_page2_fund_performance.png", dpi=200)
    plt.close(fig)
    return out_p


def render_page3(df_tx):
    """Render investor transaction and demographic visuals."""
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    add_header(fig, 3, "Investor Analytics",
               "Geographic Flows, Transaction Mix, Age-Cohort SIP Ticket Sizes & Monthly Volume",
               slicers=["State: All (12 States)", "Age Group: All (18–56+)", "City Tier: T30 & B30"])

    gs = GridSpec(2, 2, figure=fig, top=0.80, bottom=0.07, left=0.10, right=0.97, hspace=0.38, wspace=0.22)

    # Top-Left: Transaction Amount by State
    ax1 = fig.add_subplot(gs[0, 0], facecolor=CARD_BG)
    st_df = (df_tx.groupby("state", as_index=False)["amount_inr"].sum()
             .assign(cr=lambda d: d["amount_inr"] / 1e7).sort_values("cr", ascending=True))
    bars = ax1.barh(st_df["state"], st_df["cr"], color=BLUE)
    for b in bars:
        w = b.get_width()
        ax1.text(w + 0.3, b.get_y() + b.get_height()/2, f"₹{w:.1f}Cr", va="center", fontsize=8)
    ax1.set_xlim(0, st_df["cr"].max() * 1.18)
    ax1.set_title("Total Transaction Value by State (₹ Crore)", fontsize=11.5, fontweight="bold", color=NAVY)
    ax1.grid(True, axis="x", alpha=0.35)

    # Top-Right: SIP vs Lumpsum vs Redemption Donut
    ax2 = fig.add_subplot(gs[0, 1], facecolor=CARD_BG)
    tx_split = df_tx["transaction_type"].value_counts()
    ax2.pie(tx_split.values, labels=tx_split.index, autopct="%1.1f%%", startangle=120, pctdistance=0.77,
            colors=[TEAL, NAVY, AMBER], wedgeprops=dict(width=0.45, edgecolor="white", lw=2),
            textprops={"fontsize": 10, "fontweight": "bold"})
    ax2.set_title("Transaction Volume Split: SIP vs Lumpsum vs Redemption", fontsize=11.5, fontweight="bold", color=NAVY)

    # Bottom-Left: Age Group vs Avg SIP Amount
    ax3 = fig.add_subplot(gs[1, 0], facecolor=CARD_BG)
    age_order = ["18-25", "26-35", "36-45", "46-55", "56+"]
    sip_age = df_tx[df_tx["transaction_type"] == "SIP"].groupby("age_group")["amount_inr"].mean().reindex(age_order)
    bars3 = ax3.bar(sip_age.index, sip_age.values, color=TEAL, width=0.55)
    for b in bars3:
        h = b.get_height()
        ax3.text(b.get_x() + b.get_width()/2, h + 150, f"₹{h:,.0f}", ha="center", fontsize=8.5, fontweight="bold")
    ax3.set_ylim(0, sip_age.max() * 1.18)
    ax3.set_title("Average Monthly SIP Ticket Size by Age Group (INR)", fontsize=11.5, fontweight="bold", color=NAVY)
    ax3.set_ylabel("Avg SIP Amount (INR)")
    ax3.grid(True, axis="y", alpha=0.35)

    # Bottom-Right: Monthly Transaction Volume Line
    ax4 = fig.add_subplot(gs[1, 1], facecolor=CARD_BG)
    df_tx["ym"] = df_tx["transaction_date"].dt.to_period("M").astype(str)
    m_vol = df_tx.groupby("ym", as_index=False)["tx_id"].count().sort_values("ym")
    x_m = np.arange(len(m_vol))
    ax4.plot(x_m, m_vol["tx_id"], color=NAVY, lw=2.3, marker="o", markersize=4)
    ax4.fill_between(x_m, m_vol["tx_id"], color=BLUE, alpha=0.12)
    ax4.set_xticks(x_m[::4])
    ax4.set_xticklabels(m_vol["ym"].iloc[::4], rotation=25, ha="right")
    ax4.set_title("Monthly Investor Transaction Volume (2024–2025)", fontsize=11.5, fontweight="bold", color=NAVY)
    ax4.set_ylabel("Transactions Count")
    ax4.grid(True, alpha=0.35)

    out_p = DASH_DIR / "page3_investor_analytics.png"
    plt.savefig(out_p, dpi=200)
    plt.savefig(CHART_DIR / "dashboard_page3_investor_analytics.png", dpi=200)
    plt.close(fig)
    return out_p


def render_page4(df_sip, df_cat, df_bench):
    """Render SIP flow, category, and market trend visuals."""
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    add_header(fig, 4, "SIP & Market Trends",
               "Monthly SIP Inflows vs. NIFTY 50, FY25 Category Heatmap & Top 5 Categories")

    gs = GridSpec(2, 2, figure=fig, top=0.87, bottom=0.07, left=0.115, right=0.96,
                  height_ratios=[0.46, 0.54], hspace=0.40, wspace=0.44)

    # Top-Left: Dual-Axis SIP Inflow (Bar) + NIFTY 50 (Line) 2022–2025
    ax1 = fig.add_subplot(gs[0, 0], facecolor=CARD_BG)
    sip_s = df_sip.sort_values("month").copy()
    n50 = df_bench[df_bench["index_name"] == "NIFTY50"].copy()
    n50["month"] = n50["date"].dt.to_period("M").astype(str)
    n50_m = n50.groupby("month", as_index=False)["close_value"].mean()
    dual = sip_s.merge(n50_m, on="month", how="inner")

    x_d = np.arange(len(dual))
    ax1.bar(x_d, dual["sip_inflow_crore"], color=BLUE, alpha=0.75, label="SIP Inflow (₹ Cr)")
    ax1_r = ax1.twinx()
    ax1_r.plot(x_d, dual["close_value"], color=AMBER, lw=2.5, marker=".", label="NIFTY 50 Avg")
    ax1.set_xticks(x_d[::6])
    ax1.set_xticklabels(dual["month"].iloc[::6], rotation=25, ha="right")
    ax1.set_ylabel("SIP Inflow (₹ Cr)", color=BLUE, fontweight="bold")
    ax1_r.set_ylabel("NIFTY 50 Level", color="#B45309", fontweight="bold")
    ax1.set_title("Dual-Axis: Monthly SIP Inflow vs. NIFTY 50 (2022–2025)", fontsize=11.5, fontweight="bold", color=NAVY)

    # Top-Right: Top 5 Categories by Net Inflow FY25 + YoY SIP KPI Callout
    ax2 = fig.add_subplot(gs[0, 1], facecolor=CARD_BG)
    top5_cat = df_cat.groupby("category", as_index=False)["net_inflow_crore"].sum().sort_values("net_inflow_crore", ascending=True).tail(5)
    bars2 = ax2.barh(top5_cat["category"], top5_cat["net_inflow_crore"] / 1000.0, color=[BLUE, BLUE, BLUE, TEAL, AMBER])
    for b in bars2:
        w = b.get_width()
        ax2.text(w + 5, b.get_y() + b.get_height()/2, f"₹{w:,.1f}K Cr", va="center", fontsize=8.5, fontweight="bold")
    ax2.set_xlim(0, (top5_cat["net_inflow_crore"].max()/1000.0) * 1.22)
    ax2.set_title("Top 5 Categories by Cumulative Net Inflow (FY 2024–25)", fontsize=11.5, fontweight="bold", color=NAVY)
    ax2.set_xlabel("Cumulative Net Inflow (₹ Thousand Crore)")
    # YoY SIP Accounts KPI badge
    latest_yoy = sip_s["yoy_growth_pct"].dropna().iloc[-1]
    ax2.text(0.97, 0.12, f"Latest SIP Inflow YoY Growth:\n+{latest_yoy:.2f}%  |  9.35 Cr Accounts",
             transform=ax2.transAxes, ha="right", va="bottom", fontsize=9, fontweight="bold",
             color=TEAL, bbox=dict(boxstyle="round,pad=0.35", fc="#ECFDF5", ec=TEAL))

    # Bottom (Full Width): Category Inflow Heatmap
    ax3 = fig.add_subplot(gs[1, :], facecolor=CARD_BG)
    piv = df_cat.pivot(index="category", columns="month", values="net_inflow_crore")
    piv = piv.loc[piv.sum(axis=1).sort_values(ascending=False).index]
    sns.heatmap(piv, annot=True, fmt=".0f", cmap="YlGnBu", linewidths=0.4, cbar_kws={"label": "Net Inflow (₹ Cr)"},
                annot_kws={"size": 7.5}, ax=ax3)
    ax3.set_title("FY 2024–25 Monthly Category Net Inflows Heatmap (₹ Crore)", fontsize=11.5, fontweight="bold", color=NAVY)
    ax3.set_xlabel("Month")
    ax3.set_ylabel("Fund Category")

    out_p = DASH_DIR / "page4_sip_market_trends.png"
    plt.savefig(out_p, dpi=200)
    plt.savefig(CHART_DIR / "dashboard_page4_sip_market_trends.png", dpi=200)
    plt.close(fig)
    return out_p


def main():
    """Run this module as a command-line entry point."""
    df_aum = pd.read_csv(DATA_DIR / "03_aum_by_fund_house.csv", parse_dates=["date"])
    df_sip = pd.read_csv(DATA_DIR / "04_monthly_sip_inflows.csv")
    df_cat = pd.read_csv(DATA_DIR / "05_category_inflows.csv")
    df_folios = pd.read_csv(DATA_DIR / "06_industry_folio_count.csv")
    df_score = pd.read_csv(DATA_DIR / "fund_scorecard.csv")
    df_nav = pd.read_csv(DATA_DIR / "02_nav_history.csv", parse_dates=["date"])
    df_tx = pd.read_csv(DATA_DIR / "08_investor_transactions.csv", parse_dates=["transaction_date"])
    df_bench = pd.read_csv(DATA_DIR / "10_benchmark_indices.csv", parse_dates=["date"])

    p1 = render_page1(df_aum, df_sip, df_folios)
    p2 = render_page2(df_score, df_nav, df_bench)
    p3 = render_page3(df_tx)
    p4 = render_page4(df_sip, df_cat, df_bench)

    # Combine 4 PNGs into Dashboard.pdf
    imgs = [Image.open(p).convert("RGB") for p in [p1, p2, p3, p4]]
    pdf_dash = DASH_DIR / "Dashboard.pdf"
    pdf_root = BASE_DIR / "Dashboard.pdf"
    imgs[0].save(pdf_dash, save_all=True, append_images=imgs[1:], resolution=200.0)
    imgs[0].save(pdf_root, save_all=True, append_images=imgs[1:], resolution=200.0)

    print("[+] Generated 4 dashboard page PNGs and Dashboard.pdf successfully!")
    for p in [p1, p2, p3, p4, pdf_dash]:
        print(f"    - {p.name} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
