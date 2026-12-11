import html
import json
import os
import smtplib
from email.message import EmailMessage
from pathlib import Path

import mysql.connector
import pandas as pd
from tabulate import tabulate


# ==================================================
# PROJECT PATH CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
JSON_DIR = BASE_DIR / "json"


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

def load_config():
    """Load MySQL settings from environment variables or local config.json.

    Render should use environment variables. Locally, json/config.json can
    provide the settings. Environment variables always take priority.
    """
    config_path = JSON_DIR / "config.json"
    local_config = {}

    if config_path.is_file():
        try:
            local_config = json.loads(config_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in {config_path}: {exc}") from exc

    db_config = {
        "host": os.getenv("DB_HOST") or local_config.get("host", "localhost"),
        "port": int(os.getenv("DB_PORT") or local_config.get("port", 3306)),
        "user": os.getenv("DB_USER") or local_config.get("user", ""),
        "password": os.getenv("DB_PASSWORD") or local_config.get("password", ""),
        "database": os.getenv("DB_NAME") or local_config.get("database", "salesdb"),
    }

    required = ("host", "user", "password", "database")
    missing = [key for key in required if not db_config.get(key)]
    if missing:
        raise ValueError(
            "Missing database settings: " + ", ".join(missing)
            + ". Set the required Render environment variables or create json/config.json."
        )

    return db_config


def get_db_connection():
    """Create and return a MySQL connection."""
    config = load_config()
    return mysql.connector.connect(
        **config,
        connection_timeout=15,
    )


# ==================================================
# EXECUTION METRICS
# ==================================================

def record_data_load(row_count):
    """Optionally write basic data-load metrics to a configured file."""
    metrics_file = os.getenv("SALES_METRICS_FILE")
    if not metrics_file:
        return

    path = Path(metrics_file)
    path.parent.mkdir(parents=True, exist_ok=True)

    metrics = {
        "rows_loaded": int(row_count),
        "data_load_count": 1,
    }
    path.write_text(json.dumps(metrics, indent=4), encoding="utf-8")


# ==================================================
# LOAD SALES DATA
# ==================================================

def load_sales_data():
    """Load sales_data from MySQL and add derived analysis columns."""
    connection = get_db_connection()
    try:
        df = pd.read_sql("SELECT * FROM sales_data", connection)
    finally:
        connection.close()

    record_data_load(len(df))

    if df.empty:
        return df

    required = [
        "Order_ID",
        "Order_Date",
        "Branch",
        "Product",
        "Category",
        "Quantity",
        "Unit_Price",
        "Revenue",
        "Return_Quantity",
        "Payment_Method",
    ]

    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(
            f"sales_data is missing required columns: {missing}"
        )

    df["Order_Date"] = pd.to_datetime(df["Order_Date"], errors="coerce")

    numeric_columns = [
        "Quantity",
        "Unit_Price",
        "Revenue",
        "Return_Quantity",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

    df["Return_Value"] = df["Return_Quantity"] * df["Unit_Price"]
    df["Net_Revenue"] = df["Revenue"] - df["Return_Value"]

    df["Bill_Status"] = "No Return"
    df.loc[
        df["Return_Quantity"] >= df["Quantity"], "Bill_Status"
    ] = "Full Return"
    df.loc[
        (df["Return_Quantity"] > 0)
        & (df["Return_Quantity"] < df["Quantity"]),
        "Bill_Status",
    ] = "Partial Return"

    df["Month"] = df["Order_Date"].dt.to_period("M").astype(str)
    return df


# ==================================================
# DISPLAY DATAFRAME
# ==================================================

def display_dataframe(df, title="Analysis Results"):
    print(f"\n{title}")

    if df is None or df.empty:
        print("No records found.")
        row_count = 0
    else:
        print(
            tabulate(
                df,
                headers="keys",
                tablefmt="grid",
                showindex=False,
                floatfmt=".2f",
            )
        )
        row_count = len(df)

    print(f"\nRows in result: {row_count:,}")


# ==================================================
# EMAIL CONFIGURATION
# ==================================================

def load_mail_config():
    """Load email settings from environment variables or json/mail.json.

    Email is disabled by default when no email configuration is supplied.
    """
    mail_path = JSON_DIR / "mail.json"
    local_config = {}

    if mail_path.is_file():
        try:
            local_config = json.loads(mail_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in {mail_path}: {exc}") from exc

    enabled_value = os.getenv("EMAIL_ENABLED")
    if enabled_value is not None:
        enabled = enabled_value.strip().lower() in {"1", "true", "yes", "on"}
    else:
        enabled = bool(local_config.get("enabled", False))

    if not enabled:
        return None

    config = {
        "smtp_server": os.getenv("SMTP_SERVER") or local_config.get("smtp_server", "smtp.gmail.com"),
        "smtp_port": int(os.getenv("SMTP_PORT") or local_config.get("smtp_port", 587)),
        "sender_email": os.getenv("SENDER_EMAIL") or local_config.get("sender_email", ""),
        "receiver_email": os.getenv("RECEIVER_EMAIL") or local_config.get("receiver_email", ""),
        "app_password": os.getenv("EMAIL_APP_PASSWORD") or local_config.get("app_password", ""),
    }

    required = (
        "smtp_server",
        "smtp_port",
        "sender_email",
        "receiver_email",
        "app_password",
    )
    missing = [key for key in required if not config.get(key)]
    if missing:
        raise ValueError(
            "Missing email settings: " + ", ".join(missing)
        )

    return config


# ==================================================
# HTML EMAIL REPORT
# ==================================================

def send_execution_report(summary):
    """Send the project execution summary as an HTML email."""
    config = load_mail_config()

    if config is None:
        print("EMAIL SKIPPED: Email notifications are disabled.")
        return False

    project_status = str(summary.get("status", "UNKNOWN"))
    status_color = "#16a36a" if project_status == "SUCCESS" else "#e05260"
    modules = summary.get("modules", [])
    module_rows = ""

    for index, module in enumerate(modules, start=1):
        module_status = str(module.get("status", "UNKNOWN"))
        module_color = "#16a36a" if module_status == "SUCCESS" else "#e05260"
        module_rows += f"""
        <tr>
            <td>{index}. {html.escape(str(module.get('file_name', '')))}</td>
            <td>{html.escape(str(module.get('start_time', '')))}</td>
            <td>{html.escape(str(module.get('end_time', '')))}</td>
            <td>{float(module.get('runtime_seconds', 0)):.3f} sec</td>
            <td style="color:{module_color};font-weight:bold;">
                {html.escape(module_status)}
            </td>
            <td>{int(module.get('rows_loaded', 0)):,}</td>
            <td>{int(module.get('data_load_count', 0))}</td>
            <td>{html.escape(str(module.get('error') or 'No error'))}</td>
        </tr>
        """

    html_body = f"""
    <!DOCTYPE html>
    <html>
    <body style="margin:0;padding:25px;background:#080f1c;color:#e5edf8;font-family:Arial,Helvetica,sans-serif;">
      <div style="max-width:1100px;margin:auto;background:#111c2d;border:1px solid #263a55;border-radius:12px;padding:25px;">
        <h1 style="color:#ffffff;margin-bottom:5px;">BILLING ANALYTICS</h1>
        <p style="color:#94a9c5;">Project Execution Report</p>
        <div style="background:{status_color};padding:14px;border-radius:8px;text-align:center;font-size:22px;font-weight:bold;color:white;">
          {html.escape(project_status)}
        </div>
        <h2 style="color:#ffffff;">Project Execution Summary</h2>
        <table width="100%" cellpadding="10" style="border-collapse:collapse;color:#e5edf8;">
          <tr style="background:#25364d;"><td><b>Project Start Time</b></td><td>{html.escape(str(summary.get('start_time', '')))}</td></tr>
          <tr><td><b>Project End Time</b></td><td>{html.escape(str(summary.get('end_time', '')))}</td></tr>
          <tr style="background:#25364d;"><td><b>Total Execution Duration</b></td><td>{float(summary.get('runtime_seconds', 0)):.3f} seconds</td></tr>
        </table>
        <h2 style="color:#ffffff;">Execution Information</h2>
        <table width="100%" cellpadding="12" style="border-collapse:collapse;text-align:center;">
          <tr style="background:#25364d;color:#ffffff;"><th>Total Modules</th><th style="color:#42d392;">Successful</th><th style="color:#ff7181;">Failed</th></tr>
          <tr style="background:#1a2a40;"><td>{int(summary.get('total_modules', len(modules)))}</td><td>{int(summary.get('successful_modules', 0))}</td><td>{int(summary.get('failed_modules', 0))}</td></tr>
        </table>
        <h2 style="color:#ffffff;">Individual Module Execution Details</h2>
        <div style="overflow-x:auto;">
          <table width="100%" cellpadding="9" style="border-collapse:collapse;font-size:12px;color:#e5edf8;">
            <tr style="background:#25364d;color:#ffffff;"><th>Module</th><th>Start Time</th><th>End Time</th><th>Runtime</th><th>Status</th><th>Rows Loaded</th><th>Data Load Count</th><th>Error</th></tr>
            {module_rows}
          </table>
        </div>
        <p style="margin-top:25px;color:#94a9c5;font-size:12px;text-align:center;">Automatically generated by Sales Analytics Execution System.</p>
      </div>
    </body>
    </html>
    """

    message = EmailMessage()
    message["Subject"] = f"Billing Analytics - {project_status}"
    message["From"] = config["sender_email"]
    message["To"] = config["receiver_email"]
    message.set_content(
        "Your email client does not support HTML. "
        "Please open this email in an HTML-compatible client."
    )
    message.add_alternative(html_body, subtype="html")

    with smtplib.SMTP(
        config["smtp_server"], int(config["smtp_port"]), timeout=30
    ) as server:
        server.starttls()
        server.login(
            config["sender_email"],
            config["app_password"].replace(" ", ""),
        )
        server.send_message(message)

    print("SUCCESS: HTML email report sent!")
    return True
