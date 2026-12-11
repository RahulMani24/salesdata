
import json
import smtplib
from pathlib import Path
from email.message import EmailMessage


ROOT = Path(__file__).resolve().parent
MAIL_CONFIG = ROOT / "json" / "mail.json"


def send_sales_summary_email(
    bills,
    gross,
    returns_value,
    net,
    total_records
):
    config = json.loads(
        MAIL_CONFIG.read_text(encoding="utf-8")
    )

    if not config.get("enabled"):
        raise ValueError("Email sending is disabled in json/mail.json")

    msg = EmailMessage()
    msg["Subject"] = "Retail Sales Analytics Report"
    msg["From"] = config["sender_email"]
    msg["To"] = config["receiver_email"]

    msg.set_content(f"""
RETAIL SALES ANALYTICS REPORT

Total Records : {total_records}
Total Bills   : {bills}

Gross Revenue : Rs. {gross:,.2f}
Return Value  : Rs. {returns_value:,.2f}
Net Revenue   : Rs. {net:,.2f}

This report was generated from the Retail Sales Dashboard.
""")

    with smtplib.SMTP(
        config["smtp_server"],
        config["smtp_port"],
        timeout=20
    ) as server:

        server.starttls()

        server.login(
            config["sender_email"],
            config["app_password"].replace(" ", "")
        )

        server.send_message(msg)

    return True
