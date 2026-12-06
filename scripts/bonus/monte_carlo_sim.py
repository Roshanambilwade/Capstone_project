"""
monte_carlo_sim.py - Bonus B3: 5-Year Monte Carlo NAV Projection (1,000 GBM Paths).
Projects future NAV growth with P10/P50/P90 uncertainty bands for 5 flagship funds.
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
mpl_cache = BASE_DIR / ".matplotlib_cache"
mpl_cache.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(mpl_cache)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

DATA_DIR = BASE_DIR / "data" / "processed"
CHART_DIR = BASE_DIR / "reports" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

TRADING_DAYS = 252
YEARS = 5
N_STEPS = TRADING_DAYS * YEARS
N_SIMS = 1000
SEED = 42


def run_monte_carlo():
    rng = np.random.default_rng(SEED)
    df_nav = pd.read_csv(DATA_DIR / "02_nav_history.csv", parse_dates=["date"])
    df_fund = pd.read_csv(DATA_DIR / "01_fund_master.csv")

    target_codes = [125497, 119552, 120504, 125498, 119599]
    summary_rows = []

    sns.set_theme(style="whitegrid")
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.5))
    axes_flat = axes.flatten()

    for idx, code in enumerate(target_codes):
        sub = df_nav[df_nav["amfi_code"] == code].sort_values("date")
        name = df_fund.loc[df_fund["amfi_code"] == code, "scheme_name"].iloc[0].split(" - ")[0]
        log_ret = np.log(sub["nav"] / sub["nav"].shift(1)).dropna().values
        mu = np.mean(log_ret)
        sigma = np.std(log_ret, ddof=1)
        s0 = float(sub["nav"].iloc[-1])

        # Geometric Brownian Motion: S_t = S_0 * exp(cumsum((mu - 0.5*sigma^2) + sigma*Z))
        z = rng.standard_normal((N_STEPS, N_SIMS))
        drift = mu - 0.5 * (sigma ** 2)
        daily_log = drift + sigma * z
        paths = s0 * np.exp(np.vstack([np.zeros((1, N_SIMS)), np.cumsum(daily_log, axis=0)]))

        p10 = np.percentile(paths, 10, axis=1)
        p50 = np.percentile(paths, 50, axis=1)
        p90 = np.percentile(paths, 90, axis=1)
        years_axis = np.linspace(0, YEARS, N_STEPS + 1)

        summary_rows.append({
            "amfi_code": code,
            "scheme_name": name,
            "current_nav_inr": round(s0, 2),
            "projected_5yr_p10_inr": round(p10[-1], 2),
            "projected_5yr_p50_inr": round(p50[-1], 2),
            "projected_5yr_p90_inr": round(p90[-1], 2),
            "median_5yr_multiple": round(p50[-1] / s0, 2),
        })

        ax = axes_flat[idx]
        ax.plot(years_axis, p50, color="#0A2540", lw=2.2, label="Median (P50)")
        ax.fill_between(years_axis, p10, p90, color="#1B4F72", alpha=0.22, label="P10–P90 Band")
        ax.set_title(f"{name}\nStart: ₹{s0:,.1f} → P50: ₹{p50[-1]:,.1f}", fontsize=10.5, fontweight="bold")
        ax.set_xlabel("Years Forward")
        ax.set_ylabel("Projected NAV (₹)")
        ax.legend(loc="upper left", fontsize=8)

    axes_flat[-1].axis("off")
    axes_flat[-1].text(
        0.5, 0.5,
        f"5-Year Monte Carlo GBM\n{N_SIMS:,} Simulated Paths/Fund\n{N_STEPS:,} Trading Days\n\nShaded: 10th–90th Percentile\nLine: 50th Percentile (Median)",
        ha="center", va="center", fontsize=11, fontweight="bold", color="#0A2540",
        bbox=dict(boxstyle="round,pad=0.6", fc="#F1F5F9", ec="#CBD5E1")
    )

    fig.suptitle("Bonus B3: 5-Year Monte Carlo NAV Projections with Uncertainty Bands (1,000 Paths)",
                 fontsize=14, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bonus_b3_monte_carlo_5yr.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    df_out = pd.DataFrame(summary_rows)
    df_out.to_csv(DATA_DIR / "monte_carlo_5yr.csv", index=False)
    print("[+] Saved monte_carlo_5yr.csv and bonus_b3_monte_carlo_5yr.png")
    print(df_out.to_string(index=False))


if __name__ == "__main__":
    run_monte_carlo()
