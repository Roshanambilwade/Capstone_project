"""
generate_presentation.py - Builds the 12-slide Bluestock_MF_Presentation.pptx using python-pptx.
Author: Bluestock Fintech Capstone Project
Day 7: Final Report + Presentation + Deployment
"""

from pathlib import Path
import pandas as pd
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
CHART_DIR = BASE_DIR / "reports" / "charts"
REPORT_DIR = BASE_DIR / "reports"

NAVY = RGBColor(10, 37, 64)
BLUE = RGBColor(27, 79, 114)
AMBER = RGBColor(245, 158, 11)
TEAL = RGBColor(17, 120, 100)
DARK = RGBColor(15, 23, 42)
MUTED = RGBColor(100, 116, 139)
WHITE = RGBColor(255, 255, 255)
LIGHT = RGBColor(241, 245, 249)


def add_header(slide, title: str, subtitle: str, slide_num: int):
    # Top navy bar
    """Add a branded page header and slicer summary to a figure."""
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(1.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Gold strip
    strip = slide.shapes.add_shape(1, Inches(0), Inches(1.05), Inches(13.333), Inches(0.06))
    strip.fill.solid()
    strip.fill.fore_color.rgb = AMBER
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.12), Inches(11.0), Inches(0.85))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.size = Pt(12)
    p2.font.color.rgb = RGBColor(203, 213, 225)

    # Slide number
    nb = slide.shapes.add_textbox(Inches(12.2), Inches(0.32), Inches(0.8), Inches(0.4))
    np_p = nb.text_frame.paragraphs[0]
    np_p.text = f"{slide_num}/12"
    np_p.alignment = PP_ALIGN.RIGHT
    np_p.font.size = Pt(12)
    np_p.font.bold = True
    np_p.font.color.rgb = AMBER


