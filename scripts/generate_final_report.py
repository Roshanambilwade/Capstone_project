"""
generate_final_report.py - Builds the 16-18 page Final_Report.pdf using ReportLab.
Author: Bluestock Fintech Capstone Project
Day 7: Final Report + Presentation + Deployment
"""

from pathlib import Path
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
CHART_DIR = BASE_DIR / "reports" / "charts"
REPORT_DIR = BASE_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#0A2540")
BLUE = colors.HexColor("#1B4F72")
AMBER = colors.HexColor("#F59E0B")
TEAL = colors.HexColor("#117864")
LIGHT_BG = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")


def header_footer(canvas, doc):
    """Draw report headers, footers, and page numbers."""
    canvas.saveState()
    w, h = A4
    if doc.page > 1:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(1.5 * cm, h - 1.3 * cm, w - 1.5 * cm, h - 1.3 * cm)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.setFillColor(NAVY)
        canvas.drawString(1.5 * cm, h - 1.1 * cm, "BLUESTOCK FINTECH  |  MUTUAL FUND ANALYTICS PLATFORM")
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawRightString(w - 1.5 * cm, h - 1.1 * cm, "Capstone Project Final Report")

        canvas.line(1.5 * cm, 1.3 * cm, w - 1.5 * cm, 1.3 * cm)
        canvas.drawString(1.5 * cm, 0.9 * cm, "Educational & Analytical Capstone — Sourced from AMFI India & mfapi.in")
        canvas.drawRightString(w - 1.5 * cm, 0.9 * cm, f"Page {doc.page}")
    canvas.restoreState()


def make_table(data, col_widths=None):
    """Create a consistently styled table for the report."""
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 8.5),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tbl


def add_chart(story, filename: str, caption: str, styles, width=6.4 * inch, height=3.4 * inch):
    """Add a chart and caption when its source image is available."""
    p = CHART_DIR / filename
    if p.exists():
        story.append(Image(str(p), width=width, height=height, kind="proportional"))
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<i>{caption}</i>", styles["Caption"]))
        story.append(Spacer(1, 10))


