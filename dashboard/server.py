"""
server.py - Lightweight local HTTP server for the Bluestock Interactive 4-Page Dashboard.
Serves dashboard/index.html and JSON data endpoints from bluestock_mf.db / data/processed/.
"""

import argparse
import json
import math
import sqlite3
from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
DASH_DIR = Path(__file__).resolve().parent


class DashboardHandler(SimpleHTTPRequestHandler):
    server_version = "BluestockDashboard/1.0"

    def __init__(self, *args, **kwargs):
        """Initialize the handler with the dashboard directory as its root."""
        super().__init__(*args, directory=str(DASH_DIR), **kwargs)

    def _send_json(self, payload):
        """Serialize and send a JSON API response."""
        def normalize(value):
            """Convert nested values to strict JSON-safe Python values."""
            if isinstance(value, dict):
                return {key: normalize(item) for key, item in value.items()}
            if isinstance(value, (list, tuple)):
                return [normalize(item) for item in value]
            if hasattr(value, "item"):
                value = value.item()
            if isinstance(value, float) and not math.isfinite(value):
                return None
            try:
                if pd.isna(value):
                    return None
            except (TypeError, ValueError):
                pass
            return value

        body = json.dumps(normalize(payload), allow_nan=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        """Route API requests and static dashboard file requests."""
        parsed = urlparse(self.path)
        if parsed.path == "/api/overview":
            df_aum = pd.read_csv(DATA_DIR / "03_aum_by_fund_house.csv")
            df_sip = pd.read_csv(DATA_DIR / "04_monthly_sip_inflows.csv")
            df_fol = pd.read_csv(DATA_DIR / "06_industry_folio_count.csv")
            aum_trend = df_aum.groupby("date", as_index=False)["aum_lakh_crore"].sum().sort_values("date")
            latest_dt = df_aum["date"].max()
            amc_latest = df_aum[df_aum["date"] == latest_dt].sort_values("aum_lakh_crore", ascending=False)
            self._send_json({
                "kpis": {
                    "total_aum": "₹81.00 L Cr",
                    "sip_inflow": f"₹{int(df_sip['sip_inflow_crore'].max()):,} Cr",
                    "folios": f"{df_fol['total_folios_crore'].max():.2f} Cr",
                    "schemes": "1,908"
                },
                "aum_trend": aum_trend.to_dict(orient="records"),
                "amc_latest": amc_latest.to_dict(orient="records"),
            })
            return

        if parsed.path == "/api/performance":
            df_score = pd.read_csv(DATA_DIR / "fund_scorecard.csv")
            df_perf = pd.read_csv(DATA_DIR / "07_scheme_performance.csv")
            merged = df_score.merge(df_perf[["amfi_code", "std_dev_ann_pct"]], on="amfi_code")
            self._send_json({"funds": merged.to_dict(orient="records")})
            return

        if parsed.path == "/api/nav_detail":
            qs = parse_qs(parsed.query)
            code = int(qs.get("amfi_code", [125497])[0])
            df_nav = pd.read_csv(DATA_DIR / "02_nav_history.csv")
            df_bench = pd.read_csv(DATA_DIR / "10_benchmark_indices.csv")
            f_nav = df_nav[df_nav["amfi_code"] == code].sort_values("date").tail(756).copy()
            f_nav["indexed"] = f_nav["nav"] / f_nav["nav"].iloc[0] * 100.0
            n100 = df_bench[df_bench["index_name"] == "NIFTY100"].sort_values("date").tail(756).copy()
            n100["indexed"] = n100["close_value"] / n100["close_value"].iloc[0] * 100.0
            self._send_json({
                "amfi_code": code,
                "dates": f_nav["date"].tolist(),
                "fund_indexed": f_nav["indexed"].round(2).tolist(),
                "bench_indexed": n100["indexed"].round(2).tolist(),
            })
            return

        if parsed.path == "/api/investors":
            df_tx = pd.read_csv(DATA_DIR / "08_investor_transactions.csv")
            self._send_json({
                "transactions": df_tx[["transaction_date", "transaction_type", "amount_inr", "state", "city_tier", "age_group"]].to_dict(orient="records")
            })
            return

        if parsed.path == "/api/trends":
            df_sip = pd.read_csv(DATA_DIR / "04_monthly_sip_inflows.csv").sort_values("month")
            df_cat = pd.read_csv(DATA_DIR / "05_category_inflows.csv")
            df_bench = pd.read_csv(DATA_DIR / "10_benchmark_indices.csv")
            n50 = df_bench[df_bench["index_name"] == "NIFTY50"].copy()
            n50["month"] = n50["date"].str.slice(0, 7)
            n50_m = n50.groupby("month", as_index=False)["close_value"].mean()
            dual = df_sip.merge(n50_m, on="month", how="inner")
            # Early year-over-year values are undefined; keep them as JSON nulls.
            dual = dual.astype(object).where(pd.notna(dual), None)
            self._send_json({
                "dual": dual.to_dict(orient="records"),
                "category_inflows": df_cat.to_dict(orient="records"),
            })
            return

        super().do_GET()


def main():
    """Run this module as a command-line entry point."""
    parser = argparse.ArgumentParser(description="Run the Bluestock mutual fund dashboard server.")
    parser.add_argument("--port", type=int, default=8505, help="Local HTTP port (default: 8505).")
    port = parser.parse_args().port
    server = HTTPServer(("127.0.0.1", port), DashboardHandler)
    print(f"Bluestock Interactive Dashboard running at http://127.0.0.1:{port}/index.html", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
