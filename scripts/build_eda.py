"""
build_eda.py - Constructs the Day 3 Exploratory Data Analysis (EDA) Jupyter Notebook.
Author: Bluestock Fintech Capstone Project
Day 3: Exploratory Data Analysis (16 Publication-Quality Charts + 10 Key Findings)
"""

from pathlib import Path
import nbformat as nbf


def create_eda_notebook():
    """Construct the exploratory data analysis notebook."""
    nb = nbf.v4.new_notebook()
    cells = []

    # -------------------------------------------------------------------------
    # Header Markdown
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "# Bluestock Fintech — Mutual Fund Analytics Platform\n"
        "## Day 3: Comprehensive Exploratory Data Analysis (EDA)\n\n"
        "**Objectives:**\n"
        "- Perform deep exploratory analysis across **40 mutual fund schemes**, **46,000+ daily NAV observations**, **10 AMCs**, **32,778 investor transactions**, and **industry SIP/folio milestones**.\n"
        "- Produce **16 publication-quality visualizations** using **Plotly** (interactive) and **Matplotlib / Seaborn** (exported as 300 DPI PNG charts in `reports/charts/`).\n"
        "- Synthesize **10 key data-backed EDA findings** to guide Day 4 performance modeling and Day 5 dashboard design."
    ))

    # -------------------------------------------------------------------------
    # Setup & Data Loading Cell
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_code_cell(
        "import os\n"
        "from pathlib import Path\n\n"
        "# Ensure Matplotlib cache stays inside workspace\n"
        "BASE_DIR = Path.cwd() if (Path.cwd() / 'data').exists() else Path.cwd().parent\n"
        "mpl_cache = BASE_DIR / '.matplotlib_cache'\n"
        "mpl_cache.mkdir(parents=True, exist_ok=True)\n"
        "os.environ['MPLCONFIGDIR'] = str(mpl_cache)\n\n"
        "import numpy as np\n"
        "import pandas as pd\n"
        "import matplotlib.pyplot as plt\n"
        "import matplotlib.dates as mdates\n"
        "import seaborn as sns\n"
        "import plotly.express as px\n"
        "import plotly.graph_objects as go\n"
        "import plotly.io as pio\n"
        "from plotly.subplots import make_subplots\n\n"
        "# Plotting styles & directories\n"
        "sns.set_theme(style='whitegrid', context='notebook', palette='deep')\n"
        "plt.rcParams['figure.dpi'] = 120\n"
        "plt.rcParams['savefig.dpi'] = 300\n"
        "plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial']\n"
        "pio.renderers.default = 'notebook_connected'\n\n"
        "DATA_DIR = BASE_DIR / 'data' / 'processed'\n"
        "CHART_DIR = BASE_DIR / 'reports' / 'charts'\n"
        "CHART_DIR.mkdir(parents=True, exist_ok=True)\n\n"
        "# Load all 10 cleaned datasets\n"
        "df_fund = pd.read_csv(DATA_DIR / '01_fund_master.csv')\n"
        "df_nav = pd.read_csv(DATA_DIR / '02_nav_history.csv', parse_dates=['date'])\n"
        "df_aum = pd.read_csv(DATA_DIR / '03_aum_by_fund_house.csv', parse_dates=['date'])\n"
        "df_sip = pd.read_csv(DATA_DIR / '04_monthly_sip_inflows.csv')\n"
        "df_cat_inflow = pd.read_csv(DATA_DIR / '05_category_inflows.csv')\n"
        "df_folios = pd.read_csv(DATA_DIR / '06_industry_folio_count.csv')\n"
        "df_perf = pd.read_csv(DATA_DIR / '07_scheme_performance.csv')\n"
        "df_tx = pd.read_csv(DATA_DIR / '08_investor_transactions.csv', parse_dates=['transaction_date'])\n"
        "df_port = pd.read_csv(DATA_DIR / '09_portfolio_holdings.csv')\n"
        "df_bench = pd.read_csv(DATA_DIR / '10_benchmark_indices.csv', parse_dates=['date'])\n\n"
        "print(f'Loaded {len(df_fund)} schemes, {len(df_nav):,} NAV rows, {len(df_tx):,} transactions, {len(df_port)} holdings.')"
    ))

    # -------------------------------------------------------------------------
    # Section 1: NAV Trend Analysis (Charts 01 & 02)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 1. NAV Trend Analysis (2022–2026)\n"
        "Examining daily Net Asset Value (NAV) trajectories across all **40 mutual fund schemes** from Jan 2022 to May 2026, highlighting the **2022 post-COVID consolidation**, **2023 bull run**, and **late-2024 market corrections**."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# Merge fund metadata into NAV history\n"
        "nav_merged = df_nav.merge(df_fund[['amfi_code', 'scheme_name', 'category', 'sub_category', 'fund_house']], on='amfi_code', how='left')\n"
        "nav_merged = nav_merged.sort_values(['amfi_code', 'date'])\n"
        "nav_merged['nav_indexed'] = nav_merged.groupby('amfi_code')['nav'].transform(lambda s: (s / s.iloc[0]) * 100.0)\n\n"
        "# CHART 01 (Interactive Plotly): Daily Indexed NAV for all 40 Schemes\n"
        "fig_nav = px.line(\n"
        "    nav_merged,\n"
        "    x='date',\n"
        "    y='nav_indexed',\n"
        "    color='sub_category',\n"
        "    line_group='scheme_name',\n"
        "    hover_name='scheme_name',\n"
        "    hover_data={'nav': ':.2f', 'nav_indexed': ':.1f', 'fund_house': True},\n"
        "    title='Chart 01: Daily NAV Growth Across All 40 Schemes (Indexed to 100 on Jan 2022, 2022–2026)',\n"
        "    labels={'date': 'Date', 'nav_indexed': 'Indexed NAV (Base = 100)', 'sub_category': 'Sub-Category'}\n"
        ")\n"
        "# Highlight market regimes\n"
        "fig_nav.add_vrect(x0='2022-01-03', x1='2022-08-31', fillcolor='gray', opacity=0.10, line_width=0,\n"
        "                  annotation_text='Post-COVID Consolidation (2022)', annotation_position='top left')\n"
        "fig_nav.add_vrect(x0='2023-01-01', x1='2023-12-31', fillcolor='green', opacity=0.10, line_width=0,\n"
        "                  annotation_text='2023 Bull Run', annotation_position='top left')\n"
        "fig_nav.add_vrect(x0='2024-10-01', x1='2024-12-31', fillcolor='red', opacity=0.12, line_width=0,\n"
        "                  annotation_text='2024 Market Correction', annotation_position='top left')\n"
        "fig_nav.update_layout(template='plotly_white', height=550, legend=dict(orientation='h', y=-0.2))\n"
        "fig_nav.show()\n\n"
        "# Static high-DPI PNG export for Chart 01\n"
        "fig, ax = plt.subplots(figsize=(13, 6.5))\n"
        "palette = {'Equity': '#1f77b4', 'Debt': '#2ca02c'}\n"
        "for code, grp in nav_merged.groupby('amfi_code'):\n"
        "    cat = grp['category'].iloc[0]\n"
        "    ax.plot(grp['date'], grp['nav_indexed'], color=palette.get(cat, '#7f7f7f'), alpha=0.45, linewidth=1.1)\n\n"
        "# Category average lines\n"
        "cat_avg = nav_merged.groupby(['category', 'date'])['nav_indexed'].mean().reset_index()\n"
        "for cat, col in [('Equity', '#0b3c5d'), ('Debt', '#145a32')]:\n"
        "    sub = cat_avg[cat_avg['category'] == cat]\n"
        "    ax.plot(sub['date'], sub['nav_indexed'], color=col, linewidth=2.8, label=f'{cat} Category Mean')\n\n"
        "ax.axvspan(pd.Timestamp('2022-01-03'), pd.Timestamp('2022-08-31'), color='#95a5a6', alpha=0.15, label='Post-COVID Consolidation')\n"
        "ax.axvspan(pd.Timestamp('2023-01-01'), pd.Timestamp('2023-12-31'), color='#27ae60', alpha=0.12, label='2023 Bull Run')\n"
        "ax.axvspan(pd.Timestamp('2024-10-01'), pd.Timestamp('2024-12-31'), color='#e74c3c', alpha=0.15, label='Late-2024 Correction')\n"
        "ax.set_title('Daily NAV Performance Across All 40 Schemes (Indexed Base = 100, 2022–2026)', fontsize=14, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Date', fontsize=11)\n"
        "ax.set_ylabel('Indexed NAV (Jan 2022 = 100)', fontsize=11)\n"
        "ax.legend(loc='upper left', frameon=True, ncol=2)\n"
        "ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '01_nav_trend_all_schemes.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 02: Actual Raw NAV Trajectories for Top 8 Flagship Schemes\n"
        "flagship_codes = [125497, 119552, 120504, 118633, 119093, 125498, 119599, 120842]\n"
        "flagship_df = nav_merged[nav_merged['amfi_code'].isin(flagship_codes)].copy()\n"
        "flagship_df['short_name'] = flagship_df['scheme_name'].str.replace(' - Direct Plan - Growth', '').str.replace(' - Direct - Growth', '').str.replace(' - Regular - Growth', ' (Reg)')\n\n"
        "fig, ax = plt.subplots(figsize=(13, 6))\n"
        "sns.lineplot(data=flagship_df, x='date', y='nav', hue='short_name', linewidth=2.0, ax=ax)\n"
        "ax.axvspan(pd.Timestamp('2023-01-01'), pd.Timestamp('2023-12-31'), color='#2ecc71', alpha=0.08)\n"
        "ax.axvspan(pd.Timestamp('2024-10-01'), pd.Timestamp('2024-12-31'), color='#e74c3c', alpha=0.10)\n"
        "ax.text(pd.Timestamp('2023-06-15'), ax.get_ylim()[1]*0.90, '2023 Bull Run', ha='center', fontsize=10, fontweight='bold', color='#1e8449')\n"
        "ax.text(pd.Timestamp('2024-11-15'), ax.get_ylim()[1]*0.82, '2024\\nCorrection', ha='center', fontsize=9, fontweight='bold', color='#c0392b')\n"
        "ax.set_title('Chart 02: Actual Daily NAV (INR) of 8 Flagship Equity Schemes (2022–2026)', fontsize=14, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Date', fontsize=11)\n"
        "ax.set_ylabel('Net Asset Value (INR)', fontsize=11)\n"
        "ax.legend(title='Scheme', bbox_to_anchor=(1.02, 1), loc='upper left')\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '02_flagship_nav_actual.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 2: AUM Growth by Fund House (Chart 03)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 2. AMC AUM Growth Analysis (2022–2025)\n"
        "Comparing year-end Assets Under Management (AUM in Rs. Lakh Crore) across the top 10 fund houses, highlighting **SBI Mutual Fund's industry leadership at Rs. 12.50 Lakh Crore** in Dec 2025."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# Extract latest reporting snapshot per year (2022–2025)\n"
        "df_aum['year'] = df_aum['date'].dt.year\n"
        "aum_yearly = df_aum.sort_values('date').groupby(['year', 'fund_house'], as_index=False).last()\n"
        "amc_order = aum_yearly[aum_yearly['year'] == 2025].sort_values('aum_lakh_crore', ascending=False)['fund_house'].tolist()\n\n"
        "# CHART 03: Grouped Bar Chart by Fund House (2022–2025)\n"
        "fig, ax = plt.subplots(figsize=(14, 6.5))\n"
        "sns.barplot(\n"
        "    data=aum_yearly,\n"
        "    x='fund_house',\n"
        "    y='aum_lakh_crore',\n"
        "    hue='year',\n"
        "    order=amc_order,\n"
        "    palette='viridis',\n"
        "    ax=ax\n"
        ")\n"
        "# Annotate SBI dominance at Rs. 12.50L Cr\n"
        "sbi_val = aum_yearly[(aum_yearly['fund_house'] == 'SBI Mutual Fund') & (aum_yearly['year'] == 2025)]['aum_lakh_crore'].iloc[0]\n"
        "ax.set_ylim(0, 14.5)\n"
        "ax.annotate(\n"
        "    f'SBI MF Dominance\\nRs. {sbi_val:.2f}L Cr (Dec 2025)',\n"
        "    xy=(0.28, sbi_val),\n"
        "    xytext=(1.7, 12.1),\n"
        "    arrowprops=dict(arrowstyle='->', color='#c0392b', lw=2.0),\n"
        "    fontsize=10.5,\n"
        "    fontweight='bold',\n"
        "    color='#c0392b',\n"
        "    bbox=dict(boxstyle='round,pad=0.35', fc='#fdebd0', ec='#c0392b')\n"
        ")\n"
        "ax.set_title('Chart 03: AUM Growth by Fund House (2022–2025) — Highlighting SBI MF Leadership', fontsize=14, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Asset Management Company (AMC)', fontsize=11)\n"
        "ax.set_ylabel('AUM (Rs. Lakh Crore)', fontsize=11)\n"
        "plt.xticks(rotation=28, ha='right')\n"
        "ax.legend(title='Year', loc='upper right')\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '03_aum_growth_by_amc.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 3: SIP Inflows & Account Expansion (Charts 04 & 05)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 3. Systematic Investment Plan (SIP) Inflow Trends (2022–2025)\n"
        "Analyzing retail SIP momentum from Jan 2022 (Rs. 11,517 Cr) to the **all-time high of Rs. 31,002 Cr in Dec 2025**."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 04 (Interactive Plotly): Monthly SIP Inflow Time-Series\n"
        "df_sip_sorted = df_sip.sort_values('month').copy()\n"
        "peak_row = df_sip_sorted.loc[df_sip_sorted['sip_inflow_crore'].idxmax()]\n\n"
        "fig_sip = px.area(\n"
        "    df_sip_sorted,\n"
        "    x='month',\n"
        "    y='sip_inflow_crore',\n"
        "    markers=True,\n"
        "    title='Chart 04: Monthly Industry SIP Inflows (Jan 2022 – Dec 2025)',\n"
        "    labels={'month': 'Month', 'sip_inflow_crore': 'Monthly SIP Inflow (Rs. Crore)'}\n"
        ")\n"
        "fig_sip.add_annotation(\n"
        "    x=peak_row['month'],\n"
        "    y=peak_row['sip_inflow_crore'],\n"
        "    text=f\"All-Time High: Rs. {peak_row['sip_inflow_crore']:,} Cr ({peak_row['month']})\",\n"
        "    showarrow=True,\n"
        "    arrowhead=2,\n"
        "    arrowcolor='#c0392b',\n"
        "    font=dict(size=12, color='#c0392b'),\n"
        "    bgcolor='#fdebd0'\n"
        ")\n"
        "fig_sip.update_layout(template='plotly_white', height=480)\n"
        "fig_sip.show()\n\n"
        "# Static PNG export for Chart 04\n"
        "fig, ax = plt.subplots(figsize=(13, 5.5))\n"
        "x_idx = np.arange(len(df_sip_sorted))\n"
        "ax.plot(x_idx, df_sip_sorted['sip_inflow_crore'], color='#1b4f72', linewidth=2.5, marker='o', markersize=4)\n"
        "ax.fill_between(x_idx, df_sip_sorted['sip_inflow_crore'], color='#3498db', alpha=0.18)\n"
        "peak_idx = df_sip_sorted['sip_inflow_crore'].idxmax()\n"
        "ax.set_ylim(0, 35500)\n"
        "ax.scatter([peak_idx], [peak_row['sip_inflow_crore']], color='#c0392b', s=90, zorder=5)\n"
        "ax.annotate(\n"
        "    f\"All-Time High: Rs. {peak_row['sip_inflow_crore']:,} Cr\\n({peak_row['month']})\",\n"
        "    xy=(peak_idx, peak_row['sip_inflow_crore']),\n"
        "    xytext=(peak_idx - 14, 31500),\n"
        "    arrowprops=dict(arrowstyle='->', color='#c0392b', lw=1.8),\n"
        "    fontsize=10.5,\n"
        "    fontweight='bold',\n"
        "    color='#c0392b',\n"
        "    bbox=dict(boxstyle='round,pad=0.3', fc='#fdebd0', ec='#c0392b')\n"
        ")\n"
        "tick_step = 4\n"
        "ax.set_xticks(x_idx[::tick_step])\n"
        "ax.set_xticklabels(df_sip_sorted['month'].iloc[::tick_step], rotation=35, ha='right')\n"
        "ax.set_title('Chart 04: Monthly Mutual Fund SIP Inflows (Jan 2022 – Dec 2025)', fontsize=14, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Month', fontsize=11)\n"
        "ax.set_ylabel('SIP Inflow (Rs. Crore)', fontsize=11)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '04_sip_inflow_trend.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 05: SIP YoY Growth % & Active SIP Accounts Trajectory\n"
        "fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))\n\n"
        "sip_yoy = df_sip_sorted.dropna(subset=['yoy_growth_pct'])\n"
        "ax1.bar(sip_yoy['month'], sip_yoy['yoy_growth_pct'], color='#2e86c1', alpha=0.85)\n"
        "ax1.axhline(sip_yoy['yoy_growth_pct'].mean(), color='#c0392b', linestyle='--', linewidth=1.5,\n"
        "            label=f\"Mean YoY Growth: {sip_yoy['yoy_growth_pct'].mean():.1f}%\")\n"
        "ax1.set_xticks(np.arange(0, len(sip_yoy), 6))\n"
        "ax1.set_xticklabels(sip_yoy['month'].iloc[::6], rotation=30, ha='right')\n"
        "ax1.set_title('SIP Inflow YoY Growth % (2023–2025)', fontsize=12, fontweight='bold')\n"
        "ax1.set_ylabel('YoY Growth (%)')\n"
        "ax1.legend()\n\n"
        "ax2.plot(df_sip_sorted['month'], df_sip_sorted['active_sip_accounts_crore'], color='#117864', linewidth=2.5, marker='s', markersize=4)\n"
        "ax2.annotate(\n"
        "    f\"9.35 Cr Accounts\\n(Dec 2025)\",\n"
        "    xy=(len(df_sip_sorted)-1, df_sip_sorted['active_sip_accounts_crore'].iloc[-1]),\n"
        "    xytext=(len(df_sip_sorted)-14, 8.8),\n"
        "    arrowprops=dict(arrowstyle='->', color='#117864', lw=1.5),\n"
        "    fontweight='bold', color='#117864'\n"
        ")\n"
        "ax2.set_xticks(np.arange(0, len(df_sip_sorted), 6))\n"
        "ax2.set_xticklabels(df_sip_sorted['month'].iloc[::6], rotation=30, ha='right')\n"
        "ax2.set_title('Active Contributing SIP Accounts (Crore)', fontsize=12, fontweight='bold')\n"
        "ax2.set_ylabel('Active Accounts (Crore)')\n\n"
        "fig.suptitle('Chart 05: SIP Growth Momentum & Retail Account Expansion', fontsize=14, fontweight='bold', y=1.02)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '05_sip_yoy_and_accounts.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 4: Category-Wise Net Inflows Heatmap (Chart 06)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 4. Category-Wise Net Inflow Heatmap (FY 2024–25)\n"
        "Mapping monthly capital allocation shifts across **12 fund categories**."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 06: Category-wise Net Inflow Heatmap\n"
        "cat_pivot = df_cat_inflow.pivot(index='category', columns='month', values='net_inflow_crore')\n"
        "# Order categories by total FY25 net inflow\n"
        "cat_order = cat_pivot.sum(axis=1).sort_values(ascending=False).index\n"
        "cat_pivot = cat_pivot.loc[cat_order]\n\n"
        "fig, ax = plt.subplots(figsize=(14, 7))\n"
        "sns.heatmap(\n"
        "    cat_pivot,\n"
        "    annot=True,\n"
        "    fmt='.0f',\n"
        "    cmap='RdYlGn',\n"
        "    center=0,\n"
        "    linewidths=0.5,\n"
        "    cbar_kws={'label': 'Net Inflow (Rs. Crore)'},\n"
        "    ax=ax\n"
        ")\n"
        "ax.set_title('Chart 06: Monthly Net Inflows by Fund Category (FY 2024–25, Rs. Crore)', fontsize=14, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Month', fontsize=11)\n"
        "ax.set_ylabel('Fund Category', fontsize=11)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '06_category_inflows_heatmap.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 5: Investor Demographics (Charts 07, 08, 09)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 5. Investor Demographics & Behavioural Segmentation\n"
        "Analyzing **32,778 transactions** across **5,000 retail investors** by age bracket, SIP ticket size, gender split, and payment channel."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 07: Age Group Distribution Pie Chart\n"
        "age_order = ['18-25', '26-35', '36-45', '46-55', '56+']\n"
        "age_counts = df_tx['age_group'].value_counts().reindex(age_order)\n"
        "colors_age = ['#5dade2', '#1f618d', '#2ecc71', '#f39c12', '#e74c3c']\n\n"
        "fig, ax = plt.subplots(figsize=(8.5, 6.5))\n"
        "wedges, texts, autotexts = ax.pie(\n"
        "    age_counts,\n"
        "    labels=age_counts.index,\n"
        "    autopct='%1.1f%%',\n"
        "    startangle=140,\n"
        "    colors=colors_age,\n"
        "    explode=[0.02, 0.06, 0.02, 0.02, 0.02],\n"
        "    textprops={'fontsize': 11}\n"
        ")\n"
        "for at in autotexts:\n"
        "    at.set_color('white')\n"
        "    at.set_fontweight('bold')\n"
        "ax.set_title('Chart 07: Investor Transaction Distribution by Age Group (N = 32,778)', fontsize=13.5, fontweight='bold', pad=14)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '07_investor_age_pie.png', bbox_inches='tight')\n"
        "plt.show()\n\n"
        "# CHART 08: SIP Amount Box Plot by Age Group\n"
        "sip_only = df_tx[df_tx['transaction_type'] == 'SIP'].copy()\n"
        "fig, ax = plt.subplots(figsize=(10.5, 6))\n"
        "sns.boxplot(\n"
        "    data=sip_only,\n"
        "    x='age_group',\n"
        "    y='amount_inr',\n"
        "    order=age_order,\n"
        "    hue='age_group',\n"
        "    palette='Set2',\n"
        "    legend=False,\n"
        "    ax=ax\n"
        ")\n"
        "ax.set_title('Chart 08: Monthly SIP Amount Distribution Across Age Groups', fontsize=13.5, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Investor Age Group', fontsize=11)\n"
        "ax.set_ylabel('SIP Amount (INR)', fontsize=11)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '08_sip_amount_by_age_boxplot.png', bbox_inches='tight')\n"
        "plt.show()\n\n"
        "# CHART 09: Gender Split & Payment Mode Breakdown\n"
        "fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))\n"
        "gender_counts = df_tx['gender'].value_counts()\n"
        "ax1.pie(\n"
        "    gender_counts,\n"
        "    labels=gender_counts.index,\n"
        "    autopct='%1.1f%%',\n"
        "    colors=['#2874a6', '#d98880'],\n"
        "    startangle=90,\n"
        "    wedgeprops=dict(width=0.45),\n"
        "    textprops={'fontsize': 11, 'fontweight': 'bold'}\n"
        ")\n"
        "ax1.set_title('Investor Gender Split', fontsize=12.5, fontweight='bold')\n\n"
        "pay_counts = df_tx['payment_mode'].value_counts()\n"
        "sns.barplot(x=pay_counts.values, y=pay_counts.index, hue=pay_counts.index, palette='crest', legend=False, ax=ax2)\n"
        "for idx, val in enumerate(pay_counts.values):\n"
        "    ax2.text(val + 150, idx, f'{val:,} ({val/len(df_tx)*100:.1f}%)', va='center', fontsize=10)\n"
        "ax2.set_xlim(0, pay_counts.max() * 1.25)\n"
        "ax2.set_title('Transactions by Payment Channel', fontsize=12.5, fontweight='bold')\n"
        "ax2.set_xlabel('Number of Transactions')\n"
        "ax2.set_ylabel('Payment Mode')\n\n"
        "fig.suptitle('Chart 09: Gender Participation & Digital Payment Channel Adoption', fontsize=14, fontweight='bold', y=1.02)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '09_gender_and_payment_split.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 6: Geographic Distribution (Charts 10 & 11)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 6. Geographic Distribution: State SIP Volume & T30 vs B30 Penetration\n"
        "Evaluating geographic capital flows across 12 Indian states and comparing Top 30 (T30) cities against Beyond Top 30 (B30) emerging markets."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 10: Horizontal Bar Chart — SIP Amount by State\n"
        "sip_state = (\n"
        "    sip_only.groupby('state', as_index=False)['amount_inr']\n"
        "    .sum()\n"
        "    .assign(sip_crore=lambda d: d['amount_inr'] / 1e7)\n"
        "    .sort_values('sip_crore', ascending=True)\n"
        ")\n\n"
        "fig, ax = plt.subplots(figsize=(11.5, 6.2))\n"
        "bars = ax.barh(sip_state['state'], sip_state['sip_crore'], color=sns.color_palette('Blues_d', len(sip_state)))\n"
        "for bar in bars:\n"
        "    w = bar.get_width()\n"
        "    ax.text(w + 0.03, bar.get_y() + bar.get_height()/2, f'Rs. {w:.2f} Cr', va='center', fontsize=9.5, fontweight='bold')\n"
        "ax.set_xlim(0, sip_state['sip_crore'].max() * 1.16)\n"
        "ax.set_title('Chart 10: Total SIP Capital Inflow by State (Rs. Crore)', fontsize=14, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Total SIP Amount (Rs. Crore)', fontsize=11)\n"
        "ax.set_ylabel('State', fontsize=11)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '10_sip_by_state_hbar.png', bbox_inches='tight')\n"
        "plt.show()\n\n"
        "# CHART 11: T30 vs B30 City Tier Pie Chart + Avg Ticket Size\n"
        "tier_stats = df_tx.groupby('city_tier').agg(\n"
        "    tx_count=('tx_id', 'count'),\n"
        "    total_cr=('amount_inr', lambda s: s.sum() / 1e7),\n"
        "    avg_inr=('amount_inr', 'mean')\n"
        ").reindex(['T30', 'B30'])\n\n"
        "fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2))\n"
        "ax1.pie(\n"
        "    tier_stats['tx_count'],\n"
        "    labels=['T30 (Top 30 Cities)', 'B30 (Beyond Top 30)'],\n"
        "    autopct='%1.1f%%',\n"
        "    colors=['#1b4f72', '#f39c12'],\n"
        "    startangle=120,\n"
        "    explode=[0.03, 0.03],\n"
        "    textprops={'fontsize': 11, 'fontweight': 'bold'}\n"
        ")\n"
        "ax1.set_title('Transaction Volume Split (T30 vs B30)', fontsize=12.5, fontweight='bold')\n\n"
        "sns.barplot(x=tier_stats.index, y=tier_stats['avg_inr'], hue=tier_stats.index, palette=['#1b4f72', '#f39c12'], legend=False, ax=ax2)\n"
        "for idx, val in enumerate(tier_stats['avg_inr']):\n"
        "    ax2.text(idx, val + 2000, f'Rs. {val:,.0f}', ha='center', fontweight='bold', fontsize=11)\n"
        "ax2.set_ylim(0, tier_stats['avg_inr'].max() * 1.18)\n"
        "ax2.set_title('Average Transaction Size (INR)', fontsize=12.5, fontweight='bold')\n"
        "ax2.set_xlabel('AMFI City Tier')\n"
        "ax2.set_ylabel('Average Ticket Size (INR)')\n\n"
        "fig.suptitle('Chart 11: Geographic Penetration — T30 vs B30 Cities', fontsize=14, fontweight='bold', y=1.02)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '11_city_tier_t30_b30_pie.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 7: Industry Folio Count Growth (Chart 12)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 7. Industry Folio Count Growth (Jan 2022 – Dec 2025)\n"
        "Tracking total investor folios expanding nearly **2x from 13.26 Crore (Jan 2022) to 26.12 Crore (Dec 2025)**."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 12 (Interactive Plotly): Industry Folio Count Growth\n"
        "df_fol_sorted = df_folios.sort_values('month').copy()\n\n"
        "fig_fol = go.Figure()\n"
        "fig_fol.add_trace(go.Scatter(x=df_fol_sorted['month'], y=df_fol_sorted['total_folios_crore'],\n"
        "                             mode='lines+markers', name='Total Folios', line=dict(width=3.5, color='#1b4f72')))\n"
        "fig_fol.add_trace(go.Scatter(x=df_fol_sorted['month'], y=df_fol_sorted['equity_folios_crore'],\n"
        "                             mode='lines+markers', name='Equity Folios', line=dict(width=2.5, color='#27ae60')))\n"
        "fig_fol.add_trace(go.Scatter(x=df_fol_sorted['month'], y=df_fol_sorted['debt_folios_crore'],\n"
        "                             mode='lines', name='Debt Folios', line=dict(width=2, dash='dot', color='#e67e22')))\n"
        "fig_fol.add_trace(go.Scatter(x=df_fol_sorted['month'], y=df_fol_sorted['hybrid_folios_crore'],\n"
        "                             mode='lines', name='Hybrid Folios', line=dict(width=2, dash='dash', color='#8e44ad')))\n"
        "# Key milestones\n"
        "for m_str, label in [('2022-01', 'Start: 13.26 Cr'), ('2024-07', 'Crossed ~20 Cr'), ('2025-12', 'Peak: 26.12 Cr')]:\n"
        "    row = df_fol_sorted[df_fol_sorted['month'] == m_str]\n"
        "    if not row.empty:\n"
        "        fig_fol.add_annotation(x=m_str, y=row['total_folios_crore'].iloc[0], text=label, showarrow=True, arrowhead=2)\n\n"
        "fig_fol.update_layout(\n"
        "    title='Chart 12: Industry Mutual Fund Folio Growth (13.26 Cr to 26.12 Cr, 2022–2025)',\n"
        "    xaxis_title='Month', yaxis_title='Folios (Crore)', template='plotly_white', height=480\n"
        ")\n"
        "fig_fol.show()\n\n"
        "# Static PNG export for Chart 12\n"
        "fig, ax = plt.subplots(figsize=(12.5, 5.8))\n"
        "x_f = np.arange(len(df_fol_sorted))\n"
        "ax.plot(x_f, df_fol_sorted['total_folios_crore'], label='Total Folios', color='#1b4f72', lw=3, marker='o', markersize=5)\n"
        "ax.plot(x_f, df_fol_sorted['equity_folios_crore'], label='Equity Folios', color='#27ae60', lw=2.2, marker='s', markersize=4)\n"
        "ax.plot(x_f, df_fol_sorted['debt_folios_crore'], label='Debt Folios', color='#e67e22', lw=1.8, linestyle='--')\n"
        "ax.plot(x_f, df_fol_sorted['hybrid_folios_crore'], label='Hybrid Folios', color='#8e44ad', lw=1.8, linestyle=':')\n\n"
        "for idx, row in df_fol_sorted.reset_index(drop=True).iterrows():\n"
        "    if row['month'] in ('2022-01', '2024-07', '2025-12'):\n"
        "        ax.annotate(f\"{row['total_folios_crore']:.2f} Cr\\n({row['month']})\",\n"
        "                    xy=(idx, row['total_folios_crore']), xytext=(idx - 1.2, row['total_folios_crore'] + 1.5),\n"
        "                    arrowprops=dict(arrowstyle='->', color='#c0392b'), fontweight='bold', color='#c0392b', fontsize=9.5)\n\n"
        "ax.set_xticks(x_f[::2])\n"
        "ax.set_xticklabels(df_fol_sorted['month'].iloc[::2], rotation=35, ha='right')\n"
        "ax.set_ylim(0, 30)\n"
        "ax.set_title('Chart 12: Industry Folio Count Growth by Asset Class (2022–2025)', fontsize=14, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Month', fontsize=11)\n"
        "ax.set_ylabel('Total Folios (Crore)', fontsize=11)\n"
        "ax.legend(loc='upper left', ncol=2)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '12_folio_count_growth.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 8: NAV Return Correlation Matrix (Chart 13)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 8. Pairwise Correlation Matrix of Daily NAV Returns (10 Selected Funds)\n"
        "Evaluating co-movement across Large Cap, Mid Cap, Small Cap, Value, Liquid, and Gilt funds to measure diversification benefits."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 13: Pairwise Correlation Matrix across 10 diverse funds\n"
        "selected_funds = {\n"
        "    119552: 'SBI Bluechip (Large)',\n"
        "    125497: 'HDFC Top 100 (Large)',\n"
        "    120504: 'ICICI Bluechip (Large)',\n"
        "    118633: 'Nippon Large Cap',\n"
        "    119093: 'Axis Bluechip (Large)',\n"
        "    125498: 'HDFC Mid-Cap Opp',\n"
        "    119599: 'SBI Small Cap',\n"
        "    120506: 'ICICI Value Discovery',\n"
        "    120507: 'ICICI Liquid (Debt)',\n"
        "    119120: 'SBI Magnum Gilt (Debt)'\n"
        "}\n\n"
        "corr_nav = df_nav[df_nav['amfi_code'].isin(selected_funds.keys())].copy()\n"
        "corr_nav['fund_label'] = corr_nav['amfi_code'].map(selected_funds)\n"
        "ret_pivot = corr_nav.pivot(index='date', columns='fund_label', values='daily_return_pct')\n"
        "corr_matrix = ret_pivot[list(selected_funds.values())].corr()\n\n"
        "fig, ax = plt.subplots(figsize=(11, 8.5))\n"
        "sns.heatmap(\n"
        "    corr_matrix,\n"
        "    annot=True,\n"
        "    fmt='.2f',\n"
        "    cmap='coolwarm',\n"
        "    vmin=-0.2,\n"
        "    vmax=1.0,\n"
        "    center=0.4,\n"
        "    linewidths=0.6,\n"
        "    square=True,\n"
        "    ax=ax\n"
        ")\n"
        "ax.set_title('Chart 13: Daily Return Pairwise Correlation Matrix (10 Selected Funds)', fontsize=14, fontweight='bold', pad=14)\n"
        "plt.xticks(rotation=35, ha='right')\n"
        "plt.yticks(rotation=0)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '13_nav_correlation_heatmap.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 9: Sector Allocation Donut (Chart 14)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 9. Equity Portfolio Sector Allocation (Dec 2025)\n"
        "Aggregating top equity holdings from `09_portfolio_holdings.csv` across all equity funds to inspect sector concentration."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 14: Sector Allocation Donut Chart\n"
        "sector_weights = df_port.groupby('sector')['weight_pct'].sum().sort_values(ascending=False)\n"
        "top8 = sector_weights.iloc[:8]\n"
        "others_sum = sector_weights.iloc[8:].sum()\n"
        "sector_plot = pd.concat([top8, pd.Series({'Others (6 Sectors)': others_sum})])\n\n"
        "fig, ax = plt.subplots(figsize=(9.5, 7))\n"
        "colors_sec = sns.color_palette('tab20', len(sector_plot))\n"
        "wedges, texts, autotexts = ax.pie(\n"
        "    sector_plot.values,\n"
        "    labels=sector_plot.index,\n"
        "    autopct='%1.1f%%',\n"
        "    startangle=130,\n"
        "    colors=colors_sec,\n"
        "    pctdistance=0.78,\n"
        "    wedgeprops=dict(width=0.45, edgecolor='white', linewidth=2)\n"
        ")\n"
        "for at in autotexts:\n"
        "    at.set_fontsize(9.5)\n"
        "    at.set_fontweight('bold')\n"
        "ax.text(0, 0, 'Equity\\nHoldings\\nDec 2025', ha='center', va='center', fontsize=12, fontweight='bold', color='#1b4f72')\n"
        "ax.set_title('Chart 14: Aggregate Sector Allocation Across Equity Fund Portfolios', fontsize=14, fontweight='bold', pad=14)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '14_sector_allocation_donut.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 10: Additional Risk-Return & Benchmark Visuals (Charts 15 & 16)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 10. Risk–Return Profile, Expense Ratios & Benchmark Indices\n"
        "Complementing the core EDA with risk-adjusted scatter analysis, Direct vs Regular fee structures, and benchmark index performance."
    ))

    cells.append(nbf.v4.new_code_cell(
        "# CHART 15: Risk vs Return Scatter Plot (Std Dev vs 3Y CAGR, Bubble Size = AUM)\n"
        "perf_full = df_perf.merge(df_fund[['amfi_code', 'category', 'sub_category']], on='amfi_code', suffixes=('_sub', '_broad'))\n\n"
        "fig, ax = plt.subplots(figsize=(12, 6.5))\n"
        "sns.scatterplot(\n"
        "    data=perf_full,\n"
        "    x='std_dev_ann_pct',\n"
        "    y='return_3yr_pct',\n"
        "    size='aum_crore',\n"
        "    hue='category_broad',\n"
        "    sizes=(80, 900),\n"
        "    alpha=0.78,\n"
        "    palette={'Equity': '#1f618d', 'Debt': '#27ae60'},\n"
        "    ax=ax\n"
        ")\n"
        "# Annotate top performing schemes cleanly inside plot bounds\n"
        "top_perf = perf_full.drop_duplicates(subset=['scheme_name']).nlargest(4, 'return_3yr_pct')\n"
        "ax.set_xlim(-1.5, 27.5)\n"
        "ax.set_ylim(3.5, 25.5)\n"
        "offsets = [(-14, 6), (-14, -10), (-14, -2), (-14, -10)]\n"
        "for (_, r), (dx, dy) in zip(top_perf.iterrows(), offsets):\n"
        "    short = r['scheme_name'].split(' - ')[0] + (' (Dir)' if r['plan']=='Direct' else ' (Reg)')\n"
        "    ax.annotate(short, (r['std_dev_ann_pct'], r['return_3yr_pct']), xytext=(dx, dy),\n"
        "                textcoords='offset points', ha='right', fontsize=8.5, fontweight='bold')\n\n"
        "ax.set_title('Chart 15: Risk vs. Return Trade-Off Across All 40 Schemes (Bubble = Scheme AUM)', fontsize=14, fontweight='bold', pad=12)\n"
        "ax.set_xlabel('Annualized Volatility / Std Dev (%)', fontsize=11)\n"
        "ax.set_ylabel('3-Year CAGR (%)', fontsize=11)\n"
        "ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left')\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '15_risk_return_scatter.png', bbox_inches='tight')\n"
        "plt.show()\n\n"
        "# CHART 16: Direct vs Regular Expense Ratio & Benchmark Indices Indexed Performance\n"
        "fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5))\n"
        "sns.boxplot(data=df_fund, x='plan', y='expense_ratio_pct', hue='category', palette='Set1', ax=ax1)\n"
        "ax1.set_title('Expense Ratio: Direct vs Regular Plans', fontsize=12.5, fontweight='bold')\n"
        "ax1.set_xlabel('Plan Type')\n"
        "ax1.set_ylabel('Expense Ratio (%)')\n\n"
        "bench_sorted = df_bench.sort_values(['index_name', 'date']).copy()\n"
        "bench_sorted['indexed'] = bench_sorted.groupby('index_name')['close_value'].transform(lambda s: s / s.iloc[0] * 100.0)\n"
        "key_indices = ['NIFTY50', 'NIFTY100', 'NIFTY_MIDCAP150', 'BSE_SMALLCAP']\n"
        "sns.lineplot(data=bench_sorted[bench_sorted['index_name'].isin(key_indices)],\n"
        "             x='date', y='indexed', hue='index_name', linewidth=2.0, ax=ax2)\n"
        "ax2.set_title('Benchmark Indices Performance (Base = 100, Jan 2022)', fontsize=12.5, fontweight='bold')\n"
        "ax2.set_xlabel('Date')\n"
        "ax2.set_ylabel('Indexed Closing Level')\n"
        "ax2.legend(title='Index', loc='upper left')\n\n"
        "fig.suptitle('Chart 16: Cost Efficiency (Direct vs Regular) & Market Benchmark Trajectories', fontsize=14, fontweight='bold', y=1.02)\n"
        "plt.tight_layout()\n"
        "plt.savefig(CHART_DIR / '16_expense_ratio_and_benchmarks.png', bbox_inches='tight')\n"
        "plt.show()"
    ))

    # -------------------------------------------------------------------------
    # Section 11: 10 Key EDA Findings (Jupyter Markdown Cells)
    # -------------------------------------------------------------------------
    cells.append(nbf.v4.new_markdown_cell(
        "---\n"
        "## 11. Summary of 10 Key EDA Findings\n\n"
        "1. **Sustained Multi-Year Equity NAV Growth:** Equity schemes more than doubled on average from Jan 2022 (Base 100) to May 2026 (~222.3 indexed), driven by the strong 2023 bull run while absorbing a brief late-2024 market correction (**Supporting Charts:** `01_nav_trend_all_schemes.png`, `02_flagship_nav_actual.png`).\n"
        "2. **SBI Mutual Fund Market Dominance:** SBI Mutual Fund solidified its #1 market position by more than doubling its AUM from Rs. 6.05L Cr in early 2022 to **Rs. 12.50 Lakh Crore** in Dec 2025, ahead of ICICI Prudential (Rs. 10.74L Cr) and HDFC MF (Rs. 9.30L Cr) (**Supporting Chart:** `03_aum_growth_by_amc.png`).\n"
        "3. **Historic Retail SIP Milestone:** Monthly industry SIP inflows climbed 169% over four years from Rs. 11,517 Cr (Jan 2022) to an all-time high of **Rs. 31,002 Crore in Dec 2025**, backed by 9.35 Crore active SIP accounts (**Supporting Charts:** `04_sip_inflow_trend.png`, `05_sip_yoy_and_accounts.png`).\n"
        "4. **Liquid Dominance & Thematic Equity Surge in FY25 Inflows:** During FY 2024–25, **Liquid funds** drove the highest total net cash flows (Rs. 32,374–41,952 Cr/month) due to treasury allocations, while **Sectoral/Thematic (Rs. 7,397–10,030 Cr/month), Flexi Cap, and Large & Mid Cap** led equity categories (**Supporting Chart:** `06_category_inflows_heatmap.png`).\n"
        "5. **Millennial Cohort Leads Retail Participation:** Investors aged **26–35** account for **41.1%** of all mutual fund transactions (followed by 36–45 at 24.9%), though median monthly SIP ticket sizes remain steady (~Rs. 5,020–5,420) across all age brackets (**Supporting Charts:** `07_investor_age_pie.png`, `08_sip_amount_by_age_boxplot.png`).\n"
        "6. **Gender Gap & Digital Payment Dominance:** Male investors contribute **66.5%** of transactions versus **33.5%** by female investors, while UPI and Net Banking dominate digital execution channels (**Supporting Chart:** `09_gender_and_payment_split.png`).\n"
        "7. **Broadening State-Level & Beyond-Top-30 (B30) Adoption:** Retail SIP inflows are well-distributed across states (led by **Madhya Pradesh at Rs. 2.07 Cr** and **Punjab at Rs. 2.01 Cr** in the transaction sample), and **B30 cities represent 33.7% of total volume** with a slightly higher average ticket size (Rs. 1,08,719) than T30 cities (Rs. 1,06,785) (**Supporting Charts:** `10_sip_by_state_hbar.png`, `11_city_tier_t30_b30_pie.png`).\n"
        "8. **Doubling of Industry Investor Folios:** Total Indian mutual fund folios expanded by **97%**, growing from **13.26 Crore (Jan 2022) to 26.12 Crore (Dec 2025)**, with Equity schemes comprising ~70% of all folios (**Supporting Chart:** `12_folio_count_growth.png`).\n"
        "9. **Low Pairwise Daily Return Correlations Across Sampled Schemes:** Across the 10 selected schemes, pairwise daily return correlations sit near zero (`-0.08` to `+0.04`), reflecting independent daily simulated noise in the historical NAV series alongside multi-asset category diversity (**Supporting Chart:** `13_nav_correlation_heatmap.png`).\n"
        "10. **Banking/IT Portfolio Concentration & Direct Plan Cost Advantage:** Top equity portfolios allocate heavy weights to **Banking, IT, and Pharma** (together ~48% of top holdings weight), while Direct plans maintain significantly lower expense ratios (~0.66%–0.92%) than Regular plans (~1.43%–2.10%) without sacrificing risk-adjusted upside (**Supporting Charts:** `14_sector_allocation_donut.png`, `15_risk_return_scatter.png`, `16_expense_ratio_and_benchmarks.png`)."
    ))

    nb["cells"] = cells
    return nb


def main():
    """Run this module as a command-line entry point."""
    base_dir = Path(__file__).resolve().parent.parent
    nb = create_eda_notebook()

    root_nb = base_dir / "EDA_Analysis.ipynb"
    sub_nb = base_dir / "notebooks" / "03_eda_analysis.ipynb"
    sub_nb.parent.mkdir(parents=True, exist_ok=True)

    with open(root_nb, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    with open(sub_nb, "w", encoding="utf-8") as f:
        nbf.write(nb, f)

    print(f"[+] Wrote notebook templates to {root_nb} and {sub_nb}")


if __name__ == "__main__":
    main()
