# Bluestock Fintech — Mutual Fund Analytics Platform

An End-to-End Data Engineering, ETL Pipeline & Interactive Dashboard for the Indian Mutual Fund Industry.

---

## 📌 Project Overview
Bluestock Fintech is democratising investment analytics for retail and institutional investors in India. This platform ingests publicly available mutual fund data published by AMFI India and `mfapi.in`, processes and validates the records through an automated ETL pipeline, stores them in an analytical star schema (SQLite/PostgreSQL), and delivers performance benchmarks, risk-adjusted metrics, and demographic insights.

### 🎯 Key Highlights
* **40 Real Fund Schemes** spanning top 10 Asset Management Companies (AMCs)
* **46,000+ Daily NAV Records** anchored to real AMFI historical NAV values
* **32,000+ Simulated Investor Transactions** across 5,000 investors in 12 Indian states
* **Live NAV API Integration** with `mfapi.in`
* **Automated Data Quality Profiling & Referential Integrity Validation**

---

## 📂 Project Structure

```
Cap_st/
├── data/
│   ├── raw/                   # 10 primary CSV datasets + live fetched NAV CSVs
│   └── processed/             # Cleaned, standardized datasets (Day 2+)
├── db/                        # SQLite database files (ignored in git)
├── notebooks/                 # Jupyter exploration & analysis notebooks
│   └── 01_data_ingestion.ipynb
├── sql/                       # DDL schema definitions and analytical queries
├── dashboard/                 # Power BI / Tableau dashboard deliverables
├── reports/                   # Data quality reports and generated PDF reports
│   ├── data_quality_summary.md
│   └── data_quality_summary.txt
├── scripts/                   # Reusable ETL and analytics scripts
│   ├── data_ingestion.py
│   └── live_nav_fetch.py
├── data_ingestion.py          # Master Day 1 ingestion & data validation script
├── live_nav_fetch.py          # Day 1 live NAV ingestion from mfapi.in
├── requirements.txt           # Project dependencies
├── .gitignore                 # Standard exclusions (db files, checkpoints, cache)
└── README.md                  # Project documentation
```

---

## 🚀 Setup & Installation

### 1. Clone & Navigate to the Project
```bash
git clone <repo-url>
cd Cap_st
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Fetch Live NAV from mfapi.in
Fetches latest and historical NAV for HDFC Top 100 Direct and 5 key benchmark schemes (SBI Bluechip, ICICI Prudential Bluechip, Nippon India Large Cap, Axis Bluechip, Kotak Bluechip):
```bash
python live_nav_fetch.py
```

### 4. Run Data Ingestion & Data Quality Profiling
Loads all 10 CSV datasets, profiles shapes and datatypes, inspects anomalies, explores fund master distribution, and validates 100% referential integrity between Fund Master and NAV History:
```bash
python data_ingestion.py
```

---

## 📊 Day 1 Execution Summary

| Task | Status | Output Deliverable |
| :--- | :---: | :--- |
| **Folder Structure** | ✅ Completed | `data/raw/`, `data/processed/`, `notebooks/`, `sql/`, `dashboard/`, `reports/`, `scripts/` |
| **Dependencies** | ✅ Completed | `requirements.txt` (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `sqlalchemy`, `requests`, `scipy`, `jupyter`) |
| **CSV Ingestion (10 Datasets)** | ✅ Completed | `data_ingestion.py` — loaded & profiled all 10 files |
| **Live NAV Fetch (HDFC 125497)** | ✅ Completed | `live_nav_fetch.py` — saved `nav_125497_hdfc_top_100_direct.csv` |
| **5 Key Schemes Live NAV** | ✅ Completed | SBI (119551), ICICI (120503), Nippon (118632), Axis (119092), Kotak (120841) |
| **Fund Master Exploration** | ✅ Completed | 10 AMCs, 2 Categories, 12 Sub-categories, 5 Risk tiers analyzed |
| **AMFI Code Validation** | ✅ Completed | 100% match (40/40 schemes) between `fund_master` and `nav_history` |
| **Data Quality Report** | ✅ Completed | `reports/data_quality_summary.md` and `.txt` |

---

## 🛡️ License & Disclaimer
This project is for educational and capstone research purposes under Bluestock Fintech. Mutual Fund investments are subject to market risks. All data is sourced from publicly available AMFI India reports and `mfapi.in`.
