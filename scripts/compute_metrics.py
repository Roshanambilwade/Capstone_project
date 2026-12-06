"""
compute_metrics.py - Day 4: Fund Performance Analytics, Risk Metrics & Composite Scorecard
Author: Bluestock Fintech Capstone Project
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
mpl_cache = BASE_DIR / ".matplotlib_cache"
mpl_cache.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(mpl_cache)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns

DATA_DIR = BASE_DIR / "data" / "processed"
CHART_DIR = BASE_DIR / "reports" / "charts"
CHART_DIR.mkdir(parents=True, exist_ok=True)

RISK_FREE_ANNUAL = 0.065  # 6.5% RBI repo rate proxy
TRADING_DAYS_PER_YEAR = 252


def compute_all_metrics():
    """Calculate return, benchmark, and risk metrics for each scheme."""
    print("=" * 80)
    print("BLUESTOCK FINTECH - DAY 4: FUND PERFORMANCE & RISK ANALYTICS")
    print("=" * 80)

    df_fund = pd.read_csv(DATA_DIR / "01_fund_master.csv")
    df_nav = pd.read_csv(DATA_DIR / "02_nav_history.csv", parse_dates=["date"])
    df_perf_src = pd.read_csv(DATA_DIR / "07_scheme_performance.csv")
    df_bench = pd.read_csv(DATA_DIR / "10_benchmark_indices.csv", parse_dates=["date"])

    # -------------------------------------------------------------------------
    # 1. Daily Returns & Annualized Returns
    # -------------------------------------------------------------------------
    print("\n[1/8] Computing daily returns for all 40 schemes...")
    df_nav = df_nav.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    df_nav["daily_return"] = df_nav.groupby("amfi_code")["nav"].pct_change()
    df_ret = df_nav.dropna(subset=["daily_return"]).copy()

    ret_summary = df_ret.groupby("amfi_code").agg(
        trading_days=("daily_return", "count"),
        mean_daily_return=("daily_return", "mean"),
        std_daily_return=("daily_return", "std"),
        min_daily_return=("daily_return", "min"),
        max_daily_return=("daily_return", "max"),
        annualised_return_pct=("daily_return", lambda r: ((1.0 + r).prod() ** (TRADING_DAYS_PER_YEAR / len(r)) - 1.0) * 100.0),
        annualised_vol_pct=("daily_return", lambda r: r.std() * np.sqrt(TRADING_DAYS_PER_YEAR) * 100.0),
    ).reset_index()

    ret_summary = df_fund[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan"]].merge(ret_summary, on="amfi_code")
    ret_summary.to_csv(DATA_DIR / "returns_computed.csv", index=False)
    print(f"  -> Saved returns_computed.csv ({len(ret_summary)} schemes)")
    print(f"  -> Daily return range across all observations: [{df_ret['daily_return'].min()*100:.2f}%, {df_ret['daily_return'].max()*100:.2f}%]")

    # -------------------------------------------------------------------------
    # 2. CAGR for 1yr, 3yr, and Full/5yr Span
    # -------------------------------------------------------------------------
    print("\n[2/8] Computing 1Y, 3Y, and Full-Span (~4.56Y) CAGR using trading days...")
    cagr_rows = []
    for code, grp in df_nav.groupby("amfi_code"):
        grp = grp.sort_values("date").reset_index(drop=True)
        nav_end = grp["nav"].iloc[-1]
        n_total = len(grp)

        # 1yr = last 252 trading days
        idx_1y = max(0, n_total - 252)
        cagr_1y = ((nav_end / grp["nav"].iloc[idx_1y]) ** (TRADING_DAYS_PER_YEAR / (n_total - 1 - idx_1y)) - 1.0) * 100.0

        # 3yr = last 756 trading days
        idx_3y = max(0, n_total - 756)
        cagr_3y = ((nav_end / grp["nav"].iloc[idx_3y]) ** (TRADING_DAYS_PER_YEAR / (n_total - 1 - idx_3y)) - 1.0) * 100.0

        # 5yr / full available span (~4.56 yrs = 1150 trading days)
        n_years_full = (n_total - 1) / TRADING_DAYS_PER_YEAR
        cagr_full = ((nav_end / grp["nav"].iloc[0]) ** (1.0 / n_years_full) - 1.0) * 100.0

        cagr_rows.append({
            "amfi_code": code,
            "cagr_1yr_pct": round(cagr_1y, 2),
            "cagr_3yr_pct": round(cagr_3y, 2),
            "cagr_full_span_pct": round(cagr_full, 2),
            "full_span_years": round(n_years_full, 2),
        })

    df_cagr = df_fund[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan"]].merge(
        pd.DataFrame(cagr_rows), on="amfi_code"
    )
    df_cagr.to_csv(DATA_DIR / "cagr_report.csv", index=False)
    print(f"  -> Saved cagr_report.csv ({len(df_cagr)} schemes)")

    # -------------------------------------------------------------------------
    # 3 & 4. Sharpe Ratio & Sortino Ratio (Rf = 6.5% RBI Repo Proxy)
    # -------------------------------------------------------------------------
    print("\n[3/8 & 4/8] Computing Sharpe Ratio and Sortino Ratio (Rf = 6.5%)...")
    rf_daily = RISK_FREE_ANNUAL / TRADING_DAYS_PER_YEAR

    risk_rows = []
    for code, grp in df_ret.groupby("amfi_code"):
        r = grp["daily_return"].values
        excess_mean = np.mean(r) - rf_daily
        std_all = np.std(r, ddof=1)
        sharpe = (excess_mean / std_all) * np.sqrt(TRADING_DAYS_PER_YEAR) if std_all > 0 else np.nan

        neg_r = r[r < 0]
        downside_std = np.std(neg_r, ddof=1) if len(neg_r) > 1 else np.nan
        sortino = (excess_mean / downside_std) * np.sqrt(TRADING_DAYS_PER_YEAR) if downside_std and downside_std > 0 else np.nan

        risk_rows.append({
            "amfi_code": code,
            "sharpe_ratio": round(sharpe, 4),
            "sortino_ratio": round(sortino, 4),
            "downside_vol_ann_pct": round(downside_std * np.sqrt(TRADING_DAYS_PER_YEAR) * 100.0, 2) if downside_std else np.nan,
            "negative_return_days": int(len(neg_r)),
        })

    df_risk = df_fund[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan"]].merge(
        pd.DataFrame(risk_rows), on="amfi_code"
    )
    df_sharpe = df_risk.sort_values("sharpe_ratio", ascending=False).reset_index(drop=True)
    df_sharpe["sharpe_rank"] = df_sharpe.index + 1
    df_sharpe.to_csv(DATA_DIR / "sharpe_values.csv", index=False)

    df_sortino = df_risk.sort_values("sortino_ratio", ascending=False).reset_index(drop=True)
    df_sortino["sortino_rank"] = df_sortino.index + 1
    df_sortino.to_csv(DATA_DIR / "sortino_values.csv", index=False)
    print(f"  -> Saved sharpe_values.csv and sortino_values.csv")

    # -------------------------------------------------------------------------
    # 5. Alpha & Beta vs NIFTY100 (OLS Regression) + Tracking Error
    # -------------------------------------------------------------------------
    print("\n[5/8] Computing Alpha, Beta, and Tracking Error vs NIFTY100 (OLS)...")
    n100 = df_bench[df_bench["index_name"] == "NIFTY100"].sort_values("date").copy()
    n100["bench_ret"] = n100["close_value"].pct_change()
    n100 = n100.dropna(subset=["bench_ret"])[["date", "bench_ret"]]

    ab_rows = []
    for code, grp in df_ret.groupby("amfi_code"):
        merged = grp.merge(n100, on="date", how="inner")
        res = stats.linregress(merged["bench_ret"].values, merged["daily_return"].values)
        alpha_ann = res.intercept * TRADING_DAYS_PER_YEAR * 100.0  # annualized %
        beta = res.slope
        diff = merged["daily_return"].values - merged["bench_ret"].values
        tracking_error = np.std(diff, ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR) * 100.0  # annualized %
        active_return_ann = np.mean(diff) * TRADING_DAYS_PER_YEAR * 100.0
        info_ratio = active_return_ann / tracking_error if tracking_error > 0 else np.nan

        ab_rows.append({
            "amfi_code": code,
            "alpha_ann_pct": round(alpha_ann, 2),
            "beta": round(beta, 4),
            "r_squared": round(res.rvalue ** 2, 4),
            "p_value": round(res.pvalue, 6),
            "tracking_error_pct": round(tracking_error, 2),
            "information_ratio": round(info_ratio, 4),
            "observations": len(merged),
        })

    df_ab = df_fund[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan"]].merge(
        pd.DataFrame(ab_rows), on="amfi_code"
    ).sort_values("alpha_ann_pct", ascending=False).reset_index(drop=True)

    df_ab.to_csv(DATA_DIR / "alpha_beta.csv", index=False)
    df_ab.to_csv(BASE_DIR / "alpha_beta.csv", index=False)
    print(f"  -> Saved alpha_beta.csv (root & data/processed/)")

    # -------------------------------------------------------------------------
    # 6. Maximum Drawdown & Worst Drawdown Date Range
    # -------------------------------------------------------------------------
    print("\n[6/8] Computing Maximum Drawdown and worst peak-to-trough date range...")
    dd_rows = []
    for code, grp in df_nav.groupby("amfi_code"):
        grp = grp.sort_values("date").reset_index(drop=True)
        grp["running_max"] = grp["nav"].cummax()
        grp["drawdown"] = grp["nav"] / grp["running_max"] - 1.0

        trough_idx = grp["drawdown"].idxmin()
        max_dd = grp.loc[trough_idx, "drawdown"]
        trough_date = grp.loc[trough_idx, "date"]
        peak_val = grp.loc[trough_idx, "running_max"]
        peak_idx = grp.loc[:trough_idx][grp.loc[:trough_idx, "nav"] == peak_val].index[0]
        peak_date = grp.loc[peak_idx, "date"]

        # Recovery date (first date after trough where nav >= peak_val)
        after = grp.loc[trough_idx + 1:]
        rec = after[after["nav"] >= peak_val]
        recovery_date = rec["date"].iloc[0].strftime("%Y-%m-%d") if not rec.empty else "Not Recovered"

        dd_rows.append({
            "amfi_code": code,
            "max_drawdown_pct": round(max_dd * 100.0, 2),
            "peak_date": peak_date.strftime("%Y-%m-%d"),
            "trough_date": trough_date.strftime("%Y-%m-%d"),
            "recovery_date": recovery_date,
            "drawdown_days": int((trough_date - peak_date).days),
        })

    df_dd = df_fund[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan"]].merge(
        pd.DataFrame(dd_rows), on="amfi_code"
    ).sort_values("max_drawdown_pct").reset_index(drop=True)
    df_dd.to_csv(DATA_DIR / "max_drawdown.csv", index=False)
    print(f"  -> Saved max_drawdown.csv")

    # -------------------------------------------------------------------------
    # 7. Fund Scorecard (0–100 Composite Score)
    # Score = 30%*(3yr return rank) + 25%*(Sharpe rank) + 20%*(Alpha rank)
    #       + 15%*(Expense ratio rank, inverse) + 10%*(Max DD rank, inverse)
    # -------------------------------------------------------------------------
    print("\n[7/8] Building Composite Fund Scorecard (0–100)...")
    sc = (
        df_fund[["amfi_code", "scheme_name", "fund_house", "category", "sub_category", "plan", "expense_ratio_pct", "risk_category"]]
        .merge(df_cagr[["amfi_code", "cagr_1yr_pct", "cagr_3yr_pct", "cagr_full_span_pct"]], on="amfi_code")
        .merge(df_risk[["amfi_code", "sharpe_ratio", "sortino_ratio"]], on="amfi_code")
        .merge(df_ab[["amfi_code", "alpha_ann_pct", "beta", "tracking_error_pct"]], on="amfi_code")
        .merge(df_dd[["amfi_code", "max_drawdown_pct", "peak_date", "trough_date"]], on="amfi_code")
        .merge(df_perf_src[["amfi_code", "aum_crore", "morningstar_rating"]], on="amfi_code")
    )

    # Percentile ranks scaled 0–100
    sc["rank_3yr_ret"] = sc["cagr_3yr_pct"].rank(pct=True, ascending=True) * 100.0
    sc["rank_sharpe"] = sc["sharpe_ratio"].rank(pct=True, ascending=True) * 100.0
    sc["rank_alpha"] = sc["alpha_ann_pct"].rank(pct=True, ascending=True) * 100.0
    sc["rank_expense_inv"] = sc["expense_ratio_pct"].rank(pct=True, ascending=False) * 100.0
    # max_drawdown_pct is negative (e.g., -2.5 is better than -24.0), so ascending=True gives higher rank to smaller drawdown
    sc["rank_max_dd_inv"] = sc["max_drawdown_pct"].rank(pct=True, ascending=True) * 100.0

    sc["composite_score"] = (
        0.30 * sc["rank_3yr_ret"]
        + 0.25 * sc["rank_sharpe"]
        + 0.20 * sc["rank_alpha"]
        + 0.15 * sc["rank_expense_inv"]
        + 0.10 * sc["rank_max_dd_inv"]
    ).round(2)

    sc = sc.sort_values("composite_score", ascending=False).reset_index(drop=True)
    sc["overall_rank"] = sc.index + 1

    sc.to_csv(DATA_DIR / "fund_scorecard.csv", index=False)
    sc.to_csv(BASE_DIR / "fund_scorecard.csv", index=False)
    print(f"  -> Saved fund_scorecard.csv (root & data/processed/)")
    print("\nTop 5 Overall Funds by Composite Score:")
    print(sc[["overall_rank", "scheme_name", "cagr_3yr_pct", "sharpe_ratio", "alpha_ann_pct", "expense_ratio_pct", "max_drawdown_pct", "composite_score"]].head(5).to_string(index=False))

    # -------------------------------------------------------------------------
    # 8. Benchmark Comparison Chart (Top 5 Equity Funds vs NIFTY50 & NIFTY100 over 3 Years)
    # -------------------------------------------------------------------------
    print("\n[8/8] Generating 3-Year Benchmark Comparison Chart & Tracking Error...")
    top5_eq = sc[sc["category"] == "Equity"].head(5)
    top5_codes = top5_eq["amfi_code"].tolist()

    # Last 756 trading days (~3 years)
    dates_3y = sorted(df_nav["date"].unique())[-756:]
    start_3y = dates_3y[0]

    nav_3y = df_nav[(df_nav["amfi_code"].isin(top5_codes)) & (df_nav["date"] >= start_3y)].copy()
    nav_3y = nav_3y.merge(df_fund[["amfi_code", "scheme_name"]], on="amfi_code")
    nav_3y = nav_3y.sort_values(["amfi_code", "date"])
    nav_3y["indexed"] = nav_3y.groupby("amfi_code")["nav"].transform(lambda s: s / s.iloc[0] * 100.0)
    nav_3y["short_name"] = (
        nav_3y["scheme_name"]
        .str.replace(" - Direct Plan - Growth", " (Dir)", regex=False)
        .str.replace(" - Direct - Growth", " (Dir)", regex=False)
        .str.replace(" - Regular Plan - Growth", " (Reg)", regex=False)
        .str.replace(" - Regular - Growth", " (Reg)", regex=False)
    )

    bench_3y = df_bench[(df_bench["index_name"].isin(["NIFTY50", "NIFTY100"])) & (df_bench["date"] >= start_3y)].copy()
    bench_3y = bench_3y.sort_values(["index_name", "date"])
    bench_3y["indexed"] = bench_3y.groupby("index_name")["close_value"].transform(lambda s: s / s.iloc[0] * 100.0)

    # 3Y Tracking Error vs NIFTY100 for Top 5 funds
    n100_3y = bench_3y[bench_3y["index_name"] == "NIFTY100"].copy()
    n100_3y["b_ret"] = n100_3y["close_value"].pct_change()
    n100_3y = n100_3y.dropna(subset=["b_ret"])[["date", "b_ret"]]

    te_notes = []
    for _, row in top5_eq.iterrows():
        c = row["amfi_code"]
        f_sub = nav_3y[nav_3y["amfi_code"] == c].copy()
        f_sub["f_ret"] = f_sub["nav"].pct_change()
        m = f_sub.dropna(subset=["f_ret"]).merge(n100_3y, on="date")
        te_3y = np.std(m["f_ret"] - m["b_ret"], ddof=1) * np.sqrt(TRADING_DAYS_PER_YEAR) * 100.0
        short = row["scheme_name"].split(" - ")[0]
        te_notes.append(f"{short}: TE={te_3y:.2f}%")

    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(13.5, 6.8))
    colors = ["#1b4f72", "#2874a6", "#117864", "#d35400", "#8e44ad"]
    for (code, grp), col in zip(nav_3y.groupby("amfi_code"), colors):
        lbl = grp["short_name"].iloc[0]
        ax.plot(grp["date"], grp["indexed"], label=lbl, linewidth=2.2, color=col)

    ax.plot(
        bench_3y[bench_3y["index_name"] == "NIFTY50"]["date"],
        bench_3y[bench_3y["index_name"] == "NIFTY50"]["indexed"],
        label="NIFTY 50 (Benchmark)",
        color="#2c3e50",
        linestyle="--",
        linewidth=2.4,
    )
    ax.plot(
        bench_3y[bench_3y["index_name"] == "NIFTY100"]["date"],
        bench_3y[bench_3y["index_name"] == "NIFTY100"]["indexed"],
        label="NIFTY 100 (Benchmark)",
        color="#c0392b",
        linestyle=":",
        linewidth=2.6,
    )

    ax.set_title("3-Year Performance: Top 5 Equity Funds vs. NIFTY 50 & NIFTY 100 (Indexed = 100)", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Date", fontsize=11)
    ax.set_ylabel("Indexed Value (3Y Start = 100)", fontsize=11)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.legend(loc="upper left", frameon=True, fontsize=9.5)

    te_box = "3Y Annualized Tracking Error vs NIFTY 100:\n" + "\n".join(te_notes)
    ax.text(
        0.985, 0.04, te_box,
        transform=ax.transAxes, ha="right", va="bottom",
        fontsize=9, bbox=dict(boxstyle="round,pad=0.45", fc="#f8f9f9", ec="#7f8c8d")
    )
    plt.tight_layout()
    plt.savefig(CHART_DIR / "benchmark_chart.png", dpi=300, bbox_inches="tight")
    plt.savefig(BASE_DIR / "benchmark_chart.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"  -> Saved benchmark_chart.png (root & reports/charts/)")
    print("=" * 80)
    print("DAY 4 PERFORMANCE ANALYTICS COMPLETED SUCCESSFULLY!")
    print("=" * 80)


if __name__ == "__main__":
    compute_all_metrics()
