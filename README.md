# Retail Sales & Billing Analytics — Pandas Edition

This version loads raw records from MySQL once using `pd.read_sql("SELECT * FROM sales_data", connection)`. All analysis (grouping, sums, counts, ranking, return calculations and charts) is performed with Pandas DataFrames.

## 1. Install

```powershell
py -m pip install -r requirements.txt
```

## 2. Configure MySQL

Create `SalesDB` and a table named `sales_data` with these columns: `Order_ID`, `Order_Date`, `Branch`, `Product`, `Category`, `Quantity`, `Unit_Price`, `Revenue`, `Return_Quantity`, `Payment_Method`.

Copy `config.example.json` to `config.json`, then enter your MySQL password. Keep `config.json` private; it is ignored by Git.

## 3. Configure Gmail reports

1. Enable 2-Step Verification on the Gmail account used to send reports.
2. Create a Google App Password from Google Account security settings (not your normal Gmail password).
3. Put sender Gmail, receiver Gmail and the 16-character App Password in `mail.json`.
4. Change `enabled` to `true`.
5. Keep `mail.json` private; it is ignored by Git.

Each standalone Python analysis file writes one entry to `execution_logs.json` and attempts to send one Gmail report with start/end time, runtime, source row count, execution datetime, status and error details. Email delivery requires internet access and valid Gmail SMTP credentials. If email fails, the local JSON log is still saved.

The Streamlit dashboard logs one execution per browser session (not on every filter-triggered rerun), to avoid sending repeated emails whenever a user changes a filter. Restart the browser session to create a new dashboard-run log.

## 4. Run analyses

```powershell
py datewise_revenue.py
py branchwise_revenue.py
py highest_sales_return.py
py bill_count_analysis/total_bill_count.py
py bill_count_analysis/date_wise_bill_count.py
py bill_count_analysis/branch_wise_bill_count.py
py bill_count_analysis/month_wise_bill_count.py
py bill_count_analysis/status_wise_bill_count.py
py sales_visualization.py
```

## 5. Run dashboard

```powershell
py -m streamlit run dashboard/app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Important

- The analytics code expects the MySQL table name `sales_data`. Your earlier scripts mixed `sales` and `sales_data`; this version standardizes on `sales_data`.
- `rows_processed` means the number of raw source rows loaded for that script, not the number of grouped output rows.
- The dashboard uses Pandas for all calculations; MySQL is only the raw-data source.
- Do not commit Gmail App Passwords or database passwords to GitHub.
