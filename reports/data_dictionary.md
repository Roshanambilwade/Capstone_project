# Bluestock Fintech — Mutual Fund Analytics Platform
# Data Dictionary & Schema Documentation

**Version:** 1.0  
**Database File:** `data/db/bluestock_mf.db` (SQLite 3)
**Schema Architecture:** Star Schema (2 Dimension Tables, 9 Fact Tables)  
**Last Updated:** Day 2 Milestone  

---

## 1. Architecture & Entity-Relationship Summary

The platform uses a normalized **Star Schema** optimized for analytical queries (OLAP) and interactive dashboard reporting (Power BI / Tableau). 
- `dim_fund` acts as the primary scheme dimension.
- `dim_date` provides the temporal dimension across daily NAV, quarterly AUM, and investor transactions.
- Foreign key constraints ensure 100% referential integrity across all fact tables.

```
                  +-------------------+
                  |     dim_fund      |
                  |-------------------|
                  | PK  amfi_code     |
                  +---------+---------+
                            |
       +--------------------+--------------------+--------------------+
       |                    |                    |                    |
+------v------+      +------v------+      +------v------+      +------v------+
|  fact_nav   |      | fact_trans  |      | fact_perf   |      | fact_port   |
|-------------|      |-------------|      |-------------|      |-------------|
| FK amfi_code|      | FK amfi_code|      | FK amfi_code|      | FK amfi_code|
| FK date     |      | FK date     |      +-------------+      | FK date     |
+------+------+      +------+------+                           +------+------+
       |                    |                                         |
       +--------------------+--------------------+--------------------+
                            |
                  +---------v---------+
                  |     dim_date      |
                  |-------------------|
                  | PK  date          |
                  +-------------------+
```

---

## 2. Table Specifications

### 2.1 `dim_fund` (Fund Master Dimension)
* **Description:** Master dimension containing static metadata for 40 mutual fund schemes across 10 AMCs.
* **Granularity:** One row per mutual fund scheme.
* **Row Count:** 40 rows.

| Column Name | SQL Type | Nullable | Primary/Foreign Key | Description / Business Definition | Valid Values / Example | Source Reference |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| `amfi_code` | `INTEGER` | NO | **PK** | Unique 6-digit identifier assigned by AMFI India. | `119551`, `125497` | AMFI India / `01_fund_master.csv` |
| `fund_house` | `TEXT` | NO | - | Name of Asset Management Company (AMC). | `SBI Mutual Fund`, `HDFC Mutual Fund` | AMC filings |
| `scheme_name` | `TEXT` | NO | - | Full official AMFI scheme title including plan variant. | `HDFC Top 100 Fund - Direct Plan - Growth` | AMFI Master |
| `category` | `TEXT` | NO | - | Broad asset class classification. | `'Equity'`, `'Debt'` | SEBI Classification |
| `sub_category` | `TEXT` | NO | - | Detailed SEBI mutual fund category. | `Large Cap`, `Mid Cap`, `Small Cap`, `Liquid` | SEBI Categorization Circular |
| `plan` | `TEXT` | NO | - | Distribution channel plan option. | `'Direct'`, `'Regular'` | Fund Prospectus |
| `launch_date` | `TEXT` | YES | - | Fund inception date in ISO format (`YYYY-MM-DD`). | `2013-01-01` | AMFI Inception Data |
| `benchmark` | `TEXT` | NO | - | Official market benchmark index for performance comparison. | `NIFTY 50 TRI`, `NIFTY Midcap 150 TRI` | Scheme Information Document |
| `expense_ratio_pct` | `REAL` | NO | - | Total Expense Ratio (TER) in percentage points (0.1% - 2.5%). | `0.72`, `1.54` | Monthly AMC TER disclosure |
| `exit_load_pct` | `REAL` | NO | - | Exit load percentage charged if redeemed before specified tenure. | `0.0`, `1.0` | Scheme SID |
| `min_sip_amount` | `INTEGER` | NO | - | Minimum monthly SIP investment amount in INR. | `500`, `1000` | Fund Rules |
| `min_lumpsum_amount`| `INTEGER` | NO | - | Minimum one-time lumpsum investment amount in INR. | `1000`, `5000` | Fund Rules |
| `fund_manager` | `TEXT` | NO | - | Name of designated lead fund manager. | `R. Srinivasan`, `Chirag Setalvad` | AMC Disclosures |
| `risk_category` | `TEXT` | NO | - | SEBI Riskometer level based on portfolio volatility. | `Low`, `Moderate`, `High`, `Very High`| SEBI Riskometer Guidelines |
| `sebi_category_code`| `TEXT` | NO | - | Regulatory categorization code assigned by SEBI. | `EC01` (Large Cap), `EC03` (Small Cap) | SEBI Codebook |

---