def add_bullets(slide, left, top, width, height, items, font_size=14):
    """Place a formatted bullet list in the requested slide area."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK
        p.space_after = Pt(10)


def build_presentation():
    """Create the twelve-slide capstone presentation."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # SLIDE 1: Title Slide
    s1 = prs.slides.add_slide(blank)
    bg = s1.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()

    accent = s1.shapes.add_shape(1, Inches(0), Inches(5.3), Inches(13.333), Inches(0.1))
    accent.fill.solid()
    accent.fill.fore_color.rgb = AMBER
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.9), Inches(1.5), Inches(11.5), Inches(3.4))
    tf = tb.text_frame
    p0 = tf.paragraphs[0]
    p0.text = "BLUESTOCK FINTECH  |  CAPSTONE PROJECT"
    p0.font.size = Pt(16)
    p0.font.bold = True
    p0.font.color.rgb = AMBER

    p1 = tf.add_paragraph()
    p1.text = "\nMutual Fund Analytics Platform"
    p1.font.size = Pt(42)
    p1.font.bold = True
    p1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    p2.text = "\nEnd-to-End Data Engineering, SQLite Star Schema, Risk Analytics & 4-Page BI Dashboard"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(203, 213, 225)

    meta_tb = s1.shapes.add_textbox(Inches(0.9), Inches(5.65), Inches(11.5), Inches(1.0))
    mp = meta_tb.text_frame.paragraphs[0]
    mp.text = "40 Real Schemes   •   10 Datasets   •   87,000+ Rows   •   Python, SQLite, Plotly, Seaborn"
    mp.font.size = Pt(15)
    mp.font.color.rgb = WHITE

    # SLIDE 2: Problem & Objective
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "Problem Statement & Project Objectives", "Solving data fragmentation and risk transparency gaps in Indian mutual funds", 2)
    add_bullets(s2, 0.7, 1.5, 5.8, 5.2, [
        "P1 — Data Fragmentation: AMFI NAV, AUM, SIP & holdings live in disparate TXT/PDF/HTML formats.",
        "P2 — Performance Comparison Gap: Investors lack unified risk-adjusted scoring (Sharpe, Alpha, TER).",
        "P3 — No Benchmark Tracking: Difficult to measure rolling Alpha & Tracking Error vs NIFTY 100.",
        "P4 — Investor Behaviour Blind Spot: Limited visibility into T30/B30, age-cohort & SIP churn risks.",
        "P5 — Slow Static Reporting: Replaced monthly PDFs with interactive 4-page BI dashboards.",
    ], font_size=14)
    add_bullets(s2, 6.9, 1.5, 5.8, 5.2, [
        "O1: Automated ETL pipeline from 10 CSVs + live mfapi.in API",
        "O2: Normalized 11-table SQLite Star Schema (bluestock_mf.db)",
        "O3: Comprehensive EDA (16 charts + 10 key insights)",
        "O4: Composite 0–100 Fund Scorecard & risk metrics",
        "O5–O7: 4-page BI dashboard, cohort/SIP continuity & benchmark tracking",
        "O8: Executive PDF report, 12-slide deck & tagged v1.0 GitHub release",
    ], font_size=14)

    # SLIDE 3: Data Sources
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "Data Sources & 10-Dataset Inventory", "Grounded in AMFI India, NSE/BSE indices, and live mfapi.in JSON endpoints", 3)
    add_bullets(s3, 0.7, 1.45, 11.9, 5.6, [
        "01_fund_master.csv (40 rows): AMFI codes, 10 AMCs, Equity/Debt categories, TER & SEBI risk grades.",
        "02_nav_history.csv (46,000 rows): Daily NAV across 1,150 trading days (Jan 2022 – May 2026).",
        "03_aum_by_fund_house.csv (90 rows): Quarterly AUM for top 10 fund houses (2022–2025).",
        "04_monthly_sip_inflows.csv (48 rows) & 06_industry_folio_count.csv (21 rows): Macro SIP & folio milestones.",
        "05_category_inflows.csv (144 rows) & 07_scheme_performance.csv (40 rows): FY25 flows & performance metrics.",
        "08_investor_transactions.csv (32,778 rows): 5,000 investors across 12 states (SIP/Lumpsum/Redemption).",
        "09_portfolio_holdings.csv (322 rows) & 10_benchmark_indices.csv (8,050 rows): Equity holdings & NIFTY/BSE indices.",
        "Live API (mfapi.in): Fetched real-time & historical NAVs for HDFC Top 100, SBI, ICICI, Nippon, Axis & Kotak Bluechip.",
    ], font_size=14)

    # SLIDE 4: Architecture
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "System Architecture & ETL Star Schema", "5-Layer Data Engineering Pipeline: Extract -> Transform -> Load -> Analyse -> Visualise", 4)
    add_bullets(s4, 0.7, 1.5, 11.9, 5.4, [
        "Layer 1 (Extract): 10 raw CSVs + live REST API ingestion (requests + Pandas) with 100% AMFI code validation.",
        "Layer 2 (Transform): ISO date parsing, holiday forward-fill, daily return calculation, KYC/Tx enum standardization.",
        "Layer 3 (Load): SQLite Star Schema (dim_fund, dim_date + 9 fact tables) indexed on amfi_code, date & state.",
        "Layer 4 (Analyse): Jupyter notebooks for EDA (16 charts), Performance Scorecard, VaR/CVaR, Cohorts & Sector HHI.",
        "Layer 5 (Visualise): 4-page executive BI dashboard (PNGs, Dashboard.pdf, Power BI kit & live interactive web app).",
    ], font_size=15)

    # SLIDE 5: EDA Highlights 1
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "EDA Highlights (1/2): AMC Dominance & SIP Momentum", "SBI MF leads at Rs. 12.50L Cr while monthly SIP inflows hit Rs. 31,002 Cr", 5)
    s5.shapes.add_picture(str(CHART_DIR / "03_aum_growth_by_amc.png"), Inches(0.45), Inches(1.4), width=Inches(6.1))
    s5.shapes.add_picture(str(CHART_DIR / "04_sip_inflow_trend.png"), Inches(6.75), Inches(1.4), width=Inches(6.1))
    add_bullets(s5, 0.5, 5.1, 12.3, 2.0, [
        "SBI MF more than doubled AUM (2022–2025) to Rs. 12.50L Cr; monthly SIP inflows grew 169% to Rs. 31,002 Cr across 9.35 Cr accounts.",
        "Total industry folios nearly doubled from 13.26 Cr (Jan 2022) to 26.12 Cr (Dec 2025), led by Equity (~70% share).",
    ], font_size=13)

    # SLIDE 6: EDA Highlights 2
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "EDA Highlights (2/2): Category Flows & Portfolio Sectors", "Sectoral/Thematic & Flexi Cap lead equity inflows; Banking & IT dominate holdings", 6)
    s6.shapes.add_picture(str(CHART_DIR / "06_category_inflows_heatmap.png"), Inches(0.45), Inches(1.4), width=Inches(6.8))
    s6.shapes.add_picture(str(CHART_DIR / "14_sector_allocation_donut.png"), Inches(7.5), Inches(1.4), width=Inches(5.2))
    add_bullets(s6, 0.5, 5.4, 12.3, 1.8, [
        "Millennials (26–35) drive 41.1% of transactions; B30 cities contribute 33.7% of volume with higher average ticket size (Rs. 1,08,719).",
        "Top equity holdings concentrate in Banking (19.2%), IT (13.4%), and Pharma (12.0%).",
    ], font_size=13)

    # SLIDE 7: Performance Metrics 1
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "Performance Metrics (1/2): Composite Scorecard & Sharpe", "Weighted 0–100 scoring across Return, Sharpe, Alpha, Expense Ratio & Max Drawdown", 7)
    s7.shapes.add_picture(str(CHART_DIR / "18_top12_sharpe_ranking.png"), Inches(0.45), Inches(1.35), width=Inches(6.5))
    df_sc = pd.read_csv(DATA_DIR / "fund_scorecard.csv").head(5)
    bullets_sc = [
        f"#{int(r['overall_rank'])} {r['scheme_name'][:32]} — Score: {r['composite_score']:.2f} (3Y: {r['cagr_3yr_pct']:.1f}%, Sharpe: {r['sharpe_ratio']:.2f})"
        for _, r in df_sc.iterrows()
    ]
    add_bullets(s7, 7.2, 1.6, 5.7, 5.0, ["Top 5 Overall Composite Scorecard Leaders:"] + bullets_sc, font_size=13)

    # SLIDE 8: Performance Metrics 2
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "Performance Metrics (2/2): Benchmark & Tail Risk", "Top 5 equity schemes strongly outperformed NIFTY 50 & NIFTY 100 over 3 years", 8)
    s8.shapes.add_picture(str(CHART_DIR / "benchmark_chart.png"), Inches(0.45), Inches(1.4), width=Inches(6.2))
    s8.shapes.add_picture(str(CHART_DIR / "rolling_sharpe_chart.png"), Inches(6.8), Inches(1.4), width=Inches(6.1))
    add_bullets(s8, 0.5, 5.15, 12.3, 2.0, [
        "Tracking Error vs NIFTY 100 ranged from 18.68% (ICICI Pru Bluechip) to 23.15% (ICICI Pru Midcap).",
        "Small Cap schemes carry highest 95% daily VaR (SBI Small Cap: -2.686%) vs Liquid funds (-0.022%).",
    ], font_size=13)

    # SLIDE 9: Dashboard 1
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "Interactive BI Dashboard (1/2): Overview & Performance", "Pages 1 & 2 featuring Industry KPIs, Risk-Return Scatter & Drill-Through Scorecard", 9)
    s9.shapes.add_picture(str(CHART_DIR / "dashboard_page1_industry_overview.png"), Inches(0.4), Inches(1.5), width=Inches(6.15))
    s9.shapes.add_picture(str(CHART_DIR / "dashboard_page2_fund_performance.png"), Inches(6.75), Inches(1.5), width=Inches(6.15))

    # SLIDE 10: Dashboard 2
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "Interactive BI Dashboard (2/2): Investors & Market Trends", "Pages 3 & 4 featuring State Flows, Age Cohorts, Dual-Axis SIP+NIFTY 50 & Heatmap", 10)
    s10.shapes.add_picture(str(CHART_DIR / "dashboard_page3_investor_analytics.png"), Inches(0.4), Inches(1.5), width=Inches(6.15))
    s10.shapes.add_picture(str(CHART_DIR / "dashboard_page4_sip_market_trends.png"), Inches(6.75), Inches(1.5), width=Inches(6.15))

    # SLIDE 11: Key Findings & Recommendations
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "Key Findings & Strategic Recommendations", "Translating quantitative risk-return insights into WealthTech product actions", 11)
    add_bullets(s11, 0.7, 1.5, 11.9, 5.5, [
        "Direct Plan Advantage: Promote Direct plans (0.66%–0.92% TER vs 1.43%–2.10% Regular) inside recommender flows.",
        "B30 Market Expansion: B30 cities drive 33.7% of volume with higher ticket sizes (Rs. 1,08,719) — high ROI for vernacular UX.",
        "SIP Continuity Alerts: Flagging investors with >35-day SIP gaps enables proactive retention campaigns.",
        "Concentration Guardrails: Surface Sector HHI warnings for concentrated funds (e.g., Axis Bluechip HHI = 2,968).",
        "Core-Satellite Allocation: Pair high-Sharpe equity leaders (Mirae Asset Large Cap, HDFC Mid-Cap) with low-VaR Debt funds.",
    ], font_size=14.5)

    # SLIDE 12: Thank You
    s12 = prs.slides.add_slide(blank)
    bg12 = s12.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg12.fill.solid()
    bg12.fill.fore_color.rgb = NAVY
    bg12.line.fill.background()

    tb12 = s12.shapes.add_textbox(Inches(1.0), Inches(2.2), Inches(11.3), Inches(3.2))
    tf12 = tb12.text_frame
    p12 = tf12.paragraphs[0]
    p12.text = "Thank You"
    p12.alignment = PP_ALIGN.CENTER
    p12.font.size = Pt(48)
    p12.font.bold = True
    p12.font.color.rgb = AMBER

    p12_sub = tf12.add_paragraph()
    p12_sub.text = "\nBluestock Fintech — Mutual Fund Analytics Platform Capstone\nGitHub: https://github.com/Roshanambilwade/Capstone_project (Tag: v1.0)"
    p12_sub.alignment = PP_ALIGN.CENTER
    p12_sub.font.size = Pt(18)
    p12_sub.font.color.rgb = WHITE

    for out_p in [REPORT_DIR / "Bluestock_MF_Presentation.pptx", BASE_DIR / "Bluestock_MF_Presentation.pptx"]:
        prs.save(str(out_p))
        print(f"[+] Saved {out_p} ({out_p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_presentation()
