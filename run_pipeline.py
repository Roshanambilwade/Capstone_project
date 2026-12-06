"""
run_pipeline.py - Master End-to-End Pipeline Runner for the Bluestock MF Capstone.
Executes Days 1-7 stages sequentially with clean error handling.
"""

import argparse
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def run_step(description: str, script_rel_path: str):
    """Execute a Python pipeline script and raise on non-zero exit."""
    script_path = BASE_DIR / script_rel_path
    print(f"\n{'=' * 75}")
    print(f"[PIPELINE] {description} ({script_rel_path})")
    print("=" * 75)
    result = subprocess.run([sys.executable, str(script_path)], cwd=str(BASE_DIR))
    if result.returncode != 0:
        raise RuntimeError(f"Step failed: {script_rel_path} (exit code {result.returncode})")


def main():
    """Run all ETL, analytics, dashboard, report, and presentation stages."""
    parser = argparse.ArgumentParser(description="Run Bluestock Mutual Fund Analytics Pipeline")
    parser.add_argument("--live-nav", action="store_true", help="Also fetch live NAV data from mfapi.in")
    args = parser.parse_args()

    if args.live_nav:
        run_step("Day 1 (Live API): Fetch NAVs from mfapi.in", "scripts/live_nav_fetch.py")

    steps = [
        ("Day 1: Data Ingestion & Quality Validation", "scripts/data_ingestion.py"),
        ("Day 2: Data Cleaning & SQLite Star Schema Load", "scripts/data_cleaning.py"),
        ("Day 3: Build EDA Notebook Template", "scripts/build_eda.py"),
        ("Day 3: Execute EDA Notebook & Export 16 Charts", "scripts/execute_eda.py"),
        ("Day 4: Compute Performance & Risk Metrics", "scripts/compute_metrics.py"),
        ("Day 4: Execute Performance Analytics Notebook", "scripts/build_performance_nb.py"),
        ("Day 5: Render 4 Dashboard Page PNGs & Dashboard.pdf", "scripts/render_dashboard_pages.py"),
        ("Day 6: Advanced Risk, Cohort & HHI Analytics", "scripts/advanced_analytics.py"),
        ("Day 6: Execute Advanced Analytics Notebook", "scripts/build_advanced_nb.py"),
        ("Day 7: Generate Final_Report.pdf (16 pages)", "scripts/generate_final_report.py"),
        ("Day 7: Generate reports/Presentation.pptx (12 slides)", "scripts/generate_presentation.py"),
    ]

    for desc, path in steps:
        run_step(desc, path)

    print(f"\n{'=' * 75}")
    print("[SUCCESS] Full Bluestock MF Analytics Pipeline completed without errors!")
    print("=" * 75)


if __name__ == "__main__":
    main()
