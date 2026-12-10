
import json
import os
import smtplib
import html

from pathlib import Path
from email.message import EmailMessage

import mysql.connector
import pandas as pd
from tabulate import tabulate


BASE_DIR = Path(__file__).resolve().parent


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

def load_config():
    path = BASE_DIR / "config.json"

    if not path.exists():
        raise FileNotFoundError(
            "config.json not found. Create it using config.example.json."
        )

    return json.loads(path.read_text(encoding="utf-8"))


def get_db_connection():
    return mysql.connector.connect(**load_config())


# ==================================================
# EXECUTION METRICS
# ==================================================

def record_data_load(row_count):
    """
    Record the number of rows loaded by the current module.
    Each module runs as a separate Python process.
    """

    metrics_file = os.environ.get("SALES_METRICS_FILE")

    if not metrics_file:
        return

    path = Path(metrics_file)

    metrics = {
        "rows_loaded": int(row_count),
        "data_load_count": 1
    }

    path.write_text(
        json.dumps(metrics, indent=4),
        encoding="utf-8"
    )


# ==================================================
# LOAD SALES DATA
# ==================================================

def load_sales_data():
    """Load sales data from MySQL and process it using Pandas."""

    connection = get_db_connection()

    try:
        df = pd.read_sql(
            "SELECT * FROM sales_data",
            connection
        )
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
        "Payment_Method"
    ]

    missing = [
        column for column in required
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"sales_data is missing required columns: {missing}"
        )

    df["Order_Date"] = pd.to_datetime(
        df["Order_Date"],
        errors="coerce"
    )

    for column in [
        "Quantity",
        "Unit_Price",
        "Revenue",
        "Return_Quantity"
    ]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        ).fillna(0)

    df["Return_Value"] = (
        df["Return_Quantity"] * df["Unit_Price"]
    )

    df["Net_Revenue"] = (
        df["Revenue"] - df["Return_Value"]
    )

    df["Bill_Status"] = "No Return"

    df.loc[
        df["Return_Quantity"] >= df["Quantity"],
        "Bill_Status"
    ] = "Full Return"

    df.loc[
        (df["Return_Quantity"] > 0) &
        (df["Return_Quantity"] < df["Quantity"]),
        "Bill_Status"
    ] = "Partial Return"

    df["Month"] = (
        df["Order_Date"].dt.to_period("M").astype(str)
    )

    return df


# ==================================================
# DISPLAY DATAFRAME
# ==================================================

def display_dataframe(df, title="Analysis Results"):

    print(f"\n{title}")

    if df.empty:
        print("No records found.")
    else:
        print(
            tabulate(
                df,
                headers="keys",
                tablefmt="grid",
                showindex=False,
                floatfmt=".2f"
            )
        )

    print(f"\nRows in result: {len(df):,}")


# ==================================================
# HTML EMAIL REPORT
# ==================================================

def send_execution_report(summary):

    mail_path = BASE_DIR / "mail.json"

    if not mail_path.exists():
        raise FileNotFoundError("mail.json not found.")

    config = json.loads(
        mail_path.read_text(encoding="utf-8")
    )

    if not config.get("enabled"):
        raise ValueError("Gmail is disabled in mail.json")

    project_status = summary["status"]

    status_color = (
        "#16a36a"
        if project_status == "SUCCESS"
        else "#e05260"
    )

    modules = summary["modules"]

    module_rows = ""

    for index, module in enumerate(modules, start=1):

        module_status = module["status"]

        module_color = (
            "#16a36a"
            if module_status == "SUCCESS"
            else "#e05260"
        )

        module_rows += f"""
        <tr>
            <td>{index}. {html.escape(module['file_name'])}</td>
            <td>{html.escape(module['start_time'])}</td>
            <td>{html.escape(module['end_time'])}</td>
            <td>{module['runtime_seconds']:.3f} sec</td>
            <td style="color:{module_color};font-weight:bold;">
                {module_status}
            </td>
            <td>{module.get('rows_loaded', 0):,}</td>
            <td>{module.get('data_load_count', 0)}</td>
            <td>{html.escape(module.get('error') or 'No error')}</td>
        </tr>
        """

    html_body = f"""
    <!DOCTYPE html>
    <html>
    <body style="
        margin:0;
        padding:25px;
        background:#080f1c;
        color:#e5edf8;
        font-family:Arial,Helvetica,sans-serif;
    ">

    <div style="
        max-width:1100px;
        margin:auto;
        background:#111c2d;
        border:1px solid #263a55;
        border-radius:12px;
        padding:25px;
    ">

        <h1 style="color:#ffffff;margin-bottom:5px;">
            BILLING ANALYTICS
        </h1>

        <p style="color:#94a9c5;">
            Project Execution Report
        </p>

        <div style="
            background:{status_color};
            padding:14px;
            border-radius:8px;
            text-align:center;
            font-size:22px;
            font-weight:bold;
            color:white;
        ">
            {project_status}
        </div>

        <h2 style="color:#ffffff;">
            Project Execution Summary
        </h2>

        <table width="100%" cellpadding="10"
        style="border-collapse:collapse;color:#e5edf8;">

            <tr style="background:#25364d;">
                <td><b>Project Start Time</b></td>
                <td>{html.escape(summary['start_time'])}</td>
            </tr>

            <tr>
                <td><b>Project End Time</b></td>
                <td>{html.escape(summary['end_time'])}</td>
            </tr>

            <tr style="background:#25364d;">
                <td><b>Total Execution Duration</b></td>
                <td>{summary['runtime_seconds']:.3f} seconds</td>
            </tr>

        </table>

        <h2 style="color:#ffffff;">
            Execution Information
        </h2>

        <table width="100%" cellpadding="12"
        style="border-collapse:collapse;text-align:center;">

            <tr style="background:#25364d;color:#ffffff;">
                <th>Total Modules</th>
                <th style="color:#42d392;">Successful</th>
                <th style="color:#ff7181;">Failed</th>
            </tr>

            <tr style="background:#1a2a40;">
                <td>{summary['total_modules']}</td>
                <td>{summary['successful_modules']}</td>
                <td>{summary['failed_modules']}</td>
            </tr>

        </table>

        <h2 style="color:#ffffff;">
            Individual Module Execution Details
        </h2>

        <div style="overflow-x:auto;">

        <table width="100%" cellpadding="9"
        style="
            border-collapse:collapse;
            font-size:12px;
            color:#e5edf8;
        ">

            <tr style="background:#25364d;color:#ffffff;">
                <th>Module</th>
                <th>Start Time</th>
                <th>End Time</th>
                <th>Runtime</th>
                <th>Status</th>
                <th>Rows Loaded</th>
                <th>Data Load Count</th>
                <th>Error</th>
            </tr>

            {module_rows}

        </table>

        </div>

        <p style="
            margin-top:25px;
            color:#94a9c5;
            font-size:12px;
            text-align:center;
        ">
            Automatically generated by Sales Analytics Execution System.
        </p>

    </div>
    </body>
    </html>
    """

    message = EmailMessage()

    message["Subject"] = (
        f"Billing Analytics - {project_status}"
    )

    message["From"] = config["sender_email"]
    message["To"] = config["receiver_email"]

    message.set_content(
        "Your email client does not support HTML. "
        "Please open this email in an HTML-compatible client."
    )

    message.add_alternative(
        html_body,
        subtype="html"
    )

    with smtplib.SMTP(
        config["smtp_server"],
        int(config["smtp_port"])
    ) as server:

        server.starttls()

        server.login(
            config["sender_email"],
            config["app_password"].replace(" ", "")
        )

        server.send_message(message)

    return True
