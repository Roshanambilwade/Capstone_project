"""
etl_pipeline.py - Combined ETL Pipeline Entry Point (Ingestion + Cleaning + SQLite Load).
Author: Bluestock Fintech Capstone Project
"""

from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from scripts.data_ingestion import run_data_ingestion
from scripts.data_cleaning import clean_data_and_load_db


def main():
    run_data_ingestion()
    clean_data_and_load_db()


if __name__ == "__main__":
    main()
