"""
recommender.py - Risk-Appetite Based Mutual Fund Recommendation Engine
Author: Bluestock Fintech Capstone Project
Day 6: Advanced Analytics + Risk Metrics
"""

import argparse
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent if "scripts" in str(Path(__file__).resolve()) else Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed"

RISK_MAPPING = {
    "low": ["Low"],
    "moderate": ["Moderate", "Moderately High"],
    "high": ["High", "Very High"],
}


def recommend_funds(risk_appetite: str, top_n: int = 3) -> pd.DataFrame:
    """
    Given investor risk appetite ('Low', 'Moderate', or 'High'),
    returns the top N funds ranked by Sharpe Ratio within matching risk grades.
    """
    key = risk_appetite.strip().lower()
    if key not in RISK_MAPPING:
        raise ValueError(f"Invalid risk appetite '{risk_appetite}'. Choose from: Low, Moderate, High.")

    allowed_grades = RISK_MAPPING[key]
    df_score = pd.read_csv(DATA_DIR / "fund_scorecard.csv")

    filtered = df_score[df_score["risk_category"].isin(allowed_grades)].copy()
    filtered = filtered.sort_values("sharpe_ratio", ascending=False).head(top_n).reset_index(drop=True)
    filtered.insert(0, "rec_rank", filtered.index + 1)

    cols = [
        "rec_rank", "amfi_code", "scheme_name", "fund_house",
        "sub_category", "plan", "risk_category", "sharpe_ratio",
        "cagr_3yr_pct", "expense_ratio_pct", "composite_score"
    ]
    return filtered[cols]


def print_recommendations(risk_appetite: str, top_n: int = 3):
    """Print ranked fund recommendations for the selected risk appetite."""
    recs = recommend_funds(risk_appetite, top_n=top_n)
    print("=" * 100)
    print(f"BLUESTOCK FUND RECOMMENDER — RISK APPETITE: {risk_appetite.upper()} (Top {top_n} by Sharpe Ratio)")
    print("=" * 100)
    print(recs.to_string(index=False))
    print()
    return recs


def main():
    """Run this module as a command-line entry point."""
    parser = argparse.ArgumentParser(description="Bluestock Mutual Fund Recommender")
    parser.add_argument("--risk", type=str, default="ALL", help="Risk appetite: Low, Moderate, High, or ALL")
    parser.add_argument("--top", type=int, default=3, help="Number of recommendations")
    args = parser.parse_args()

    if args.risk.upper() == "ALL":
        for level in ["Low", "Moderate", "High"]:
            print_recommendations(level, top_n=args.top)
    else:
        print_recommendations(args.risk, top_n=args.top)


if __name__ == "__main__":
    main()
