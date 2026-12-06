"""
build_performance_nb.py - Builds and executes Performance_Analytics.ipynb (and notebooks/04_performance_analytics.ipynb).
Author: Bluestock Fintech Capstone Project
Day 4: Fund Performance Analytics
"""

import os
import io
import base64
import contextlib
from pathlib import Path
import nbformat as nbf

BASE_DIR = Path(__file__).resolve().parent.parent
mpl_cache = BASE_DIR / ".matplotlib_cache"
mpl_cache.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(mpl_cache)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def create_notebook():
    """Build the analytics notebook from project data and results."""
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(nbf.v4.new_markdown_cell(
        "# Bluestock Fintech — Mutual Fund Analytics Platform\n"
        "## Day 4: Fund Performance Analytics, Risk Metrics & Composite Scorecard\n\n"
        "**Objectives:**\n"
        "1. Compute daily returns and annualised returns across all **40 mutual fund schemes**.\n"
        "2. Calculate **1Y, 3Y, and Full-Span (~4.56Y) CAGR** using trading-day counts (`252` days/year).\n"
        "3. Compute **Sharpe Ratio** and **Sortino Ratio** (`Rf = 6.5%` RBI repo rate proxy).\n"
        "4. Estimate **Alpha** and **Beta** via OLS regression against **NIFTY 100** (`scipy.stats.linregress`), along with **Tracking Error**.\n"
        "5. Compute **Maximum Drawdown** (`min(NAV / running_max - 1)`) and identify the worst drawdown date range per scheme.\n"
        "6. Build a **0–100 Composite Fund Scorecard** (`30% 3Y Return + 25% Sharpe + 20% Alpha + 15% Inv. Expense Ratio + 10% Inv. Max DD`).\n"
        "7. Plot **Top 5 Equity Funds vs. NIFTY 50 & NIFTY 100** over 3 years (`benchmark_chart.png`)."
    ))

    cells.append(nbf.v4.new_code_cell(
        "import os\n"
        "from pathlib import Path\n\n"
        "BASE_DIR = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent\n"
        "mpl_cache = BASE_DIR / '.matplotlib_cache'\n"
        "mpl_cache.mkdir(parents=True, exist_ok=True)\n"
        "os.environ['MPLCONFIGDIR'] = str(mpl_cache)\n\n"
        "import numpy as np\n"
        "import pandas as pd\n"
        "from scipy import stats\n"
        "import matplotlib.pyplot as plt\n"
        "import matplotlib.dates as mdates\n"
        "import seaborn as sns\n\n"
        "sns.set_theme(style='whitegrid', context='notebook')\n"
        "plt.rcParams['figure.dpi'] = 120\n"
        "plt.rcParams['savefig.dpi'] = 300\n\n"
        "DATA_DIR = BASE_DIR / 'data' / 'processed'\n"
        "CHART_DIR = BASE_DIR / 'reports' / 'charts'\n"
        "CHART_DIR.mkdir(parents=True, exist_ok=True)\n\n"
        "df_fund = pd.read_csv(DATA_DIR / '01_fund_master.csv')\n"
        "df_nav = pd.read_csv(DATA_DIR / '02_nav_history.csv', parse_dates=['date'])\n"
        "df_bench = pd.read_csv(DATA_DIR / '10_benchmark_indices.csv', parse_dates=['date'])\n"
        "df_ret_summary = pd.read_csv(DATA_DIR / 'returns_computed.csv')\n"
        "df_cagr = pd.read_csv(DATA_DIR / 'cagr_report.csv')\n"
        "df_sharpe = pd.read_csv(DATA_DIR / 'sharpe_values.csv')\n"
        "df_sortino = pd.read_csv(DATA_DIR / 'sortino_values.csv')\n"
        "df_ab = pd.read_csv(DATA_DIR / 'alpha_beta.csv')\n"
        "df_dd = pd.read_csv(DATA_DIR / 'max_drawdown.csv')\n"
        "df_score = pd.read_csv(DATA_DIR / 'fund_scorecard.csv')\n\n"
        "print(f'Loaded computed performance tables for {len(df_score)} schemes.')"
    ))

    # 1. Daily Returns Distribution
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 1. Daily Returns Calculation & Distribution Validation\n"
        "`daily_return = nav_t / nav_{t-1} - 1` across all 40 schemes (45,960 daily return observations)."
    ))

    cells.append(nbf.v4.new_code_cell(
        "df_nav = df_nav.sort_values(['amfi_code', 'date'])\n"
        "df_nav['daily_return'] = df_nav.groupby('amfi_code')['nav'].pct_change()\n"
        "df_ret_obs = df_nav.dropna(subset=['daily_return']).merge(df_fund[['amfi_code', 'category']], on='amfi_code')\n\n"
        "print('Daily Return Summary Statistics (%):')\n"
        "print((df_ret_obs.groupby('category')['daily_return'].describe() * 100).round(3))\n\n"
        "fig, ax = plt.subplots(figsize=(11, 5))\n"
        "sns.histplot(data=df_ret_obs, x=df_ret_obs['daily_return']*100, hue='category', bins=80, kde=True, stat='density', common_norm=False, alpha=0.45, ax=ax)\n"
        "ax.set_xlim(-5, 5)\n"
        "ax.set_title('Daily Return Distribution Validation: Equity vs Debt Schemes', fontsize=13.5, fontweight='bold')\n"
        "ax.set_xlabel('Daily Return (%)')\n"
        "ax.set_ylabel('Density')\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '17_daily_return_distribution.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # 2. CAGR Comparison
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 2. Multi-Horizon CAGR Comparison (1Y, 3Y, Full 4.56Y Span)"
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('Top 10 Funds by 3-Year CAGR:')\n"
        "print(df_cagr.sort_values('cagr_3yr_pct', ascending=False)[['scheme_name', 'sub_category', 'plan', 'cagr_1yr_pct', 'cagr_3yr_pct', 'cagr_full_span_pct']].head(10).to_string(index=False))"
    ))

    # 3 & 4. Sharpe & Sortino Ratios
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 3. Risk-Adjusted Return Rankings: Sharpe & Sortino Ratios (`Rf = 6.5%`)"
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('Top 10 Funds by Sharpe Ratio (Rf = 6.5%):')\n"
        "print(df_sharpe[['sharpe_rank', 'scheme_name', 'category', 'sub_category', 'sharpe_ratio', 'sortino_ratio']].head(10).to_string(index=False))\n\n"
        "fig, ax = plt.subplots(figsize=(12, 6))\n"
        "top12_sh = df_sharpe.head(12).copy()\n"
        "top12_sh['short'] = top12_sh['scheme_name'].str.replace(' - Direct Plan - Growth', ' (Dir)').str.replace(' - Regular Plan - Growth', ' (Reg)').str.replace(' - Regular - Growth', ' (Reg)').str.replace(' - Direct - Growth', ' (Dir)')\n"
        "sns.barplot(data=top12_sh, y='short', x='sharpe_ratio', hue='category', dodge=False, palette='viridis', ax=ax)\n"
        "ax.set_title('Top 12 Schemes Ranked by Annualized Sharpe Ratio (Rf = 6.5%)', fontsize=13.5, fontweight='bold')\n"
        "ax.set_xlabel('Sharpe Ratio')\n"
        "ax.set_ylabel('Scheme')\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '18_top12_sharpe_ranking.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # 5. Alpha & Beta vs NIFTY 100
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 4. OLS Regression vs NIFTY 100: Alpha, Beta & Tracking Error"
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('Top 10 Schemes by Annualized Jensen Alpha vs NIFTY 100:')\n"
        "print(df_ab[['scheme_name', 'sub_category', 'alpha_ann_pct', 'beta', 'tracking_error_pct', 'information_ratio']].head(10).to_string(index=False))"
    ))

    # 6. Maximum Drawdown
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 5. Maximum Drawdown & Worst Peak-to-Trough Periods"
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('Schemes with Largest Maximum Drawdowns (Peak-to-Trough):')\n"
        "print(df_dd[['scheme_name', 'sub_category', 'max_drawdown_pct', 'peak_date', 'trough_date', 'recovery_date']].head(10).to_string(index=False))"
    ))

    # 7. Composite Fund Scorecard
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 6. Composite Fund Scorecard (0–100 Scale)\n"
        "**Formula:** `30% × (3Y Return Rank) + 25% × (Sharpe Rank) + 20% × (Alpha Rank) + 15% × (Inverse Expense Ratio Rank) + 10% × (Inverse Max Drawdown Rank)`"
    ))

    cells.append(nbf.v4.new_code_cell(
        "cols_show = ['overall_rank', 'scheme_name', 'sub_category', 'cagr_3yr_pct', 'sharpe_ratio', 'alpha_ann_pct', 'expense_ratio_pct', 'max_drawdown_pct', 'composite_score']\n"
        "print('Top 15 Funds on Composite Scorecard:')\n"
        "print(df_score[cols_show].head(15).to_string(index=False))"
    ))

    # 8. Benchmark Comparison Chart
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 7. 3-Year Benchmark Comparison: Top 5 Equity Funds vs NIFTY 50 & NIFTY 100"
    ))

    cells.append(nbf.v4.new_code_cell(
        "from IPython.display import Image, display\n"
        "display(Image(filename=str(CHART_DIR / 'benchmark_chart.png')))\n"
        "print('Top 5 Equity Funds 3Y Tracking Error vs NIFTY 100:')\n"
        "print(df_score[df_score['category']=='Equity'][['overall_rank', 'scheme_name', 'cagr_3yr_pct', 'alpha_ann_pct', 'tracking_error_pct']].head(5).to_string(index=False))"
    ))

    nb["cells"] = cells
    return nb


