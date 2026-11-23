# Bluestock Fintech Mutual Fund Analytics Platform
## Day 1: Data Ingestion & Data Quality Assessment Report

### 1. Executive Summary
- All **10 primary CSV datasets** were systematically loaded and profiled using Pandas.
- Ingestion confirmed **40 core mutual fund schemes** spanning 10 leading Asset Management Companies (AMCs).
- Daily NAV history comprises approximately **46,000+ observations** from 2022 to 2026.
- The investor transaction dataset accounts for **32,000+ transactions** across 5,000 unique retail investors.


### AMFI Code Referential Integrity Validation:
- Fund Master Distinct Codes: **40**
- NAV History Distinct Codes: **40**
- Exact Matched Codes: **40** (100.0%)
- Unmatched / Missing Codes: **0**
- Orphan Codes in NAV: **0**
- Integrity Status: **PERFECT MATCH: 100% of AMFI codes in fund_master exist in nav_history, and no orphan codes exist.**


### 2. Dataset Profiling & Anomaly Audit
### 01_fund_master.csv (40 rows, 15 cols)
- No null values found.
- No duplicate rows.

### 02_nav_history.csv (46,000 rows, 3 cols)
- No null values found.
- No duplicate rows.

### 03_aum_by_fund_house.csv (90 rows, 5 cols)
- No null values found.
- No duplicate rows.

### 04_monthly_sip_inflows.csv (48 rows, 6 cols)
- Missing Values: yoy_growth_pct: 12 nulls
- No duplicate rows.

### 05_category_inflows.csv (144 rows, 3 cols)
- No null values found.
- No duplicate rows.

### 06_industry_folio_count.csv (21 rows, 6 cols)
- No null values found.
- No duplicate rows.

### 07_scheme_performance.csv (40 rows, 19 cols)
- No null values found.
- No duplicate rows.

### 08_investor_transactions.csv (32,778 rows, 13 cols)
- No null values found.
- No duplicate rows.

### 09_portfolio_holdings.csv (322 rows, 8 cols)
- No null values found.
- No duplicate rows.

### 10_benchmark_indices.csv (8,050 rows, 3 cols)
- No null values found.
- No duplicate rows.

### 3. Key Observations & Action Plan for Day 2 (Cleaning & Schema Design)
1. **Date Datatypes**: Date fields across `nav_history`, `investor_transactions`, `benchmark_indices`, and `aum_by_fund_house` are currently strings. In Day 2, these must be parsed to standard ISO format (`YYYY-MM-DD`).
2. **Missing NAV on Non-Trading Days**: NAV data excludes market holidays/weekends. As per project specification, missing dates will be handled using forward-fill (`ffill`).
3. **Transaction KYC and Type Normalization**: Transaction types (`SIP`, `Lumpsum`, `Redemption`) and KYC statuses (`Verified`, `Pending`) will be validated and indexed.
4. **Relational Schema**: Star schema tables (`dim_fund`, `dim_date`, `fact_nav`, `fact_transactions`, `fact_performance`) will be implemented in SQLite (`bluestock_mf.db`) with `amfi_code` foreign keys.
