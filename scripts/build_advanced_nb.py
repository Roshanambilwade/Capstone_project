"""
build_advanced_nb.py - Builds and executes Advanced_Analytics.ipynb (and notebooks/05_advanced_analytics.ipynb).
Author: Bluestock Fintech Capstone Project
Day 6: Advanced Analytics + Risk Metrics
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
        "## Day 6: Advanced Analytics, Tail Risk (VaR/CVaR), Cohort & Concentration Modeling\n\n"
        "**Objectives:**\n"
        "1. Compute **Historical Value at Risk (95% VaR)** and **Conditional VaR (CVaR / Expected Shortfall)** for all 40 schemes.\n"
        "2. Compute and plot **Rolling 90-Day Sharpe Ratio** for 5 key Large Cap Direct funds (`rolling_sharpe_chart.png`).\n"
        "3. Perform **Investor Cohort Analysis** grouped by first transaction year (`2024` vs `2025`).\n"
        "4. Conduct **SIP Continuity Analysis** (6+ SIP transactions; flag average gap > 35 days as `at-risk`).\n"
        "5. Build and run a **Risk-Appetite Fund Recommender** (`recommender.py`) for `Low`, `Moderate`, and `High` risk profiles.\n"
        "6. Measure **Portfolio Sector Concentration** via the **Herfindahl-Hirschman Index (HHI)** across all 34 equity funds.\n"
        "7. Document **5 key advanced analytics insights**."
    ))

    cells.append(nbf.v4.new_code_cell(
        "import os\n"
        "from pathlib import Path\n\n"
        "BASE_DIR = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent\n"
        "DATA_DIR = BASE_DIR / 'data' / 'processed'\n"
        "CHART_DIR = BASE_DIR / 'reports' / 'charts'\n\n"
        "import pandas as pd\n"
        "from IPython.display import Image, display\n\n"
        "df_var = pd.read_csv(DATA_DIR / 'var_cvar_report.csv')\n"
        "df_coh = pd.read_csv(DATA_DIR / 'cohort_analysis.csv')\n"
        "df_cont = pd.read_csv(DATA_DIR / 'sip_continuity.csv')\n"
        "df_hhi = pd.read_csv(DATA_DIR / 'sector_hhi.csv')\n"
        "print('Loaded all Day 6 analytical outputs successfully.')"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 1. Historical Value at Risk (95% VaR) & Conditional VaR (CVaR)\n"
        "`VaR_95 = 5th percentile of daily returns` | `CVaR_95 = mean of returns <= VaR_95`"
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('Top 5 Highest Tail-Risk Schemes (95% Historical VaR & CVaR):')\n"
        "print(df_var[['scheme_name', 'sub_category', 'var_95_daily_pct', 'cvar_95_daily_pct', 'var_95_1lakh_loss_inr']].head(5).to_string(index=False))\n\n"
        "print('\\nTop 5 Lowest Tail-Risk Schemes:')\n"
        "print(df_var[['scheme_name', 'sub_category', 'var_95_daily_pct', 'cvar_95_daily_pct', 'var_95_1lakh_loss_inr']].tail(5).to_string(index=False))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 2. Rolling 90-Day Sharpe Ratio (5 Key Large Cap Direct Funds)"
    ))

    cells.append(nbf.v4.new_code_cell(
        "display(Image(filename=str(CHART_DIR / 'rolling_sharpe_chart.png')))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 3. Investor Cohort Analysis (First Transaction Year)"
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('Investor Cohort Summary (Grouped by First Transaction Year):')\n"
        "print(df_coh.to_string(index=False))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 4. SIP Continuity & Churn Risk Analysis (6+ SIP Transactions)"
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('SIP Continuity Status Breakdown:')\n"
        "print(df_cont['continuity_status'].value_counts())\n"
        "print(f\"\\nAverage Gap Across Eligible Investors: {df_cont['avg_gap_days'].mean():.2f} days\")\n"
        "print(df_cont.head(8).to_string(index=False))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 5. Risk-Appetite Fund Recommender (`recommender.py`)"
    ))

    cells.append(nbf.v4.new_code_cell(
        "import sys\n"
        "sys.path.insert(0, str(BASE_DIR))\n"
        "from recommender import print_recommendations\n\n"
        "for appetite in ['Low', 'Moderate', 'High']:\n"
        "    print_recommendations(appetite, top_n=3)"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 6. Equity Portfolio Sector HHI Concentration"
    ))

    cells.append(nbf.v4.new_code_cell(
        "print('Most Concentrated Equity Funds (Highest Sector HHI):')\n"
        "print(df_hhi[['scheme_name', 'sub_category', 'sector_hhi', 'top_sector', 'top_sector_weight_pct', 'concentration_level']].head(5).to_string(index=False))\n\n"
        "print('\\nMost Diversified Equity Funds (Lowest Sector HHI):')\n"
        "print(df_hhi[['scheme_name', 'sub_category', 'sector_hhi', 'top_sector', 'top_sector_weight_pct', 'concentration_level']].tail(5).to_string(index=False))\n\n"
        "display(Image(filename=str(CHART_DIR / '19_sector_hhi_concentration.png')))"
    ))

    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "### 7. Summary of 5 Advanced Analytics Insights\n\n"
        "1. **Small Cap Schemes Carry Highest Tail Risk (VaR & CVaR):** *SBI Small Cap Fund - Direct* (`95% VaR = -2.686%`, `CVaR = -3.238%`), *Axis Small Cap Fund* (`-2.619%`), and *ABSL Small Cap Fund* (`-2.602%`) exhibit the steepest single-day downside tail risk—roughly **100x higher daily VaR** than Liquid debt schemes (*ICICI Pru Liquid Fund*: `-0.022%`).\n"
        "2. **Time-Varying Risk-Adjusted Alpha Across Market Cycles:** The 90-day rolling Sharpe ratio highlights sharp regime shifts between 2022 and 2026—*SBI Bluechip Direct* and *ICICI Pru Bluechip Direct* surged above `4.0` during 2023 rallies while *Nippon India Large Cap Direct* dipped below `-3.0` during early-2024 pullbacks before rebounding strongly in 2025.\n"
        "3. **2024 Cohort Drives 99% of Capital Volume While 2025 Cohort Has Higher SIP Ticket Size:** The **2024 investor cohort** (4,803 investors, ₹349.11 Cr total volume, ₹225.81 Cr invested) dominates platform capital and favors *UTI Nifty 50 Index Fund*, whereas the newer **2025 cohort** (197 investors) enters with a **22.8% higher average SIP size** (₹13,505 vs ₹10,997) and prefers *SBI Small Cap Fund*.\n"
        "4. **High SIP Gap Flagging Identifies Irregular Cadence:** Out of 1,362 investors with 6+ SIP transactions, **1,332 (97.8%)** show average inter-SIP gaps exceeding 35 days because simulated retail SIP dates span irregular multi-month intervals—demonstrating the value of automated gap-monitoring alerts for retention workflows.\n"
        "5. **Wide Dispersion in Sector Concentration (HHI) Across Equity Funds:** *Axis Bluechip Fund - Regular* (`HHI = 2,967.69`, 48.69% in IT) and *Mirae Asset Tax Saver Fund* (`HHI = 2,549.92`, 39.82% in Banking) carry high sector concentration (>2,500), whereas *UTI Mid Cap Fund* (`HHI = 1,240.20`) and *Kotak Flexicap Fund* (`HHI = 1,362.06`) maintain well-diversified multi-sector portfolios (<1,500)."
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

        import IPython.display as ipydisp
        orig_display = ipydisp.display
        def custom_display(*objs, **kwargs):
            """Display notebook objects in a plain-text execution environment."""
            for obj in objs:
                if hasattr(obj, "filename") and obj.filename:
                    with open(obj.filename, "rb") as imgf:
                        captured_imgs.append(base64.b64encode(imgf.read()).decode("utf-8"))

        ipydisp.display = custom_display
        try:
            with contextlib.redirect_stdout(stdout_buf):
                exec(cell["source"], exec_globals)
        finally:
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
    root_nb = BASE_DIR / "Advanced_Analytics.ipynb"
    sub_nb = BASE_DIR / "notebooks" / "05_advanced_analytics.ipynb"
    with open(root_nb, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    with open(sub_nb, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"[+] Executed and saved {root_nb.name} and {sub_nb}")


if __name__ == "__main__":
    main()
