"""
schedule_etl.py - Bonus B1: Weekday 8 PM Scheduled Live NAV Fetch & ETL Runner.
Can be registered via Windows Task Scheduler or Linux cron (0 20 * * 1-5).
"""

import logging
from datetime import datetime
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from scripts.live_nav_fetch import main as fetch_live_nav
from scripts.data_cleaning import clean_data_and_load_db

LOG_PATH = BASE_DIR / "reports" / "etl_schedule.log"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=str(LOG_PATH),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


def run_scheduled_job():
    logging.info("Starting scheduled weekday 8 PM mfapi.in ETL job...")
    try:
        fetch_live_nav()
        clean_data_and_load_db()
        logging.info("Scheduled ETL job completed successfully.")
    except Exception as exc:
        logging.error(f"Scheduled ETL job failed: {exc}")
        raise


if __name__ == "__main__":
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Running scheduled ETL job...")
    print("Cron expression (Weekdays 8 PM): 0 20 * * 1-5 python scripts/bonus/schedule_etl.py")
    print('Windows Task Scheduler: schtasks /Create /SC WEEKLY /D MON,TUE,WED,THU,FRI /TN "Bluestock_MF_ETL" /TR "python scripts\\bonus\\schedule_etl.py" /ST 20:00')
    run_scheduled_job()
