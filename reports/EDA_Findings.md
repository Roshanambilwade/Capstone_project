# Bluestock Fintech — Mutual Fund Analytics Platform
## Day 3: Exploratory Data Analysis (EDA) Key Findings Summary

**Deliverables Included:**
- Interactive & Executed Notebook: `EDA_Analysis.ipynb` (`notebooks/03_eda_analysis.ipynb`)
- 16 High-Resolution Exported Charts (300 DPI PNG): `reports/charts/01_*.png` through `16_*.png`

---

### 10 Key Data-Backed Insights

1. **Sustained Multi-Year Equity NAV Growth:** Equity schemes more than doubled on average from Jan 2022 (Base 100) to May 2026 (~222.3 indexed), driven by the strong 2023 bull run while absorbing a brief late-2024 market correction (**Supporting Charts:** `reports/charts/01_nav_trend_all_schemes.png`, `reports/charts/02_flagship_nav_actual.png`).
2. **SBI Mutual Fund Market Dominance:** SBI Mutual Fund solidified its #1 market position by more than doubling its AUM from Rs. 6.05 Lakh Crore in early 2022 to **Rs. 12.50 Lakh Crore** in Dec 2025, ahead of ICICI Prudential (Rs. 10.74L Cr) and HDFC MF (Rs. 9.30L Cr) (**Supporting Chart:** `reports/charts/03_aum_growth_by_amc.png`).
3. **Historic Retail SIP Milestone:** Monthly industry SIP inflows climbed 169% over four years from Rs. 11,517 Cr (Jan 2022) to an all-time high of **Rs. 31,002 Crore in Dec 2025**, backed by 9.35 Crore active SIP accounts (**Supporting Charts:** `reports/charts/04_sip_inflow_trend.png`, `reports/charts/05_sip_yoy_and_accounts.png`).
4. **Liquid Dominance & Thematic Equity Surge in FY25 Inflows:** During FY 2024–25, **Liquid funds** drove the highest total net cash flows (Rs. 32,374–41,952 Cr/month) due to treasury allocations, while **Sectoral/Thematic (Rs. 7,397–10,030 Cr/month), Flexi Cap, and Large & Mid Cap** led equity categories (**Supporting Chart:** `reports/charts/06_category_inflows_heatmap.png`).
5. **Millennial Cohort Leads Retail Participation:** Investors aged **26–35** account for **41.1%** of all mutual fund transactions (followed by 36–45 at 24.9%), though median monthly SIP ticket sizes remain steady (~Rs. 5,020–5,420) across all age brackets (**Supporting Charts:** `reports/charts/07_investor_age_pie.png`, `reports/charts/08_sip_amount_by_age_boxplot.png`).
6. **Gender Gap & Digital Payment Dominance:** Male investors contribute **66.5%** of transactions versus **33.5%** by female investors, while UPI and Net Banking dominate digital execution channels (**Supporting Chart:** `reports/charts/09_gender_and_payment_split.png`).
7. **Broadening State-Level & Beyond-Top-30 (B30) Adoption:** Retail SIP inflows are well-distributed across states (led by **Madhya Pradesh at Rs. 2.07 Cr** and **Punjab at Rs. 2.01 Cr** in the transaction sample), and **B30 cities represent 33.7% of total volume** with a slightly higher average ticket size (Rs. 1,08,719) than T30 cities (Rs. 1,06,785) (**Supporting Charts:** `reports/charts/10_sip_by_state_hbar.png`, `reports/charts/11_city_tier_t30_b30_pie.png`).
8. **Doubling of Industry Investor Folios:** Total Indian mutual fund folios expanded by **97%**, growing from **13.26 Crore (Jan 2022) to 26.12 Crore (Dec 2025)**, with Equity schemes comprising ~70% of all folios (**Supporting Chart:** `reports/charts/12_folio_count_growth.png`).
9. **Low Pairwise Daily Return Correlations Across Sampled Schemes:** Across the 10 selected schemes, pairwise daily return correlations sit near zero (`-0.08` to `+0.04`), reflecting independent daily simulated noise in the historical NAV series alongside multi-asset category diversity (**Supporting Chart:** `reports/charts/13_nav_correlation_heatmap.png`).
10. **Banking/IT Portfolio Concentration & Direct Plan Cost Advantage:** Top equity portfolios allocate heavy weights to **Banking, IT, and Pharma** (~48% of top holdings weight), while Direct plans maintain significantly lower expense ratios (~0.66%–0.92%) than Regular plans (~1.43%–2.10%) without sacrificing risk-adjusted upside (**Supporting Charts:** `reports/charts/14_sector_allocation_donut.png`, `reports/charts/15_risk_return_scatter.png`, `reports/charts/16_expense_ratio_and_benchmarks.png`).

---

### Chart Inventory (`reports/charts/`)

| # | Filename | Visualization Type | Library |
| :---: | :--- | :--- | :--- |
| 1 | `01_nav_trend_all_schemes.png` | Multi-Line Indexed NAV Trend (40 Schemes) | Plotly + Matplotlib |
| 2 | `02_flagship_nav_actual.png` | Actual NAV Trajectory (8 Flagship Equity Funds) | Seaborn |
| 3 | `03_aum_growth_by_amc.png` | Grouped Bar Chart (AMC AUM 2022–2025) | Seaborn |
| 4 | `04_sip_inflow_trend.png` | Monthly SIP Inflow Area/Line Time-Series | Plotly + Matplotlib |
| 5 | `05_sip_yoy_and_accounts.png` | Dual-Panel YoY Growth & Active SIP Accounts | Matplotlib |
| 6 | `06_category_inflows_heatmap.png` | Monthly Category Net Inflows Heatmap (FY25) | Seaborn |
| 7 | `07_investor_age_pie.png` | Investor Age Group Pie Chart | Matplotlib |
| 8 | `08_sip_amount_by_age_boxplot.png` | SIP Ticket Size Box Plot by Age Group | Seaborn |
| 9 | `09_gender_and_payment_split.png` | Gender Donut & Payment Mode Horizontal Bar | Matplotlib + Seaborn |
| 10 | `10_sip_by_state_hbar.png` | State-Wise SIP Capital Horizontal Bar Chart | Matplotlib |
| 11 | `11_city_tier_t30_b30_pie.png` | T30 vs B30 Pie Chart & Avg Ticket Size Bar | Matplotlib + Seaborn |
| 12 | `12_folio_count_growth.png` | Multi-Line Folio Count Growth (2022–2025) | Plotly + Matplotlib |
| 13 | `13_nav_correlation_heatmap.png` | Pairwise Daily NAV Return Correlation Matrix | Seaborn |
| 14 | `14_sector_allocation_donut.png` | Equity Portfolio Sector Allocation Donut | Matplotlib |
| 15 | `15_risk_return_scatter.png` | Risk-Return Bubble Scatter Plot (Std Dev vs CAGR) | Seaborn |
| 16 | `16_expense_ratio_and_benchmarks.png` | Direct vs Regular Expense Ratio & Benchmarks | Seaborn |
