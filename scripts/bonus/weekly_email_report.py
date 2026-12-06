"""
weekly_email_report.py - Bonus B5: Automated Weekly HTML Email Performance Summary.
Generates a clean HTML report (reports/weekly_performance_email.html) and provides an SMTP sender.
"""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"


def generate_html_summary() -> Path:
    df_score = pd.read_csv(DATA_DIR / "fund_scorecard.csv").head(5)
    df_var = pd.read_csv(DATA_DIR / "var_cvar_report.csv").head(3)

    rows_html = ""
    for _, r in df_score.iterrows():
        rows_html += (
            f"<tr><td>#{int(r['overall_rank'])}</td>"
            f"<td>{r['scheme_name']}</td>"
            f"<td>{r['cagr_3yr_pct']:.2f}%</td>"
            f"<td>{r['sharpe_ratio']:.2f}</td>"
            f"<td><b>{r['composite_score']:.2f}</b></td></tr>"
        )

    var_html = "".join(
        f"<li><b>{r['scheme_name']}</b>: 95% Daily VaR = {r['var_95_daily_pct']:.3f}% (CVaR: {r['cvar_95_daily_pct']:.3f}%)</li>"
        for _, r in df_var.iterrows()
    )

    html = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><style>
body {{ font-family: 'Segoe UI', Arial, sans-serif; background: #F1F5F9; padding: 20px; color: #0F172A; }}
.container {{ max-width: 720px; margin: auto; background: #FFFFFF; border-radius: 8px; overflow: hidden; border: 1px solid #CBD5E1; }}
.header {{ background: #0A2540; color: #FFFFFF; padding: 20px 24px; border-bottom: 4px solid #F59E0B; }}
.content {{ padding: 22px 24px; }}
table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 13px; }}
th {{ background: #1B4F72; color: #FFFFFF; padding: 8px; text-align: left; }}
td {{ padding: 8px; border-bottom: 1px solid #E2E8F0; }}
.footer {{ background: #F8FAFC; padding: 12px 24px; font-size: 11px; color: #64748B; }}
</style></head>
<body>
<div class="container">
  <div class="header">
    <h2 style="margin:0;">Bluestock Fintech — Weekly Mutual Fund Summary</h2>
    <p style="margin:4px 0 0;color:#CBD5E1;font-size:13px;">Automated Performance & Risk Digest</p>
  </div>
  <div class="content">
    <p><b>Industry Snapshot:</b> Total AUM: <b>₹81.00 Lakh Cr</b> | Latest Monthly SIP: <b>₹31,002 Cr</b> | Active Folios: <b>26.12 Cr</b></p>
    <h3 style="color:#0A2540;">Top 5 Schemes by Composite Scorecard</h3>
    <table>
      <tr><th>Rank</th><th>Scheme Name</th><th>3Y CAGR</th><th>Sharpe</th><th>Score</th></tr>
      {rows_html}
    </table>
    <h3 style="color:#C0392B;margin-top:18px;">Tail-Risk Watchlist (Highest 95% Daily VaR)</h3>
    <ul>{var_html}</ul>
  </div>
  <div class="footer">Generated automatically by Bluestock MF Analytics Platform • Educational & Analytical Use Only</div>
</div>
</body></html>"""

    out_path = REPORT_DIR / "weekly_performance_email.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"[+] Generated weekly HTML email report: {out_path}")
    return out_path


def send_email(html_path: Path, recipient: str):
    smtp_user = os.getenv("BLUESTOCK_SMTP_USER")
    smtp_pass = os.getenv("BLUESTOCK_SMTP_PASS")
    if not smtp_user or not smtp_pass:
        print("[INFO] SMTP credentials not set; skipping live email send (HTML report saved locally).")
        return
    msg = MIMEMultipart("alternative")
    msg["Subject"] = "Bluestock Fintech: Weekly Mutual Fund Performance Summary"
    msg["From"] = smtp_user
    msg["To"] = recipient
    msg.attach(MIMEText(html_path.read_text(encoding="utf-8"), "html"))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(smtp_user, smtp_pass)
        server.sendmail(smtp_user, recipient, msg.as_string())


if __name__ == "__main__":
    p = generate_html_summary()
    send_email(p, "stakeholders@bluestock.in")