### 2.2 `dim_date` (Date Dimension)
* **Description:** Comprehensive calendar dimension covering all days from Jan 1, 2022 to June 30, 2026.
* **Granularity:** One row per calendar day.
* **Row Count:** 1,642 rows.

| Column Name | SQL Type | Nullable | Primary/Foreign Key | Description / Business Definition | Example |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `date_id` | `INTEGER` | NO | **PK** | Integer surrogate key in `YYYYMMDD` format. | `20240101` |
| `date` | `TEXT` | NO | **Unique (FK target)** | Calendar date in ISO format (`YYYY-MM-DD`). | `2024-01-01` |
| `year` | `INTEGER` | NO | - | Calendar year (4 digits). | `2024` |
| `month` | `INTEGER` | NO | - | Month number (1 to 12). | `1` |
| `quarter` | `INTEGER` | NO | - | Calendar quarter (1 to 4). | `1` |
| `day` | `INTEGER` | NO | - | Day of month (1 to 31). | `1` |
| `day_name` | `TEXT` | NO | - | Full English day name. | `'Monday'` |
| `month_name` | `TEXT` | NO | - | Full English month name. | `'January'` |
| `is_weekday` | `INTEGER` | NO | - | Indicator flag: 1 for Monday-Friday, 0 for Saturday-Sunday. | `1`, `0` |

---

### 2.3 `fact_nav` (Daily Net Asset Value History)
* **Description:** Daily Net Asset Value (NAV) observations for all 40 schemes.
* **Granularity:** One row per scheme per business date.
* **Row Count:** 46,000 rows.

| Column Name | SQL Type | Nullable | Primary/Foreign Key | Description / Business Definition | Source Reference |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `nav_id` | `INTEGER` | NO | **PK (Auto)** | Unique surrogate identifier for NAV record. | Internal Sequence |
| `amfi_code` | `INTEGER` | NO | **FK &rarr; dim_fund** | Scheme AMFI code. | `02_nav_history.csv` |
| `date` | `TEXT` | NO | **FK &rarr; dim_date** | NAV observation date in ISO format (`YYYY-MM-DD`). | `02_nav_history.csv` |
| `nav` | `REAL` | NO | - | Net Asset Value in Indian Rupees (INR). Must be > 0. | AMFI / `mfapi.in` |
| `daily_return_pct` | `REAL` | YES | - | Daily percentage return: `(NAV_t / NAV_{t-1} - 1) * 100`. | Computed by ETL |

---

### 2.4 `fact_transactions` (Investor Transaction Records)
* **Description:** Granular transactional activity covering SIP installments, lumpsum investments, and redemptions.
* **Granularity:** One row per investor transaction.
* **Row Count:** 32,778 rows.

| Column Name | SQL Type | Nullable | Primary/Foreign Key | Description / Business Definition | Constraints / Valid Values |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `tx_id` | `TEXT` | NO | **PK** | Formatted unique transaction ID (`TX000001` - `TX032778`). | Non-null, unique |
| `investor_id` | `TEXT` | NO | - | Unique investor identifier covering 5,000 unique folios. | `INV000001` - `INV005000` |
| `amfi_code` | `INTEGER` | NO | **FK &rarr; dim_fund** | Target scheme AMFI code. | Valid `dim_fund.amfi_code` |
| `transaction_date`| `TEXT` | NO | **FK &rarr; dim_date** | Date transaction was executed (`YYYY-MM-DD`). | ISO format date |
| `transaction_type`| `TEXT` | NO | - | Type of investment transaction. | `'SIP'`, `'Lumpsum'`, `'Redemption'` |
| `amount_inr` | `INTEGER` | NO | - | Transaction value in INR. Must be > 0. | Check: `amount_inr > 0` |
| `state` | `TEXT` | NO | - | Investor's resident state across 12 major Indian states. | `Maharashtra`, `Gujarat`, `Karnataka`, etc. |
| `city` | `TEXT` | NO | - | Investor's city. | `Mumbai`, `Bengaluru`, `Pune`, etc. |
| `city_tier` | `TEXT` | NO | - | Classification per AMFI geographic criteria. | `'T30'` (Top 30), `'B30'` (Beyond 30) |
| `age_group` | `TEXT` | NO | - | Investor demographic age bracket. | `'18-25'`, `'26-35'`, `'36-45'`, `'46-55'`, `'56+'` |
| `gender` | `TEXT` | NO | - | Investor gender. | `'Male'`, `'Female'` |
| `annual_income_lakh`| `REAL`| NO | - | Self-reported annual income in Lakh INR. | `3.5` - `75.0` |
| `payment_mode` | `TEXT` | NO | - | Payment instrument used. | `'UPI'`, `'Net Banking'`, `'Mandate'`, `'Cheque'` |
| `kyc_status` | `TEXT` | NO | - | SEBI KYC compliance verification status. | `'Verified'` (92%), `'Pending'` (8%) |