def build_report():
    """Build the final project report in both delivery locations."""
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CoverTitle", fontSize=26, leading=32, textColor=NAVY, fontName="Helvetica-Bold", spaceAfter=10))
    styles.add(ParagraphStyle(name="CoverSub", fontSize=13, leading=18, textColor=BLUE, fontName="Helvetica", spaceAfter=20))
    styles.add(ParagraphStyle(name="H1", fontSize=16, leading=20, textColor=NAVY, fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=8))
    styles.add(ParagraphStyle(name="H2", fontSize=12, leading=16, textColor=BLUE, fontName="Helvetica-Bold", spaceBefore=8, spaceAfter=5))
    styles.add(ParagraphStyle(name="Body", fontSize=9.5, leading=14, textColor=colors.HexColor("#1E293B"), spaceAfter=6))
    styles.add(ParagraphStyle(name="BulletItem", fontSize=9.5, leading=13.5, leftIndent=14, textColor=colors.HexColor("#1E293B"), spaceAfter=4))
    styles.add(ParagraphStyle(name="Caption", fontSize=8.5, leading=11, alignment=1, textColor=colors.HexColor("#475569")))

    df_score = pd.read_csv(DATA_DIR / "fund_scorecard.csv")
    df_var = pd.read_csv(DATA_DIR / "var_cvar_report.csv")
    df_coh = pd.read_csv(DATA_DIR / "cohort_analysis.csv")
    df_hhi = pd.read_csv(DATA_DIR / "sector_hhi.csv")
    df_cont = pd.read_csv(DATA_DIR / "sip_continuity.csv")

    story = []

    # -------------------------------------------------------------------------
    # PAGE 1: COVER PAGE
    # -------------------------------------------------------------------------
    banner_tbl = Table([["BLUESTOCK FINTECH  |  CAPSTONE PROJECT REPORT"]], colWidths=[6.8 * inch])
    banner_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, -1), AMBER),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 13),
        ("TOPPADDING", (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
    ]))
    story.append(banner_tbl)
    story.append(Spacer(1, 36))
    story.append(Paragraph("Mutual Fund Analytics Platform", styles["CoverTitle"]))
    story.append(Paragraph("End-to-End Data Engineering, SQLite Star Schema, Risk Analytics & Interactive BI Dashboard", styles["CoverSub"]))
    story.append(Spacer(1, 18))

    meta = [
        ["Project Attribute", "Details"],
        ["Organization", "Bluestock Fintech Pvt. Ltd."],
        ["Domain", "Indian Mutual Fund Industry / WealthTech"],
        ["Data Sources", "AMFI India, mfapi.in REST API, NSE/BSE Indices"],
        ["Tech Stack", "Python 3.14, Pandas, NumPy, SciPy, SQLite, SQLAlchemy, Plotly, Seaborn"],
        ["Repository", "https://github.com/Roshanambilwade/Capstone_project"],
        ["Release Tag", "v1.0 (Full 7-Day Pipeline Complete)"],
    ]
    story.append(make_table(meta, col_widths=[2.2 * inch, 4.6 * inch]))
    story.append(Spacer(1, 28))

    kpi_cover = [
        ["40 Schemes", "10 Core Datasets", "87,000+ Rows", "19+ Visualizations"],
        ["34 Equity & 6 Debt", "Live mfapi.in Sync", "46K NAV + 32.7K Tx", "4-Page BI Dashboard"],
    ]
    ktbl = Table(kpi_cover, colWidths=[1.7 * inch] * 4)
    ktbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 11),
        ("BACKGROUND", (0, 1), (-1, 1), LIGHT_BG),
        ("FONTSIZE", (0, 1), (-1, 1), 8.5),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
    ]))
    story.append(ktbl)
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGE 2: TABLE OF CONTENTS & EXECUTIVE SUMMARY
    # -------------------------------------------------------------------------
    story.append(Paragraph("1. Executive Summary", styles["H1"]))
    story.append(Paragraph(
        "India's mutual fund industry has experienced unprecedented retail adoption, surpassing Rs. 81 Lakh Crore in Assets Under Management (AUM), "
        "26.12 Crore investor folios, and an all-time high of Rs. 31,002 Crore in monthly Systematic Investment Plan (SIP) inflows as of December 2025. "
        "Despite this scale, retail investors and financial advisors frequently rely on fragmented PDF reports and disconnected AMFI tables.",
        styles["Body"]
    ))
    story.append(Paragraph(
        "This capstone delivers a production-style <b>Mutual Fund Analytics Platform</b> for Bluestock Fintech. The platform automates data ingestion "
        "from 10 structured AMFI/market datasets and live <code>mfapi.in</code> endpoints, validates and loads 11 normalized tables into a SQLite Star Schema "
        "(<code>bluestock_mf.db</code>), executes 16+ exploratory charts, computes institutional-grade risk metrics (CAGR, Sharpe, Sortino, Jensen's Alpha, Beta, "
        "Maximum Drawdown, 95% Historical VaR/CVaR, Rolling 90-day Sharpe, and Sector HHI), and presents insights via an interactive 4-page dashboard.",
        styles["Body"]
    ))

    toc = [
        ["Section", "Topic", "Key Deliverables"],
        ["1", "Executive Summary", "Industry context & platform impact"],
        ["2", "Problem Statement & Objectives", "5 business problems & 8 measurable objectives"],
        ["3", "Data Sources & Ingestion (Day 1)", "10 CSVs + 6 live mfapi.in schemes"],
        ["4", "ETL Design & Star Schema (Day 2)", "bluestock_mf.db (11 tables), schema.sql, queries.sql"],
        ["5", "Exploratory Data Analysis (Day 3)", "16 high-res charts + 10 data-backed findings"],
        ["6", "Fund Performance & Risk (Day 4)", "Composite Scorecard (0-100), Alpha/Beta, Benchmark chart"],
        ["7", "Advanced Risk & Cohorts (Day 6)", "VaR/CVaR, Rolling Sharpe, Cohort/Continuity, HHI, Recommender"],
        ["8", "BI Dashboard Screenshots (Day 5)", "4-page executive dashboard + interactive web app"],
        ["9", "Recommendations & Limitations", "Actionable WealthTech roadmap & model caveats"],
    ]
    story.append(Spacer(1, 8))
    story.append(make_table(toc, col_widths=[0.7 * inch, 2.5 * inch, 3.6 * inch]))
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGE 3: PROBLEM STATEMENT & OBJECTIVES
    # -------------------------------------------------------------------------
    story.append(Paragraph("2. Problem Statement & Project Objectives", styles["H1"]))
    problems = [
        ["ID", "Business Problem", "Platform Solution"],
        ["P1", "Data Fragmentation across AMFI TXT, PDF & HTML tables", "Automated Python ETL consolidating 10 CSVs + API into SQLite"],
        ["P2", "Performance Comparison Gap across AMCs", "Unified 0-100 Composite Scorecard combining Return, Sharpe, Alpha, TER, DD"],
        ["P3", "Lack of Benchmark Tracking vs Nifty indices", "OLS regression against NIFTY 100 computing Alpha, Beta & Tracking Error"],
        ["P4", "Investor Behaviour Blind Spot (demographics & churn)", "State/Tier/Age segmentation, Cohort analysis & 35-day SIP gap detector"],
        ["P5", "Slow Static Monthly PDF Reporting", "Self-service 4-page BI dashboard with slicers, tooltips & drill-through"],
    ]
    story.append(make_table(problems, col_widths=[0.6 * inch, 2.9 * inch, 3.3 * inch]))
    story.append(Spacer(1, 14))
    story.append(Paragraph("2.1 Project Objectives Scorecard", styles["H2"]))
    objs = [
        ["#", "Objective", "Outcome Achieved", "Status"],
        ["O1", "Automated ETL pipeline from AMFI data", "data_ingestion.py, live_nav_fetch.py, run_pipeline.py", "Complete"],
        ["O2", "Normalised SQL star schema", "schema.sql + bluestock_mf.db (2 dim, 9 fact tables)", "Complete"],
        ["O3", "Comprehensive EDA on NAV & AUM", "EDA_Analysis.ipynb with 16 charts + 10 findings", "Complete"],
        ["O4", "Performance & risk metrics per scheme", "fund_scorecard.csv, alpha_beta.csv, Performance_Analytics.ipynb", "Complete"],
        ["O5", "Interactive BI dashboard", "4-page Dashboard PNGs, Dashboard.pdf, Power BI kit & web app", "Complete"],
        ["O6", "Investor transaction & cohort analysis", "cohort_analysis.csv, sip_continuity.csv", "Complete"],
        ["O7", "Benchmark vs NIFTY 50 / NIFTY 100", "benchmark_chart.png + 3Y Tracking Error metrics", "Complete"],
        ["O8", "Final Report, Slides & Clean Repo", "Final_Report.pdf, Bluestock_MF_Presentation.pptx, Git v1.0", "Complete"],
    ]
    story.append(make_table(objs, col_widths=[0.5 * inch, 2.2 * inch, 3.1 * inch, 1.0 * inch]))
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGE 4: DATA SOURCES & INGESTION
    # -------------------------------------------------------------------------
    story.append(Paragraph("3. Data Sources & Ingestion Architecture (Day 1)", styles["H1"]))
    story.append(Paragraph(
        "Reference scheme metadata, selected NAV anchors, public AUM/SIP/folio figures, and benchmark histories are drawn from AMFI India, NSE/BSE, and <code>api.mfapi.in</code>. "
        "The supplied NAV series also includes modeled observations, while investor transactions are synthetic. During ingestion, all 40 AMFI codes matched between <code>01_fund_master.csv</code> and <code>02_nav_history.csv</code>.",
        styles["Body"]
    ))
    inv = [
        ["Dataset", "Rows", "Granularity / Key", "Primary Purpose"],
        ["01_fund_master.csv", "40", "amfi_code (PK)", "Scheme metadata, AMC, category, TER, risk grade"],
        ["02_nav_history.csv", "46,000", "amfi_code + date", "Daily NAV (Jan 2022 – May 2026, 1,150 trading days)"],
        ["03_aum_by_fund_house.csv", "90", "fund_house + date", "Quarterly AMC AUM (2022–2025) in Rs. Lakh Crore"],
        ["04_monthly_sip_inflows.csv", "48", "month", "Monthly industry SIP inflow, active accounts & SIP AUM"],
        ["05_category_inflows.csv", "144", "month + category", "FY 2024–25 monthly net inflows across 12 categories"],
        ["06_industry_folio_count.csv", "21", "month", "Industry folio milestones (13.26 Cr to 26.12 Cr)"],
        ["07_scheme_performance.csv", "40", "amfi_code", "Source trailing returns, Sharpe, Alpha, Beta & AUM"],
        ["08_investor_transactions.csv", "32,778", "tx_id (generated)", "5,000 retail investors across 12 states (SIP/Lumpsum/Redemp)"],
        ["09_portfolio_holdings.csv", "322", "amfi_code + stock", "Top equity stock holdings & sector weights (Dec 2025)"],
        ["10_benchmark_indices.csv", "8,050", "date + index_name", "Daily close for NIFTY 50, NIFTY 100, Midcap 150, BSE SmallCap"],
    ]
    story.append(make_table(inv, col_widths=[1.8 * inch, 0.7 * inch, 1.4 * inch, 2.9 * inch]))
    story.append(Spacer(1, 12))
    story.append(Paragraph("3.1 Live API Integration (mfapi.in)", styles["H2"]))
    story.append(Paragraph(
        "The script <code>live_nav_fetch.py</code> fetches historical & latest NAV JSON payloads for 6 flagship schemes: "
        "HDFC Top 100 (125497, 3,211 records), SBI Bluechip (119551, 3,354 records), ICICI Pru Bluechip (120503, 3,426 records), "
        "Nippon India Large Cap (118632, 3,417 records), Axis Bluechip (119092, 3,683 records), and Kotak Bluechip (120841, 3,420 records).",
        styles["Body"]
    ))
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGE 5: ETL DESIGN & STAR SCHEMA
    # -------------------------------------------------------------------------
    story.append(Paragraph("4. System Architecture, ETL Pipeline & SQLite Star Schema (Day 2)", styles["H1"]))
    story.append(Paragraph(
        "The ETL pipeline (<code>data_cleaning.py</code>) standardizes heterogeneous date formats to ISO <code>YYYY-MM-DD</code>, removes duplicates, "
        "validates <code>nav &gt; 0</code> and <code>amount_inr &gt; 0</code>, forward-fills non-trading gaps, normalizes transaction types "
        "(<code>SIP</code>, <code>Lumpsum</code>, <code>Redemption</code>) and KYC statuses (<code>Verified</code> 92% / <code>Pending</code> 8%), "
        "and enforces SEBI expense ratio bounds (<code>0.1% - 2.5%</code>).",
        styles["Body"]
    ))
    schema_tbl = [
        ["SQLite Table", "Type", "Rows", "Key Columns & Constraints"],
        ["dim_fund", "Dimension", "40", "PK: amfi_code; fund_house, category, sub_category, plan, risk_category"],
        ["dim_date", "Dimension", "1,642", "PK: date_id (YYYYMMDD); unique date, year, month, quarter, is_weekday"],
        ["fact_nav", "Fact", "46,000", "FK: amfi_code, date; nav, daily_return_pct"],
        ["fact_transactions", "Fact", "32,778", "PK: tx_id; FK: amfi_code, date; state, city_tier, age_group, kyc_status"],
        ["fact_performance", "Fact", "40", "PK/FK: amfi_code; 1Y/3Y/5Y CAGR, Sharpe, Alpha, Beta, expense_ratio"],
        ["fact_aum", "Fact", "90", "FK: date; fund_house, aum_lakh_crore, aum_crore, num_schemes"],
        ["fact_portfolio", "Fact", "322", "FK: amfi_code, portfolio_date; stock_symbol, sector, weight_pct"],
        ["fact_sip_industry", "Fact", "48", "month, sip_inflow_crore, active_sip_accounts_crore, yoy_growth_pct"],
        ["fact_category_inflows", "Fact", "144", "month, category, net_inflow_crore"],
        ["fact_industry_folios", "Fact", "21", "month, total_folios_crore, equity/debt/hybrid/others folios"],
        ["fact_benchmark", "Fact", "8,050", "FK: date; index_name, close_value"],
    ]
    story.append(make_table(schema_tbl, col_widths=[1.5 * inch, 0.9 * inch, 0.7 * inch, 3.7 * inch]))
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGES 6-9: EXPLORATORY DATA ANALYSIS (EDA)
    # -------------------------------------------------------------------------
    story.append(Paragraph("5. Exploratory Data Analysis (Day 3)", styles["H1"]))
    story.append(Paragraph(
        "Sixteen publication-quality visualizations were generated in <code>EDA_Analysis.ipynb</code>. Below are the core market, AMC, SIP, demographic, and portfolio findings.",
        styles["Body"]
    ))
    add_chart(story, "01_nav_trend_all_schemes.png", "Figure 1: Daily Indexed NAV Growth Across All 40 Schemes (Base = 100, Jan 2022 – May 2026).", styles)
    add_chart(story, "03_aum_growth_by_amc.png", "Figure 2: Grouped Bar Chart of AMC AUM Growth (2022–2025) Highlighting SBI MF at Rs. 12.50L Cr.", styles)
    story.append(PageBreak())

    add_chart(story, "04_sip_inflow_trend.png", "Figure 3: Monthly Retail SIP Inflows Reaching All-Time High of Rs. 31,002 Cr in Dec 2025.", styles)
    add_chart(story, "06_category_inflows_heatmap.png", "Figure 4: FY 2024–25 Category Net Inflows Heatmap Across 12 Fund Categories.", styles)
    story.append(PageBreak())

    add_chart(story, "10_sip_by_state_hbar.png", "Figure 5: State-Wise Retail SIP Capital Inflow Distribution Across 12 Covered States.", styles)
    add_chart(story, "12_folio_count_growth.png", "Figure 6: Industry Mutual Fund Folio Expansion from 13.26 Cr (Jan 2022) to 26.12 Cr (Dec 2025).", styles)
    story.append(PageBreak())

    add_chart(story, "14_sector_allocation_donut.png", "Figure 7: Aggregate Equity Portfolio Sector Allocation (Dec 2025) — Banking, IT & Pharma Lead.", styles, width=5.0 * inch, height=3.6 * inch)
    story.append(Paragraph("5.1 Summary of Top EDA Insights", styles["H2"]))
    eda_bullets = [
        "1. Equity schemes more than doubled on average (Base 100 to ~222.3 indexed by May 2026), propelled by the 2023 bull run.",
        "2. SBI Mutual Fund leads the industry at Rs. 12.50L Cr (Dec 2025), ahead of ICICI Prudential (Rs. 10.74L Cr) and HDFC MF (Rs. 9.30L Cr).",
        "3. Monthly SIP inflows expanded 169% from Rs. 11,517 Cr (Jan 2022) to Rs. 31,002 Cr (Dec 2025) across 9.35 Cr active accounts.",
        "4. Millennials (26–35) drive 41.1% of transactions; B30 cities contribute 33.7% of volume with a higher average ticket size (Rs. 1,08,719) than T30 (Rs. 1,06,785).",
        "5. Direct plans maintain lower expense ratios (0.66%–0.92%) than Regular plans (1.43%–2.10%), preserving long-term compounding."
    ]
    for b in eda_bullets:
        story.append(Paragraph(b, styles["BulletItem"]))
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGES 10-12: FUND PERFORMANCE & RISK ANALYTICS (DAY 4)
    # -------------------------------------------------------------------------
    story.append(Paragraph("6. Fund Performance & Risk Analytics (Day 4)", styles["H1"]))
    story.append(Paragraph(
        "Using daily returns across 1,150 trading days, we computed annualized return, 1Y/3Y/Full-Span CAGR, Sharpe & Sortino ratios (Rf = 6.5%), "
        "OLS Alpha & Beta against NIFTY 100, Tracking Error, Maximum Drawdown, and a 0–100 Composite Scorecard "
        "(<code>30% 3Y Return + 25% Sharpe + 20% Alpha + 15% Inv. Expense + 10% Inv. Max DD</code>).",
        styles["Body"]
    ))
    sc_rows = [["Rank", "Scheme Name", "Sub-Cat", "3Y CAGR%", "Sharpe", "Alpha%", "TER%", "MaxDD%", "Score"]]
    for _, r in df_score.head(10).iterrows():
        sc_rows.append([
            int(r["overall_rank"]), r["scheme_name"][:30], r["sub_category"],
            f"{r['cagr_3yr_pct']:.2f}", f"{r['sharpe_ratio']:.2f}", f"{r['alpha_ann_pct']:.2f}",
            f"{r['expense_ratio_pct']:.2f}", f"{r['max_drawdown_pct']:.2f}", f"{r['composite_score']:.2f}"
        ])
    story.append(make_table(sc_rows, col_widths=[0.42*inch, 2.05*inch, 0.85*inch, 0.65*inch, 0.55*inch, 0.55*inch, 0.5*inch, 0.6*inch, 0.55*inch]))
    story.append(Spacer(1, 14))
    add_chart(story, "benchmark_chart.png", "Figure 8: 3-Year Indexed Performance of Top 5 Equity Scorecard Funds vs. NIFTY 50 & NIFTY 100.", styles)
    story.append(PageBreak())

    add_chart(story, "17_daily_return_distribution.png", "Figure 9: Daily Return Distribution Validation Across Equity and Debt Schemes.", styles)
    add_chart(story, "18_top12_sharpe_ranking.png", "Figure 10: Top 12 Mutual Fund Schemes Ranked by Annualized Sharpe Ratio (Rf = 6.5%).", styles)
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGES 13-14: ADVANCED ANALYTICS (DAY 6)
    # -------------------------------------------------------------------------
    story.append(Paragraph("7. Advanced Risk, Cohort & Concentration Analytics (Day 6)", styles["H1"]))
    story.append(Paragraph("7.1 Historical Value at Risk (95% VaR) & Expected Shortfall (CVaR)", styles["H2"]))
    var_rows = [["Scheme Name", "Sub-Category", "95% Daily VaR %", "95% Daily CVaR %", "1L Loss (INR)"]]
    for _, r in df_var.head(6).iterrows():
        var_rows.append([r["scheme_name"][:34], r["sub_category"], f"{r['var_95_daily_pct']:.3f}%", f"{r['cvar_95_daily_pct']:.3f}%", f"Rs. {r['var_95_1lakh_loss_inr']:,.0f}"])
    story.append(make_table(var_rows, col_widths=[2.5*inch, 1.1*inch, 1.1*inch, 1.1*inch, 1.0*inch]))
    story.append(Spacer(1, 12))
    add_chart(story, "rolling_sharpe_chart.png", "Figure 11: Rolling 90-Day Annualized Sharpe Ratio for 5 Key Large Cap Direct Funds.", styles)
    story.append(PageBreak())

    story.append(Paragraph("7.2 Investor Cohort, SIP Continuity & Sector HHI Concentration", styles["H2"]))
    coh_rows = [["Cohort Year", "Investors", "Transactions", "Avg SIP (INR)", "Total Volume (Cr)", "Top Fund Preference"]]
    for _, r in df_coh.iterrows():
        coh_rows.append([int(r["cohort_year"]), int(r["unique_investors"]), int(r["total_transactions"]),
                         f"Rs. {r['avg_sip_amount_inr']:,.0f}", f"Rs. {r['total_volume_crore']:.2f}", r["top_fund_preference"][:28]])
    story.append(make_table(coh_rows, col_widths=[0.85*inch, 0.8*inch, 0.9*inch, 1.05*inch, 1.1*inch, 2.1*inch]))
    story.append(Spacer(1, 10))
    at_risk = int((df_cont["continuity_status"] == "at-risk").sum())
    story.append(Paragraph(
        f"<b>SIP Continuity Audit:</b> Among {len(df_cont):,} investors with 6+ SIPs, {at_risk:,} ({at_risk/len(df_cont)*100:.1f}%) had average gaps &gt; 35 days. "
        f"<b>Sector HHI:</b> <i>Axis Bluechip Regular</i> exhibited the highest concentration (HHI = {df_hhi.iloc[0]['sector_hhi']:,.2f}), "
        f"while <i>UTI Mid Cap Regular</i> was most diversified (HHI = {df_hhi.iloc[-1]['sector_hhi']:,.2f}).",
        styles["Body"]
    ))
    add_chart(story, "19_sector_hhi_concentration.png", "Figure 12: Top 15 Equity Schemes Ranked by Sector Herfindahl-Hirschman Index (HHI).", styles)
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGES 15-16: DASHBOARD SCREENSHOTS (DAY 5)
    # -------------------------------------------------------------------------
    story.append(Paragraph("8. Executive 4-Page BI Dashboard Screenshots (Day 5)", styles["H1"]))
    story.append(Paragraph(
        "The interactive dashboard features Bluestock Fintech branding, cross-filtering slicers, hover tooltips, and click-to-drill-through from the Fund Scorecard to 3Y NAV vs. Benchmark trajectories.",
        styles["Body"]
    ))
    add_chart(story, "dashboard_page1_industry_overview.png", "Dashboard Page 1: Industry Overview (KPI Cards, AMC Trajectory & Top-10 AMC Bar).", styles, width=6.6*inch, height=3.7*inch)
    add_chart(story, "dashboard_page2_fund_performance.png", "Dashboard Page 2: Fund Performance (Risk-Return Bubble, Scorecard Table & 3Y Benchmark).", styles, width=6.6*inch, height=3.7*inch)
    story.append(PageBreak())

    add_chart(story, "dashboard_page3_investor_analytics.png", "Dashboard Page 3: Investor Analytics (State Flows, Tx Split, Age-Cohort SIP & Volume).", styles, width=6.6*inch, height=3.7*inch)
    add_chart(story, "dashboard_page4_sip_market_trends.png", "Dashboard Page 4: SIP & Market Trends (Dual-Axis SIP + NIFTY 50 & FY25 Category Heatmap).", styles, width=6.6*inch, height=3.7*inch)
    story.append(PageBreak())

    # -------------------------------------------------------------------------
    # PAGE 17: STRATEGIC RECOMMENDATIONS & LIMITATIONS
    # -------------------------------------------------------------------------
    story.append(Paragraph("9. Strategic Recommendations & Limitations", styles["H1"]))
    story.append(Paragraph("9.1 Actionable Recommendations for Bluestock Fintech", styles["H2"]))
    recs = [
        "<b>1. Promote Direct Plan Migration:</b> Highlight the 0.70%–0.90% expense ratio advantage of Direct plans inside the recommender UI to boost long-term investor net CAGR.",
        "<b>2. Deploy Automated SIP Gap Alerts:</b> Trigger WhatsApp/push reminders when an investor's SIP gap exceeds 35 days to curb churn in emerging B30 cohorts.",
        "<b>3. Target B30 Tier-2/3 Expansion:</b> B30 cities already generate 33.7% of volume with higher average ticket sizes (Rs. 1,08,719); localized vernacular onboarding can accelerate growth.",
        "<b>4. Pair High-Alpha Equity with Liquid/Gilt Anchors:</b> Combine top Scorecard equity funds (e.g., Mirae Asset Large Cap, HDFC Mid-Cap) with low-VaR Debt anchors to cap portfolio drawdown.",
        "<b>5. Monitor Sector HHI Thresholds:</b> Flag schemes with Sector HHI &gt; 2,500 (e.g., heavy IT/Banking concentration) in advisory risk disclosures."
    ]
    for r in recs:
        story.append(Paragraph(r, styles["BulletItem"]))

    story.append(Spacer(1, 12))
    story.append(Paragraph("9.2 Limitations & Future Roadmap", styles["H2"]))
    lims = [
        "<b>Modeled NAV & Synthetic Investor Flows:</b> NAV observations are anchored to selected historical source values but include modeled observations across the supplied date range; all 32,778 investor transactions are synthetic. Return rankings and behavior findings are educational examples rather than audited records.",
        "<b>Risk-Free Rate Proxy:</b> Sharpe and Sortino calculations assume a static 6.5% RBI repo rate proxy rather than time-varying T-bill yields.",
        "<b>Power BI Desktop (.pbix):</b> Due to headless execution without Power BI Desktop installed, the BI layer is delivered as 4 high-res dashboard exports, <code>Dashboard.pdf</code>, a live interactive web app (<code>dashboard/server.py</code>), and a Power BI theme/DAX kit.",
        "<b>Next Steps:</b> Schedule daily weekday 8 PM <code>mfapi.in</code> ingestion via cron/Task Scheduler and integrate Markowitz Efficient Frontier portfolio optimization."
    ]
    for l in lims:
        story.append(Paragraph(l, styles["BulletItem"]))

    # Build PDF to both reports/Final_Report.pdf and root Final_Report.pdf
    for out_path in [REPORT_DIR / "Final_Report.pdf", BASE_DIR / "Final_Report.pdf"]:
        doc = SimpleDocTemplate(
            str(out_path),
            pagesize=A4,
            leftMargin=1.5 * cm,
            rightMargin=1.5 * cm,
            topMargin=1.8 * cm,
            bottomMargin=1.8 * cm,
            title="Bluestock Fintech Mutual Fund Analytics Platform - Final Report"
        )
        doc.build(list(story), onFirstPage=header_footer, onLaterPages=header_footer)
        print(f"[+] Generated {out_path} ({out_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_report()
