# Bluestock Fintech — Mutual Fund Analytics Platform

An end-to-end Data Engineering, ETL Pipeline, Quantitative Risk Analytics & Interactive BI Dashboard for the Indian Mutual Fund Industry.

**Repository:** [https://github.com/Roshanambilwade/Capstone_project](https://github.com/Roshanambilwade/Capstone_project)
**Release:** `v1.0`

---

## Project Overview
Bluestock Fintech is democratising investment analytics for retail and institutional investors in India. This platform ingests publicly available mutual fund data published by **AMFI India**, **NSE/BSE**, and **`mfapi.in`**, validates and loads it into a normalized **SQLite Star Schema (`bluestock_mf.db`)**, computes institutional-grade risk-adjusted metrics, and delivers insights through interactive Jupyter notebooks, a 4-page BI dashboard, a 16-page PDF report, and a 12-slide presentation.

### Key Highlights
- **40 Real Mutual Fund Schemes** across 10 leading AMCs (34 Equity, 6 Debt)
- **46,000 Daily NAV Records** (Jan 2022 – May 2026, 1,150 trading days) + **6 Live `mfapi.in` Feeds**
- **32,778 Investor Transactions** across 5,000 retail investors in 12 Indian states
- **11-Table SQLite Star Schema** (`dim_fund`, `dim_date` + 9 fact tables)
- **Quantitative Risk & Scoring:** 1Y/3Y CAGR, Sharpe, Sortino, OLS Alpha/Beta vs NIFTY 100, Tracking Error, Max Drawdown, 0–100 Composite Scorecard, 95% Historical VaR/CVaR, Rolling 90-Day Sharpe, Sector HHI & Risk-Appetite Recommender
- **Executive Deliverables:** `Final_Report.pdf` (16 pages), `Bluestock_MF_Presentation.pptx` (12 slides), `Dashboard.pdf` (4 pages), and live interactive web dashboard

**Data provenance:** Scheme metadata, selected NAV anchors, public AUM/SIP/folio figures, and benchmark series are drawn from the listed public sources. The supplied NAV history also contains modeled observations across the date range, and all 32,778 investor transactions are synthetic. Treat return rankings and investor behavior findings as educational examples, not audited records.

---

## Folder Structure

```
Cap_st/
├── data/
│   ├── raw/                        # 10 provided CSVs + 6 live mfapi.in NAV CSVs
│   └── processed/                  # Cleaned CSVs, dim_date, scorecard, VaR, HHI, cohorts
├── db/
│   └── bluestock_mf.db             # Local SQLite Star Schema (excluded from Git)
├── sql/
│   ├── schema.sql                  # Star Schema DDL (2 dimensions, 9 fact tables, indexes)
│   └── queries.sql                 # 10 verified analytical SQL queries
├── notebooks/
│   ├── 01_data_ingestion.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_eda_analysis.ipynb
│   ├── 04_performance_analytics.ipynb
│   └── 05_advanced_analytics.ipynb
├── scripts/                        # Modular pipeline scripts
│   ├── data_ingestion.py
│   ├── live_nav_fetch.py
│   ├── data_cleaning.py
│   ├── build_eda.py / execute_eda.py
│   ├── compute_metrics.py / build_performance_nb.py
│   ├── render_dashboard_pages.py
│   ├── advanced_analytics.py / build_advanced_nb.py
│   ├── recommender.py
│   ├── generate_final_report.py
│   └── generate_presentation.py
├── dashboard/
│   ├── index.html & server.py      # Interactive 4-page dashboard; Plotly.js is bundled locally
│   ├── page1_industry_overview.png # Exported dashboard pages 1–4
│   ├── page2_fund_performance.png
│   ├── page3_investor_analytics.png
│   ├── page4_sip_market_trends.png
│   ├── Dashboard.pdf               # Combined 4-page dashboard PDF
│   └── powerbi/                    # Power BI JSON theme, DAX measures & build guide
├── reports/
│   ├── charts/                     # 19+ high-resolution PNG charts + dashboard pages
│   ├── EDA_Findings.md
│   ├── data_quality_summary.md
│   ├── Final_Report.pdf            # 16-page executive report
│   └── Bluestock_MF_Presentation.pptx
├── run_pipeline.py                 # Master script to run the entire ETL & analytics pipeline
├── recommender.py                  # Risk-appetite fund recommender CLI/module
├── data_dictionary.md              # Full column-level schema documentation
├── requirements.txt                # Python dependencies
└── README.md
```

---

## Setup & Usage

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/Roshanambilwade/Capstone_project.git
cd Capstone_project
pip install -r requirements.txt
```

### 2. Run the Full End-to-End Pipeline
Execute all ingestion, cleaning, SQLite loading, EDA, performance modeling, dashboard rendering, advanced analytics, and report/slide generation in one command:
```bash
python run_pipeline.py
```
To also re-fetch live NAV data from `mfapi.in`:
```bash
python run_pipeline.py --live-nav
```

### 3. Run the Risk-Appetite Fund Recommender
```bash
python recommender.py --risk Moderate --top 3
```

### 4. Launch the Interactive 4-Page Web Dashboard
```bash
python dashboard/server.py
```
Open `http://127.0.0.1:8505/index.html` in your browser. It includes live slicers for fund house/category/plan (Page 2), state/age/city tier (Page 3), and year/category (Page 4), hover tooltips, and click-to-drill-through from the Fund Scorecard table to the 3-Year NAV vs. NIFTY 100 chart.

*(For Power BI Desktop users: see `dashboard/powerbi/POWERBI_BUILD_GUIDE.md` along with `bluestock_theme.json` and `dax_measures.dax`.)*

---

## Dataset Inventory (10 Provided CSVs)

| File | Rows | Description |
| :--- | :---: | :--- |
| `01_fund_master.csv` | 40 | Master catalog of 40 schemes (AMFI codes, AMC, category, TER, risk grade) |
| `02_nav_history.csv` | 46,000 | Daily NAV history (Jan 2022 – May 2026) |
| `03_aum_by_fund_house.csv` | 90 | Quarterly AUM (Rs. Crore / Lakh Crore) for top 10 AMCs (2022–2025) |
| `04_monthly_sip_inflows.csv` | 48 | Monthly industry SIP inflows, active accounts & SIP AUM |
| `05_category_inflows.csv` | 144 | Net inflows by fund category for FY 2024–25 |
| `06_industry_folio_count.csv` | 21 | Industry folio milestones (13.26 Cr to 26.12 Cr) |
| `07_scheme_performance.csv` | 40 | Trailing returns, Sharpe, Sortino, Alpha, Beta & AUM |
| `08_investor_transactions.csv` | 32,778 | Simulated SIP/Lumpsum/Redemption transactions for 5,000 investors |
| `09_portfolio_holdings.csv` | 322 | Top equity stock holdings & sector weights (Dec 2025) |
| `10_benchmark_indices.csv` | 8,050 | Daily closing levels for NIFTY 50, NIFTY 100, Midcap 150 & BSE SmallCap |

---

## Bonus Challenges (B1–B5 Implemented)

| Bonus | Description | File |
| :---: | :--- | :--- |
| **B1** | Weekday 8 PM scheduled `mfapi.in` ETL runner & cron/Task Scheduler config | `scripts/bonus/schedule_etl.py` |
| **B2** | 4-Page Streamlit web dashboard alternative (`streamlit run dashboard/streamlit_app.py`) | `dashboard/streamlit_app.py` |
| **B3** | 5-Year Monte Carlo NAV projection (1,000 GBM paths, P10–P90 bands) | `scripts/bonus/monte_carlo_sim.py` |
| **B4** | Markowitz Efficient Frontier optimization across 5 selected funds | `scripts/bonus/markowitz_optimizer.py` |
| **B5** | Automated weekly HTML performance & VaR email digest generator | `scripts/bonus/weekly_email_report.py` |

---

## Disclaimer
This project combines publicly sourced reference data with modeled NAV observations and synthetic investor transactions as described above. It is for educational and analytical purposes only and does not constitute investment advice.
