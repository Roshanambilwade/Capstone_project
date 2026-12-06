"""
data_cleaning.py - End-to-End Data Cleaning, Validation, and SQLite Loading Pipeline
Author: Bluestock Fintech Capstone Project
Day 2: Data Cleaning + SQL Database Design
"""

import os
import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path
from sqlalchemy import create_engine, text

def clean_data_and_load_db():
    """Clean datasets and load the normalized SQLite schema."""
    print("=" * 80)
    print("BLUESTOCK FINTECH - DAY 2: DATA CLEANING & SQL DATABASE INGESTION")
    print("=" * 80)

    base_dir = Path(__file__).resolve().parent.parent if "scripts" in str(Path(__file__).resolve()) else Path(__file__).resolve().parent
    raw_dir = base_dir / "data" / "raw"
    processed_dir = base_dir / "data" / "processed"
    processed_dir.mkdir(parents=True, exist_ok=True)
    db_dir = base_dir / "db"
    db_dir.mkdir(parents=True, exist_ok=True)

    db_path_root = base_dir / "bluestock_mf.db"
    db_path_sub = db_dir / "bluestock_mf.db"
    schema_path = base_dir / "sql" / "schema.sql"

    # -------------------------------------------------------------------------
    # 1. Clean 01_fund_master.csv
    # -------------------------------------------------------------------------
    print("\n[1/10] Cleaning 01_fund_master.csv...")
    df_fm = pd.read_csv(raw_dir / "01_fund_master.csv")
    df_fm["amfi_code"] = df_fm["amfi_code"].astype(int)
    for col in ["fund_house", "scheme_name", "category", "sub_category", "plan", "benchmark", "fund_manager", "risk_category", "sebi_category_code"]:
        df_fm[col] = df_fm[col].astype(str).str.strip()
    df_fm["launch_date"] = pd.to_datetime(df_fm["launch_date"]).dt.strftime("%Y-%m-%d")
    df_fm["expense_ratio_pct"] = df_fm["expense_ratio_pct"].astype(float)
    df_fm["exit_load_pct"] = df_fm["exit_load_pct"].astype(float)
    df_fm["min_sip_amount"] = df_fm["min_sip_amount"].astype(int)
    df_fm["min_lumpsum_amount"] = df_fm["min_lumpsum_amount"].astype(int)
    df_fm = df_fm.drop_duplicates(subset=["amfi_code"])
    df_fm.to_csv(processed_dir / "01_fund_master.csv", index=False)
    print(f"  -> Cleaned 01_fund_master.csv: {len(df_fm)} rows")

    # -------------------------------------------------------------------------
    # 2. Clean 02_nav_history.csv
    # -------------------------------------------------------------------------
    print("\n[2/10] Cleaning 02_nav_history.csv (clean_nav.csv)...")
    df_nav = pd.read_csv(raw_dir / "02_nav_history.csv")
    df_nav["amfi_code"] = df_nav["amfi_code"].astype(int)
    df_nav["date"] = pd.to_datetime(df_nav["date"]).dt.strftime("%Y-%m-%d")
    df_nav["nav"] = df_nav["nav"].astype(float)
    
    # Remove duplicates & validate NAV > 0
    df_nav = df_nav.drop_duplicates(subset=["amfi_code", "date"])
    df_nav = df_nav[df_nav["nav"] > 0]
    
    # Sort by amfi_code and date
    df_nav = df_nav.sort_values(by=["amfi_code", "date"]).reset_index(drop=True)
    
    # Forward-fill any missing NAV values per fund
    df_nav["nav"] = df_nav.groupby("amfi_code")["nav"].ffill().bfill()
    
    # Calculate daily_return_pct
    df_nav["daily_return_pct"] = df_nav.groupby("amfi_code")["nav"].pct_change() * 100.0
    df_nav["daily_return_pct"] = df_nav["daily_return_pct"].fillna(0.0).round(4)
    
    df_nav.to_csv(processed_dir / "02_nav_history.csv", index=False)
    df_nav.to_csv(processed_dir / "clean_nav.csv", index=False)
    print(f"  -> Cleaned 02_nav_history.csv: {len(df_nav):,} rows (NAV range: Rs.{df_nav['nav'].min():.2f} - Rs.{df_nav['nav'].max():.2f})")

    # -------------------------------------------------------------------------
    # 3. Clean 03_aum_by_fund_house.csv
    # -------------------------------------------------------------------------
    print("\n[3/10] Cleaning 03_aum_by_fund_house.csv...")
    df_aum = pd.read_csv(raw_dir / "03_aum_by_fund_house.csv")
    df_aum["date"] = pd.to_datetime(df_aum["date"]).dt.strftime("%Y-%m-%d")
    df_aum["fund_house"] = df_aum["fund_house"].astype(str).str.strip()
    df_aum["aum_lakh_crore"] = df_aum["aum_lakh_crore"].astype(float)
    df_aum["aum_crore"] = df_aum["aum_crore"].astype(int)
    df_aum["num_schemes"] = df_aum["num_schemes"].astype(int)
    df_aum = df_aum.drop_duplicates(subset=["date", "fund_house"]).sort_values(by=["date", "fund_house"])
    df_aum.to_csv(processed_dir / "03_aum_by_fund_house.csv", index=False)
    print(f"  -> Cleaned 03_aum_by_fund_house.csv: {len(df_aum)} rows")

    # -------------------------------------------------------------------------
    # 4. Clean 04_monthly_sip_inflows.csv
    # -------------------------------------------------------------------------
    print("\n[4/10] Cleaning 04_monthly_sip_inflows.csv...")
    df_sip = pd.read_csv(raw_dir / "04_monthly_sip_inflows.csv")
    df_sip["month"] = pd.to_datetime(df_sip["month"]).dt.strftime("%Y-%m")
    df_sip["sip_inflow_crore"] = df_sip["sip_inflow_crore"].astype(int)
    df_sip["active_sip_accounts_crore"] = df_sip["active_sip_accounts_crore"].astype(float)
    df_sip["new_sip_accounts_lakh"] = df_sip["new_sip_accounts_lakh"].astype(float)
    df_sip["sip_aum_lakh_crore"] = df_sip["sip_aum_lakh_crore"].astype(float)
    
    # Compute / verify yoy_growth_pct using 12-month lag
    df_sip = df_sip.sort_values(by="month").reset_index(drop=True)
    df_sip["yoy_growth_pct"] = ((df_sip["sip_inflow_crore"] - df_sip["sip_inflow_crore"].shift(12)) / df_sip["sip_inflow_crore"].shift(12) * 100.0).round(2)
    df_sip.to_csv(processed_dir / "04_monthly_sip_inflows.csv", index=False)
    print(f"  -> Cleaned 04_monthly_sip_inflows.csv: {len(df_sip)} rows")

    # -------------------------------------------------------------------------
    # 5. Clean 05_category_inflows.csv
    # -------------------------------------------------------------------------
    print("\n[5/10] Cleaning 05_category_inflows.csv...")
    df_cat = pd.read_csv(raw_dir / "05_category_inflows.csv")
    df_cat["month"] = pd.to_datetime(df_cat["month"]).dt.strftime("%Y-%m")
    df_cat["category"] = df_cat["category"].astype(str).str.strip()
    df_cat["net_inflow_crore"] = df_cat["net_inflow_crore"].astype(float)
    df_cat = df_cat.drop_duplicates(subset=["month", "category"]).sort_values(by=["month", "category"])
    df_cat.to_csv(processed_dir / "05_category_inflows.csv", index=False)
    print(f"  -> Cleaned 05_category_inflows.csv: {len(df_cat)} rows")

    # -------------------------------------------------------------------------
    # 6. Clean 06_industry_folio_count.csv
    # -------------------------------------------------------------------------
    print("\n[6/10] Cleaning 06_industry_folio_count.csv...")
    df_fol = pd.read_csv(raw_dir / "06_industry_folio_count.csv")
    df_fol["month"] = pd.to_datetime(df_fol["month"]).dt.strftime("%Y-%m")
    for c in ["total_folios_crore", "equity_folios_crore", "debt_folios_crore", "hybrid_folios_crore", "others_folios_crore"]:
        df_fol[c] = df_fol[c].astype(float)
    df_fol = df_fol.drop_duplicates(subset=["month"]).sort_values(by="month")
    df_fol.to_csv(processed_dir / "06_industry_folio_count.csv", index=False)
    print(f"  -> Cleaned 06_industry_folio_count.csv: {len(df_fol)} rows")

    # -------------------------------------------------------------------------
    # 7. Clean 07_scheme_performance.csv
    # -------------------------------------------------------------------------
    print("\n[7/10] Cleaning 07_scheme_performance.csv (clean_performance.csv)...")
    df_perf = pd.read_csv(raw_dir / "07_scheme_performance.csv")
    df_perf["amfi_code"] = df_perf["amfi_code"].astype(int)
    for col in ["scheme_name", "fund_house", "category", "plan", "risk_grade"]:
        df_perf[col] = df_perf[col].astype(str).str.strip()
    
    numeric_cols = [
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "aum_crore", "expense_ratio_pct"
    ]
    for nc in numeric_cols:
        df_perf[nc] = pd.to_numeric(df_perf[nc], errors="coerce")
    df_perf["morningstar_rating"] = df_perf["morningstar_rating"].astype(int)
    
    # Validation checks
    assert (df_perf["expense_ratio_pct"] >= 0.1).all() and (df_perf["expense_ratio_pct"] <= 2.5).all(), "Expense ratio out of bounds!"
    assert (df_perf["morningstar_rating"] >= 1).all() and (df_perf["morningstar_rating"] <= 5).all(), "Invalid star rating!"
    
    # Flag negative Sharpe ratios if any
    df_perf["negative_sharpe_flag"] = df_perf["sharpe_ratio"] < 0
    print(f"  -> Negative Sharpe schemes count: {df_perf['negative_sharpe_flag'].sum()}")
    
    df_perf.to_csv(processed_dir / "07_scheme_performance.csv", index=False)
    df_perf.to_csv(processed_dir / "clean_performance.csv", index=False)
    print(f"  -> Cleaned 07_scheme_performance.csv: {len(df_perf)} schemes validated")

    # -------------------------------------------------------------------------
    # 8. Clean 08_investor_transactions.csv
    # -------------------------------------------------------------------------
    print("\n[8/10] Cleaning 08_investor_transactions.csv (clean_transactions.csv)...")
    df_tx = pd.read_csv(raw_dir / "08_investor_transactions.csv")
    df_tx["investor_id"] = df_tx["investor_id"].astype(str).str.strip()
    df_tx["transaction_date"] = pd.to_datetime(df_tx["transaction_date"]).dt.strftime("%Y-%m-%d")
    df_tx["amfi_code"] = df_tx["amfi_code"].astype(int)
    
    # Standardise transaction_type
    tx_map = {"sip": "SIP", "SIP": "SIP", "Sip": "SIP", "lumpsum": "Lumpsum", "Lumpsum": "Lumpsum", "redemption": "Redemption", "Redemption": "Redemption"}
    df_tx["transaction_type"] = df_tx["transaction_type"].astype(str).str.strip().map(lambda x: tx_map.get(x, x))
    assert set(df_tx["transaction_type"].unique()).issubset({"SIP", "Lumpsum", "Redemption"}), "Invalid transaction types detected!"
    
    # Validate amount > 0
    df_tx["amount_inr"] = df_tx["amount_inr"].astype(int)
    df_tx = df_tx[df_tx["amount_inr"] > 0]
    
    # Validate KYC status
    kyc_map = {"verified": "Verified", "Verified": "Verified", "pending": "Pending", "Pending": "Pending"}
    df_tx["kyc_status"] = df_tx["kyc_status"].astype(str).str.strip().map(lambda x: kyc_map.get(x, x))
    assert set(df_tx["kyc_status"].unique()).issubset({"Verified", "Pending"}), "Invalid KYC status detected!"
    
    # Validate Demographics
    df_tx["city_tier"] = df_tx["city_tier"].astype(str).str.strip().str.upper()
    df_tx["gender"] = df_tx["gender"].astype(str).str.strip().str.title()
    df_tx["annual_income_lakh"] = df_tx["annual_income_lakh"].astype(float)
    
    # Generate unique tx_id if not present
    if "tx_id" not in df_tx.columns:
        df_tx.insert(0, "tx_id", [f"TX{i+1:06d}" for i in range(len(df_tx))])
        
    df_tx.to_csv(processed_dir / "08_investor_transactions.csv", index=False)
    df_tx.to_csv(processed_dir / "clean_transactions.csv", index=False)
    print(f"  -> Cleaned 08_investor_transactions.csv: {len(df_tx):,} transactions (KYC Verified: {(df_tx['kyc_status'] == 'Verified').mean()*100:.1f}%)")

    # -------------------------------------------------------------------------
    # 9. Clean 09_portfolio_holdings.csv
    # -------------------------------------------------------------------------
    print("\n[9/10] Cleaning 09_portfolio_holdings.csv...")
    df_port = pd.read_csv(raw_dir / "09_portfolio_holdings.csv")
    df_port["amfi_code"] = df_port["amfi_code"].astype(int)
    df_port["stock_symbol"] = df_port["stock_symbol"].astype(str).str.strip()
    df_port["stock_name"] = df_port["stock_name"].astype(str).str.strip()
    df_port["sector"] = df_port["sector"].astype(str).str.strip()
    df_port["weight_pct"] = df_port["weight_pct"].astype(float)
    df_port["market_value_cr"] = df_port["market_value_cr"].astype(float)
    df_port["current_price_inr"] = df_port["current_price_inr"].astype(float)
    df_port["portfolio_date"] = pd.to_datetime(df_port["portfolio_date"]).dt.strftime("%Y-%m-%d")
    df_port = df_port.drop_duplicates(subset=["amfi_code", "stock_symbol", "portfolio_date"])
    df_port.to_csv(processed_dir / "09_portfolio_holdings.csv", index=False)
    print(f"  -> Cleaned 09_portfolio_holdings.csv: {len(df_port)} stock holdings")

    # -------------------------------------------------------------------------
    # 10. Clean 10_benchmark_indices.csv
    # -------------------------------------------------------------------------
    print("\n[10/10] Cleaning 10_benchmark_indices.csv...")
    df_bench = pd.read_csv(raw_dir / "10_benchmark_indices.csv")
    df_bench["date"] = pd.to_datetime(df_bench["date"]).dt.strftime("%Y-%m-%d")
    df_bench["index_name"] = df_bench["index_name"].astype(str).str.strip()
    df_bench["close_value"] = df_bench["close_value"].astype(float)
    df_bench = df_bench.drop_duplicates(subset=["date", "index_name"]).sort_values(by=["date", "index_name"])
    df_bench.to_csv(processed_dir / "10_benchmark_indices.csv", index=False)
    print(f"  -> Cleaned 10_benchmark_indices.csv: {len(df_bench):,} index records")

    # -------------------------------------------------------------------------
    # 11. Generate dim_date (Date Dimension Table)
    # -------------------------------------------------------------------------
    print("\nGenerating dim_date dimension table...")
    date_range = pd.date_range(start="2022-01-01", end="2026-06-30", freq="D")
    df_date = pd.DataFrame({"date": date_range})
    df_date["date_id"] = df_date["date"].dt.strftime("%Y%m%d").astype(int)
    df_date["year"] = df_date["date"].dt.year
    df_date["month"] = df_date["date"].dt.month
    df_date["quarter"] = df_date["date"].dt.quarter
    df_date["day"] = df_date["date"].dt.day
    df_date["day_name"] = df_date["date"].dt.day_name()
    df_date["month_name"] = df_date["date"].dt.month_name()
    df_date["is_weekday"] = df_date["date"].dt.day_of_week.apply(lambda x: 1 if x < 5 else 0)
    df_date["date"] = df_date["date"].dt.strftime("%Y-%m-%d")
    cols_order = ["date_id", "date", "year", "month", "quarter", "day", "day_name", "month_name", "is_weekday"]
    df_date = df_date[cols_order]
    df_date.to_csv(processed_dir / "dim_date.csv", index=False)
    print(f"  -> Generated dim_date: {len(df_date):,} dates from {df_date['date'].min()} to {df_date['date'].max()}")

    # -------------------------------------------------------------------------
    # 12. Create SQLite Database & Apply Schema
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("INITIALIZING SQLITE STAR SCHEMA DATABASE")
    print("=" * 80)

    # Read DDL from schema_path
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    for target_db in [db_path_root, db_path_sub]:
        if target_db.exists():
            target_db.unlink()
        print(f"Creating database at: {target_db}")
        conn = sqlite3.connect(str(target_db))
        conn.executescript(schema_sql)
        conn.commit()
        conn.close()

    engine = create_engine(f"sqlite:///{db_path_root}")

    # -------------------------------------------------------------------------
    # 13. Ingest DataFrames into SQLite Tables via SQLAlchemy
    # -------------------------------------------------------------------------
    print("\nLoading cleaned DataFrames into SQLite tables...")
    
    # 1. dim_fund
    df_fm.to_sql("dim_fund", engine, if_exists="append", index=False)
    print(f"  [+] Loaded dim_fund: {len(df_fm)} rows")

    # 2. dim_date
    df_date.to_sql("dim_date", engine, if_exists="append", index=False)
    print(f"  [+] Loaded dim_date: {len(df_date)} rows")

    # 3. fact_nav
    cols_nav = ["amfi_code", "date", "nav", "daily_return_pct"]
    df_nav[cols_nav].to_sql("fact_nav", engine, if_exists="append", index=False, chunksize=5000)
    print(f"  [+] Loaded fact_nav: {len(df_nav):,} rows")

    # 4. fact_transactions
    cols_tx = [
        "tx_id", "investor_id", "amfi_code", "transaction_date", "transaction_type",
        "amount_inr", "state", "city", "city_tier", "age_group", "gender",
        "annual_income_lakh", "payment_mode", "kyc_status"
    ]
    df_tx[cols_tx].to_sql("fact_transactions", engine, if_exists="append", index=False, chunksize=5000)
    print(f"  [+] Loaded fact_transactions: {len(df_tx):,} rows")

    # 5. fact_performance
    cols_perf = [
        "amfi_code", "scheme_name", "fund_house", "category", "plan",
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "aum_crore", "expense_ratio_pct", "morningstar_rating", "risk_grade"
    ]
    df_perf[cols_perf].to_sql("fact_performance", engine, if_exists="append", index=False)
    print(f"  [+] Loaded fact_performance: {len(df_perf)} rows")

    # 6. fact_aum
    cols_aum = ["date", "fund_house", "aum_lakh_crore", "aum_crore", "num_schemes"]
    df_aum[cols_aum].to_sql("fact_aum", engine, if_exists="append", index=False)
    print(f"  [+] Loaded fact_aum: {len(df_aum)} rows")

    # 7. fact_portfolio
    cols_port = ["amfi_code", "stock_symbol", "stock_name", "sector", "weight_pct", "market_value_cr", "current_price_inr", "portfolio_date"]
    df_port[cols_port].to_sql("fact_portfolio", engine, if_exists="append", index=False)
    print(f"  [+] Loaded fact_portfolio: {len(df_port)} rows")

    # 8. fact_sip_industry
    cols_sip = ["month", "sip_inflow_crore", "active_sip_accounts_crore", "new_sip_accounts_lakh", "sip_aum_lakh_crore", "yoy_growth_pct"]
    df_sip[cols_sip].to_sql("fact_sip_industry", engine, if_exists="append", index=False)
    print(f"  [+] Loaded fact_sip_industry: {len(df_sip)} rows")

    # 9. fact_category_inflows
    cols_catinf = ["month", "category", "net_inflow_crore"]
    df_cat[cols_catinf].to_sql("fact_category_inflows", engine, if_exists="append", index=False)
    print(f"  [+] Loaded fact_category_inflows: {len(df_cat)} rows")

    # 10. fact_industry_folios
    cols_fol = ["month", "total_folios_crore", "equity_folios_crore", "debt_folios_crore", "hybrid_folios_crore", "others_folios_crore"]
    df_fol[cols_fol].to_sql("fact_industry_folios", engine, if_exists="append", index=False)
    print(f"  [+] Loaded fact_industry_folios: {len(df_fol)} rows")

    # 11. fact_benchmark
    cols_bench = ["date", "index_name", "close_value"]
    df_bench[cols_bench].to_sql("fact_benchmark", engine, if_exists="append", index=False, chunksize=5000)
    print(f"  [+] Loaded fact_benchmark: {len(df_bench):,} rows")

    # Copy database file to db/bluestock_mf.db as well
    import shutil
    shutil.copy2(db_path_root, db_path_sub)

    # -------------------------------------------------------------------------
    # 14. Verification of SQLite Table Counts vs Cleaned CSVs
    # -------------------------------------------------------------------------
    print("\n" + "=" * 80)
    print("ROW COUNT RECONCILIATION: SOURCE CSVS VS SQLITE DATABASE")
    print("=" * 80)
    
    tables_to_verify = [
        ("dim_fund", len(df_fm)),
        ("dim_date", len(df_date)),
        ("fact_nav", len(df_nav)),
        ("fact_transactions", len(df_tx)),
        ("fact_performance", len(df_perf)),
        ("fact_aum", len(df_aum)),
        ("fact_portfolio", len(df_port)),
        ("fact_sip_industry", len(df_sip)),
        ("fact_category_inflows", len(df_cat)),
        ("fact_industry_folios", len(df_fol)),
        ("fact_benchmark", len(df_bench))
    ]

    with engine.connect() as conn:
        print(f"{'Table Name':<25} | {'CSV Rows':>10} | {'DB Rows':>10} | {'Status':<10}")
        print("-" * 65)
        all_passed = True
        for tbl, expected in tables_to_verify:
            res = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
            status = "MATCH" if res == expected else "MISMATCH"
            if res != expected:
                all_passed = False
            print(f"{tbl:<25} | {expected:>10,} | {res:>10,} | {status:<10}")

    if all_passed:
        print("\n[SUCCESS] All table row counts match source CSVs with 100% integrity!")
    else:
        print("\n[!] WARNING: Row count mismatch detected in one or more tables.")

if __name__ == "__main__":
    clean_data_and_load_db()