---

### 2.5 `fact_performance` (Fund Performance & Risk Analytics)
* **Description:** Pre-computed and historical risk-adjusted performance metrics for each scheme.
* **Granularity:** One row per scheme.
* **Row Count:** 40 rows.

| Column Name | SQL Type | Description / Business Definition | Constraints / Bounds |
| :--- | :--- | :--- | :--- |
| `amfi_code` | `INTEGER` (PK, FK) | Unique AMFI code linking to `dim_fund`. | Primary Key |
| `scheme_name` | `TEXT` | Scheme name. | Non-null |
| `fund_house` | `TEXT` | AMC name. | Non-null |
| `category` | `TEXT` | Scheme sub-category (`Large Cap`, `Mid Cap`, etc.). | Non-null |
| `plan` | `TEXT` | Plan (`Direct` / `Regular`). | Non-null |
| `return_1yr_pct` | `REAL` | 1-year trailing absolute return percentage. | Numeric |
| `return_3yr_pct` | `REAL` | 3-year Compound Annual Growth Rate (CAGR %). | Numeric |
| `return_5yr_pct` | `REAL` | 5-year Compound Annual Growth Rate (CAGR %). | Numeric |
| `benchmark_3yr_pct`| `REAL` | Benchmark index 3-year CAGR for relative comparison. | Numeric |
| `alpha` | `REAL` | Jensen's Alpha: Excess return over CAPM benchmark. | Annualized % |
| `beta` | `REAL` | Market sensitivity relative to benchmark (1.0 = benchmark volatility). | Numeric |
| `sharpe_ratio` | `REAL` | Excess return per unit total risk: `(R_p - R_f) / StdDev(R_p)`. | Annualized (R_f = 6.5%) |
| `sortino_ratio` | `REAL` | Excess return per unit downside risk: `(R_p - R_f) / DownsideDev`.| Annualized |
| `std_dev_ann_pct`| `REAL` | Annualized standard deviation of daily returns. | Volatility % |
| `max_drawdown_pct`| `REAL` | Maximum peak-to-trough NAV loss percentage. | Negative % |
| `aum_crore` | `REAL` | Scheme-level AUM in Rs. crore. | Positive REAL |
| `expense_ratio_pct`| `REAL` | Scheme TER. | Validated: `0.1% - 2.5%` |
| `morningstar_rating`| `INTEGER` | Simulated Morningstar Star Rating. | `1` to `5` stars |
| `risk_grade` | `TEXT` | Overall qualitative risk grade. | Low / Moderate / High |

---

### 2.6 `fact_aum` (Fund House Quarterly AUM)
* **Description:** Quarterly average AUM trends for 10 leading fund houses from 2022 to 2025.
* **Granularity:** One row per fund house per quarter end.
* **Row Count:** 90 rows.

| Column Name | SQL Type | Description / Definition | Example |
| :--- | :--- | :--- | :--- |
| `aum_id` | `INTEGER` (PK) | Auto-increment primary key. | Sequence |
| `date` | `TEXT` (FK) | Quarter end date (`YYYY-MM-DD`). | `2025-12-31` |
| `fund_house` | `TEXT` | Asset Management Company name. | `SBI Mutual Fund` |
| `aum_lakh_crore` | `REAL` | Total AUM in Lakh Crore INR. | `12.50` |
| `aum_crore` | `INTEGER` | Total AUM in Crore INR (`aum_lakh_crore * 100,000`). | `1250000` |
| `num_schemes` | `INTEGER` | Total active schemes offered by AMC. | `186` |

---

### 2.7 `fact_portfolio` (Fund Portfolio Holdings)
* **Description:** Top equity stock holdings for equity mutual fund schemes as of Dec 2025.
* **Granularity:** One row per scheme per stock holding.
* **Row Count:** 322 rows.

| Column Name | SQL Type | Description / Definition | Example |
| :--- | :--- | :--- | :--- |
| `portfolio_id` | `INTEGER` (PK) | Auto-increment primary key. | Sequence |
| `amfi_code` | `INTEGER` (FK) | Foreign key to `dim_fund`. | `119551` |
| `stock_symbol` | `TEXT` | NSE ticker symbol. | `HDFCBANK`, `RELIANCE` |
| `stock_name` | `TEXT` | Company name. | `HDFC Bank Ltd.` |
| `sector` | `TEXT` | Industry sector. | `Banking`, `IT`, `Pharma` |
| `weight_pct` | `REAL` | Portfolio allocation percentage weight. | `9.45` |
| `market_value_cr` | `REAL` | Market value of holding in Rs. crore. | `1250.45` |
| `current_price_inr`| `REAL` | Stock market price per share in INR. | `1650.00` |
| `portfolio_date` | `TEXT` (FK) | Portfolio disclosure date (`YYYY-MM-DD`). | `2025-12-31` |

