-- =============================================================================
-- Bluestock Fintech: Mutual Fund Analytics Platform
-- Day 2: 10 Analytical SQL Queries (Tested and Verified)
-- Database: bluestock_mf.db
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Query 1: Top 5 Funds by Scheme-Level AUM
-- Business Goal: Identify the largest schemes by assets under management.
-- -----------------------------------------------------------------------------
SELECT 
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.sub_category,
    p.aum_crore,
    p.return_3yr_pct,
    p.sharpe_ratio
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- -----------------------------------------------------------------------------
-- Query 2: Monthly Average NAV for Key Benchmark Scheme (HDFC Top 100 - 125497)
-- Business Goal: Track NAV progression on a monthly aggregated basis.
-- -----------------------------------------------------------------------------
SELECT 
    d.year,
    d.month_name,
    strftime('%Y-%m', d.date) AS year_month,
    ROUND(AVG(n.nav), 2) AS avg_nav,
    ROUND(MIN(n.nav), 2) AS min_nav,
    ROUND(MAX(n.nav), 2) AS max_nav,
    COUNT(n.nav) AS trading_days
FROM fact_nav n
JOIN dim_date d ON n.date = d.date
WHERE n.amfi_code = 125497
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year DESC, d.month DESC
LIMIT 12;

-- -----------------------------------------------------------------------------
-- Query 3: Monthly SIP Inflow and Year-over-Year (YoY) Growth Trend
-- Business Goal: Measure monthly SIP traction and retail capital inflows into mutual funds.
-- -----------------------------------------------------------------------------
SELECT 
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    new_sip_accounts_lakh,
    sip_aum_lakh_crore,
    COALESCE(yoy_growth_pct, 0.0) AS yoy_growth_pct
FROM fact_sip_industry
ORDER BY month DESC
LIMIT 12;

-- -----------------------------------------------------------------------------
-- Query 4: Investor Transactions and Total Capital by State
-- Business Goal: Analyze geographic distribution of investor transactions.
-- -----------------------------------------------------------------------------
SELECT 
    state,
    COUNT(tx_id) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_amount_crore,
    ROUND(AVG(amount_inr), 2) AS avg_ticket_size_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_crore DESC;

-- -----------------------------------------------------------------------------
-- Query 5: Cost-Efficient Funds with Expense Ratio < 1.0%
-- Business Goal: Highlight competitive low-cost funds ranked by Sharpe Ratio.
-- -----------------------------------------------------------------------------
SELECT 
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.plan,
    f.expense_ratio_pct,
    p.sharpe_ratio,
    p.return_3yr_pct,
    p.alpha
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
WHERE f.expense_ratio_pct < 1.0
ORDER BY p.sharpe_ratio DESC;

-- -----------------------------------------------------------------------------
-- Query 6: Top 5 Equity Funds with Highest Sharpe Ratio (Risk-Adjusted Leaders)
-- Business Goal: Surface equity funds that offer highest excess return per unit risk.
-- -----------------------------------------------------------------------------
SELECT 
    p.amfi_code,
    p.scheme_name,
    p.fund_house,
    f.sub_category,
    p.sharpe_ratio,
    p.sortino_ratio,
    p.return_3yr_pct,
    p.std_dev_ann_pct,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
WHERE f.category = 'Equity'
ORDER BY p.sharpe_ratio DESC
LIMIT 5;

-- -----------------------------------------------------------------------------
-- Query 7: Transaction Volume and Amount Breakdown by Transaction Type
-- Business Goal: Understand retail behavior across SIP, Lumpsum, and Redemption flows.
-- -----------------------------------------------------------------------------
SELECT 
    transaction_type,
    COUNT(tx_id) AS transaction_count,
    ROUND(COUNT(tx_id) * 100.0 / (SELECT COUNT(*) FROM fact_transactions), 2) AS tx_share_pct,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_value_crore,
    ROUND(AVG(amount_inr), 2) AS avg_transaction_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_value_crore DESC;

-- -----------------------------------------------------------------------------
-- Query 8: City Tier Analysis (T30 vs B30 Demographics)
-- Business Goal: Evaluate penetration and ticket size across Top 30 vs Beyond Top 30 cities.
-- -----------------------------------------------------------------------------
SELECT 
    city_tier,
    COUNT(tx_id) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_volume_crore,
    ROUND(AVG(amount_inr), 2) AS avg_ticket_size_inr,
    ROUND(COUNT(tx_id) * 100.0 / (SELECT COUNT(*) FROM fact_transactions), 2) AS volume_pct
FROM fact_transactions
GROUP BY city_tier;

-- -----------------------------------------------------------------------------
-- Query 9: Top 5 Sectors by Total Portfolio Weight across All Schemes
-- Business Goal: Assess industry-wide equity sector exposure and concentration risk.
-- -----------------------------------------------------------------------------
SELECT 
    sector,
    COUNT(DISTINCT stock_symbol) AS distinct_stocks_held,
    ROUND(AVG(weight_pct), 2) AS avg_fund_weight_pct,
    ROUND(SUM(market_value_cr), 2) AS total_exposure_crore
FROM fact_portfolio
GROUP BY sector
ORDER BY total_exposure_crore DESC
LIMIT 5;

-- -----------------------------------------------------------------------------
-- Query 10: KYC Status Analysis and Capital Compliance
-- Business Goal: Monitor compliance health and capital distribution by KYC status.
-- -----------------------------------------------------------------------------
SELECT 
    kyc_status,
    COUNT(tx_id) AS total_transactions,
    COUNT(DISTINCT investor_id) AS distinct_investors,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_capital_crore,
    ROUND(AVG(annual_income_lakh), 2) AS avg_investor_income_lakh,
    ROUND(COUNT(tx_id) * 100.0 / (SELECT COUNT(*) FROM fact_transactions), 2) AS transaction_share_pct
FROM fact_transactions
GROUP BY kyc_status;