def execute_nb(nb):
    """Execute a notebook and save its cell outputs."""
    exec_globals = {"__name__": "__main__"}
    exec_count = 1
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        outputs = []
        stdout_buf = io.StringIO()
        captured_imgs = []

        orig_plt_show = plt.show
        def custom_plt_show(*args, **kwargs):
            """Render Matplotlib figures during notebook execution."""
            fig = plt.gcf()
            buf = io.BytesIO()
            fig.savefig(buf, format="png", bbox_inches="tight", dpi=150)
            buf.seek(0)
            captured_imgs.append(base64.b64encode(buf.read()).decode("utf-8"))
            plt.close(fig)

        # Also capture IPython.display.Image
        import IPython.display as ipydisp
        orig_display = ipydisp.display
        def custom_display(*objs, **kwargs):
            """Display notebook objects in a plain-text execution environment."""
            for obj in objs:
                if hasattr(obj, "filename") and obj.filename:
                    with open(obj.filename, "rb") as imgf:
                        captured_imgs.append(base64.b64encode(imgf.read()).decode("utf-8"))

        plt.show = custom_plt_show
        ipydisp.display = custom_display
        try:
            with contextlib.redirect_stdout(stdout_buf):
                exec(cell["source"], exec_globals)
        finally:
            plt.show = orig_plt_show
            ipydisp.display = orig_display

        if stdout_buf.getvalue().strip():
            outputs.append(nbf.v4.new_output(output_type="stream", name="stdout", text=stdout_buf.getvalue()))
        for b64 in captured_imgs:
            outputs.append(nbf.v4.new_output(
                output_type="display_data",
                data={"image/png": b64, "text/plain": "<Figure>"},
                metadata={}
            ))
        cell["outputs"] = outputs
        cell["execution_count"] = exec_count
        exec_count += 1
    return nb


def main():
    """Run this module as a command-line entry point."""
    nb = create_notebook()
    nb = execute_nb(nb)
    root_nb = BASE_DIR / "Performance_Analytics.ipynb"
    sub_nb = BASE_DIR / "notebooks" / "04_performance_analytics.ipynb"
    with open(root_nb, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    with open(sub_nb, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"[+] Executed and saved {root_nb.name} and {sub_nb}")


if __name__ == "__main__":
    main()