---

### 2.8 `fact_sip_industry` (Industry Monthly SIP Statistics)
* **Description:** Macro industry-wide SIP inflows, active folios, and AUM milestones.
* **Granularity:** One row per calendar month.
* **Row Count:** 48 rows.

| Column Name | SQL Type | Description / Definition | Units |
| :--- | :--- | :--- | :--- |
| `sip_id` | `INTEGER` (PK) | Auto-increment primary key. | Sequence |
| `month` | `TEXT` | Year-Month (`YYYY-MM`). | `2025-12` |
| `sip_inflow_crore` | `INTEGER` | Total monthly SIP gross collections. | Rs. Crore |
| `active_sip_accounts_crore` | `REAL` | Number of contributing active SIP folios. | Crore accounts |
| `new_sip_accounts_lakh` | `REAL` | Newly registered SIP accounts in the month. | Lakh accounts |
| `sip_aum_lakh_crore` | `REAL` | Cumulative SIP asset base. | Rs. Lakh Crore |
| `yoy_growth_pct` | `REAL` | Year-over-Year inflow growth rate. | % (Calculated) |

---

### 2.9 `fact_category_inflows` (Monthly Category Inflows)
* **Description:** Net flows by mutual fund asset category for FY 2024-25.
* **Granularity:** One row per month per category.
* **Row Count:** 144 rows.

| Column Name | SQL Type | Description / Definition | Example |
| :--- | :--- | :--- | :--- |
| `cat_inflow_id` | `INTEGER` (PK) | Auto-increment primary key. | Sequence |
| `month` | `TEXT` | Year-Month (`YYYY-MM`). | `2024-04` |
| `category` | `TEXT` | Investment category. | `Large Cap`, `Mid Cap`, `Small Cap` |
| `net_inflow_crore` | `REAL` | Net monthly capital inflow. | `2413.0` |

---

### 2.10 `fact_industry_folios` (Industry Folio Milestones)
* **Description:** Historical growth of investor folios across Equity, Debt, and Hybrid.
* **Granularity:** One row per reported milestone month.
* **Row Count:** 21 rows.

| Column Name | SQL Type | Description / Definition | Units |
| :--- | :--- | :--- | :--- |
| `folio_id` | `INTEGER` (PK) | Auto-increment primary key. | Sequence |
| `month` | `TEXT` | Milestone month (`YYYY-MM`). | `2025-12` |
| `total_folios_crore` | `REAL` | Total folios across Indian mutual funds. | Crore |
| `equity_folios_crore` | `REAL` | Equity fund folios. | Crore |
| `debt_folios_crore` | `REAL` | Debt fund folios. | Crore |
| `hybrid_folios_crore` | `REAL` | Hybrid fund folios. | Crore |
| `others_folios_crore` | `REAL` | ETFs, Index & Solution funds. | Crore |

---

### 2.11 `fact_benchmark` (Benchmark Indices Daily Prices)
* **Description:** Daily closing price series for market benchmark indices.
* **Granularity:** One row per index per date.
* **Row Count:** 8,050 rows.

| Column Name | SQL Type | Description / Definition | Example |
| :--- | :--- | :--- | :--- |
| `bench_id` | `INTEGER` (PK) | Auto-increment primary key. | Sequence |
| `date` | `TEXT` (FK) | Trading date (`YYYY-MM-DD`). | `2024-01-01` |
| `index_name` | `TEXT` | Market benchmark index name. | `NIFTY50`, `NIFTY100`, `BSESMALLCAP` |
| `close_value` | `REAL` | Daily closing benchmark level. | `21741.90` |

---

## 3. Data Integrity & Validation Rules Applied

1. **Date Parsing & Formatting:** All date columns across tables were converted from heterogeneous string representations to standardized ISO `YYYY-MM-DD` strings, ensuring index compatibility and SQL date comparisons.
2. **Missing NAV Handling (Forward-Fill):** Daily NAV records were grouped by `amfi_code`, sorted chronologically, and forward-filled (`ffill`) followed by backward-filled (`bfill`) to resolve holiday gaps.
3. **Transaction Categorization:** `transaction_type` values were normalized strictly into `{'SIP', 'Lumpsum', 'Redemption'}`.
4. **KYC Enum Validation:** `kyc_status` was verified against `{'Verified', 'Pending'}`.
5. **Expense Ratio Boundary Verification:** Verified that all `expense_ratio_pct` values reside strictly in the SEBI-mandated range of `[0.1%, 2.5%]`.
6. **Referential Integrity:** 100% of AMFI codes in transaction, performance, portfolio, and NAV fact tables correspond directly to valid records in `dim_fund`.
