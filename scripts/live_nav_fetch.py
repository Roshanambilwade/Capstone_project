"""
live_nav_fetch.py - Module to fetch live mutual fund NAV data from mfapi.in API
Author: Bluestock Fintech Capstone Project
Day 1 ETL & Data Ingestion
"""

import os
import json
import requests
import pandas as pd
from pathlib import Path

# Base API endpoint for mfapi.in
BASE_API_URL = "https://api.mfapi.in/mf/{scheme_code}"

# Key schemes to fetch as specified in Day 1 requirements
SCHEMES_TO_FETCH = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip Direct",
    120503: "ICICI Prudential Bluechip Direct",
    118632: "Nippon India Large Cap Direct",
    119092: "Axis Bluechip Direct",
    120841: "Kotak Bluechip Direct"
}

def fetch_scheme_nav(scheme_code: int, scheme_name: str, output_dir: Path) -> pd.DataFrame:
    """
    Fetches historical & latest NAV data for a given AMFI scheme code from mfapi.in,
    parses the JSON response, prints summary stats, and writes to a raw CSV file.
    """
    url = BASE_API_URL.format(scheme_code=scheme_code)
    print(f"[*] Fetching NAV data for [{scheme_code}] {scheme_name} from {url}...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) BluestockMFAnalytics/1.0"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        res_json = response.json()
    except Exception as e:
        print(f"[!] Error fetching scheme {scheme_code}: {e}")
        return pd.DataFrame()
    
    meta = res_json.get("meta", {})
    raw_data = res_json.get("data", [])
    
    if not raw_data:
        print(f"[!] Warning: No NAV records returned for scheme {scheme_code}")
        return pd.DataFrame()
        
    df = pd.DataFrame(raw_data)
    # Ensure scheme code and metadata are recorded
    df["amfi_code"] = meta.get("scheme_code", scheme_code)
    df["scheme_name"] = meta.get("scheme_name", scheme_name)
    df["fund_house"] = meta.get("fund_house", "")
    df["category"] = meta.get("scheme_category", "")
    
    # Clean and order columns: amfi_code, date, nav, scheme_name, fund_house, category
    cols = ["amfi_code", "date", "nav", "scheme_name", "fund_house", "category"]
    df = df[cols]
    
    # Format clean file names
    clean_name = scheme_name.lower().replace(" ", "_").replace("-", "_")
    output_path = output_dir / f"nav_{scheme_code}_{clean_name}.csv"
    df.to_csv(output_path, index=False)
    
    latest_record = df.iloc[0]
    print(f"[+] Saved {len(df):,} records to {output_path.name}")
    print(f"    Latest NAV: Rs. {latest_record['nav']} as of {latest_record['date']}")
    print(f"    Fund House: {meta.get('fund_house')}")
    print(f"    Category:   {meta.get('scheme_category')}\n")
    
    return df

def main():
    """Run this module as a command-line entry point."""
    print("=" * 70)
    print("BLUESTOCK FINTECH - LIVE NAV INGESTION (mfapi.in)")
    print("=" * 70)
    
    # Ensure target directories exist
    base_dir = Path(__file__).resolve().parent.parent
    raw_data_dir = base_dir / "data" / "raw"
    raw_data_dir.mkdir(parents=True, exist_ok=True)
    
    results = {}
    for code, name in SCHEMES_TO_FETCH.items():
        df = fetch_scheme_nav(code, name, raw_data_dir)
        if not df.empty:
            results[code] = df
            
    print(f"[SUCCESS] Successfully fetched and stored NAV data for {len(results)} schemes in data/raw/")

if __name__ == "__main__":
    main()
