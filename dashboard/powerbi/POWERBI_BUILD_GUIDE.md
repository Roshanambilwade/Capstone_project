# Bluestock Fintech — Power BI Dashboard Build Guide

Since Power BI Desktop (`.pbix`) is a Windows GUI application not installed in this automated environment, this guide documents the exact steps to assemble `bluestock_mf_dashboard.pbix` using the cleaned datasets, theme, and DAX measures already generated.

---

## 1. Data Connection & Star Schema Relationships

1. Open **Power BI Desktop** (`Home` &rarr; `Get Data`).
2. Import all cleaned CSVs from `data/processed/` (or connect to `data/db/bluestock_mf.db` via SQLite ODBC):
   - `01_fund_master.csv` (`dim_fund`)
   - `dim_date.csv` (`dim_date`)
   - `02_nav_history.csv` (`fact_nav`)
   - `03_aum_by_fund_house.csv` (`fact_aum`)
   - `04_monthly_sip_inflows.csv` (`fact_sip_industry`)
   - `05_category_inflows.csv` (`fact_category_inflows`)
   - `06_industry_folio_count.csv` (`fact_industry_folios`)
   - `fund_scorecard.csv` (`fact_performance`)
   - `08_investor_transactions.csv` (`fact_transactions`)
   - `10_benchmark_indices.csv` (`fact_benchmark`)
3. In **Model View**, verify relationships:
   - `dim_fund[amfi_code]` (1) &rarr; (*) `fact_nav[amfi_code]`
   - `dim_fund[amfi_code]` (1) &rarr; (*) `fact_transactions[amfi_code]`
   - `dim_fund[amfi_code]` (1) &rarr; (1) `fact_performance[amfi_code]`
   - `dim_date[date]` (1) &rarr; (*) `fact_nav[date]`
   - `dim_date[date]` (1) &rarr; (*) `fact_transactions[transaction_date]`
   - `dim_date[date]` (1) &rarr; (*) `fact_aum[date]`
   - `dim_date[date]` (1) &rarr; (*) `fact_benchmark[date]`

---

## 2. Apply Bluestock Theme & Load DAX Measures

1. Go to `View` &rarr; `Themes` &rarr; `Browse for themes` and select `dashboard/powerbi/bluestock_theme.json`.
2. Create a `_Measures` table and paste the formulas from `dashboard/powerbi/dax_measures.dax`.

---

## 3. Page-by-Page Visual Layout

| Page | Visuals | Slicers & Interactivity |
| :--- | :--- | :--- |
| **Page 1: Industry Overview** | 4 KPI Cards (`₹81L Cr`, `₹31,002 Cr`, `26.12 Cr`, `1,908`), Line Chart (Industry AUM 2022–2025), Bar Chart (AUM by AMC) | Hover tooltips on all visuals |
| **Page 2: Fund Performance** | Risk vs Return Bubble Scatter (`std_dev_ann_pct` vs `cagr_3yr_pct`, size = `aum_crore`), Sortable Scorecard Table, NAV vs NIFTY 100 Line Chart | Slicers: `fund_house`, `category`, `plan`; Drill-through from Scorecard Table to NAV Detail |
| **Page 3: Investor Analytics** | Bar Chart (Transaction Amount by State), Donut (SIP/Lumpsum/Redemption), Bar Chart (Age Group vs Avg SIP Amount), Monthly Volume Line Chart | Slicers: `state`, `age_group`, `city_tier` |
| **Page 4: SIP & Market Trends** | Combo Bar+Line Chart (Monthly SIP Inflow + NIFTY 50, 2022–2025), Matrix Heatmap (Category Inflows by Month), Top 5 Categories Bar Chart, SIP YoY Growth KPI | Tooltips across all months & categories |

---

## 4. Export

- Save as `dashboard/bluestock_mf_dashboard.pbix`.
- Export `File` &rarr; `Export` &rarr; `Export to PDF` as `dashboard/Dashboard.pdf`.
