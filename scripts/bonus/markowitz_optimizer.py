"""
markowitz_optimizer.py - Bonus B4: Markowitz Efficient Frontier Portfolio Optimization.
Optimizes weights across 5 selected funds for Max Sharpe Ratio and Min Variance.
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize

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
RF = 0.065


def run_markowitz():
    rng = np.random.default_rng(42)
    df_nav = pd.read_csv(DATA_DIR / "02_nav_history.csv", parse_dates=["date"])

    selected = {
        125497: "HDFC Top 100 (Dir)",
        125498: "HDFC Mid-Cap (Dir)",
        119599: "SBI Small Cap (Dir)",
        120504: "ICICI Bluechip (Dir)",
        120507: "ICICI Liquid (Debt)",
    }

    sub = df_nav[df_nav["amfi_code"].isin(selected.keys())].copy()
    sub["label"] = sub["amfi_code"].map(selected)
    piv = sub.pivot(index="date", columns="label", values="nav").sort_index()
    rets = piv.pct_change().dropna()[list(selected.values())]

    mean_ann = rets.mean().values * TRADING_DAYS
    cov_ann = rets.cov().values * TRADING_DAYS
    n = len(selected)

    def port_stats(w):
        ret = float(np.dot(w, mean_ann))
        vol = float(np.sqrt(np.dot(w.T, np.dot(cov_ann, w))))
        sharpe = (ret - RF) / vol if vol > 0 else 0.0
        return ret, vol, sharpe

    bounds = tuple((0.0, 1.0) for _ in range(n))
    cons = {"type": "eq", "fun": lambda w: np.sum(w) - 1.0}
    w0 = np.ones(n) / n

    # Max Sharpe
    res_sharpe = minimize(lambda w: -port_stats(w)[2], w0, method="SLSQP", bounds=bounds, constraints=cons)
    w_max_sharpe = res_sharpe.x
    r_ms, v_ms, s_ms = port_stats(w_max_sharpe)

    # Min Variance
    res_minv = minimize(lambda w: port_stats(w)[1], w0, method="SLSQP", bounds=bounds, constraints=cons)
    w_min_var = res_minv.x
    r_mv, v_mv, s_mv = port_stats(w_min_var)

    # Random portfolios cloud
    n_rand = 3000
    rand_w = rng.dirichlet(np.ones(n), size=n_rand)
    rand_r = rand_w @ mean_ann
    rand_v = np.sqrt(np.einsum("ij,jk,ik->i", rand_w, cov_ann, rand_w))
    rand_s = (rand_r - RF) / rand_v

    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(11.5, 6.5))
    sc = ax.scatter(rand_v * 100, rand_r * 100, c=rand_s, cmap="viridis", alpha=0.55, s=18)
    plt.colorbar(sc, ax=ax, label="Sharpe Ratio")

    ax.scatter([v_ms * 100], [r_ms * 100], color="#C0392B", marker="*", s=320, zorder=5,
               label=f"Max Sharpe Portfolio (Ret: {r_ms*100:.1f}%, Vol: {v_ms*100:.1f}%, Sharpe: {s_ms:.2f})")
    ax.scatter([v_mv * 100], [r_mv * 100], color="#F59E0B", marker="D", s=160, zorder=5,
               label=f"Min Variance Portfolio (Ret: {r_mv*100:.1f}%, Vol: {v_mv*100:.1f}%, Sharpe: {s_mv:.2f})")

    ax.set_title("Bonus B4: Markowitz Efficient Frontier Across 5 Selected Mutual Funds", fontsize=13.5, fontweight="bold", pad=12)
    ax.set_xlabel("Annualized Volatility (%)")
    ax.set_ylabel("Expected Annualized Return (%)")
    ax.legend(loc="upper left", frameon=True)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "bonus_b4_efficient_frontier.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    df_weights = pd.DataFrame({
        "fund": list(selected.values()),
        "max_sharpe_weight_pct": np.round(w_max_sharpe * 100, 2),
        "min_variance_weight_pct": np.round(w_min_var * 100, 2),
    })
    df_weights.to_csv(DATA_DIR / "markowitz_optimal_weights.csv", index=False)
    print("[+] Saved markowitz_optimal_weights.csv and bonus_b4_efficient_frontier.png")
    print(df_weights.to_string(index=False))


if __name__ == "__main__":
    run_markowitz()
