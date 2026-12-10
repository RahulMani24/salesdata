from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from utils import load_sales_data
from bill_count_analysis.execution_monitor import track_run

BASE = Path(__file__).resolve().parent
OUT = BASE / "visualizations"
OUT.mkdir(exist_ok=True)

with track_run(__file__) as run:
    df = load_sales_data(); run["rows"] = len(df)
    plt.style.use("dark_background")

    def save(fig, name):
        fig.tight_layout(); fig.savefig(OUT / name, dpi=180, bbox_inches="tight"); plt.close(fig)

    daily = df.groupby("Order_Date", as_index=False)["Revenue"].sum()
    fig, ax = plt.subplots(figsize=(12, 5)); ax.plot(daily["Order_Date"], daily["Revenue"], marker="o"); ax.set_title("Date-wise Revenue"); ax.set_xlabel("Date"); ax.set_ylabel("Revenue (â‚¹)"); ax.tick_params(axis="x", rotation=45); save(fig, "datewise_revenue.png")

    branch = df.groupby("Branch", as_index=False)["Revenue"].sum().sort_values("Revenue", ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5)); ax.bar(branch["Branch"], branch["Revenue"]); ax.set_title("Branch-wise Revenue"); ax.set_ylabel("Revenue (â‚¹)"); save(fig, "branchwise_revenue.png")

    returns = df[df["Return_Quantity"] > 0].groupby(["Order_Date", "Branch"], as_index=False)["Return_Value"].sum()
    if not returns.empty:
        top = returns.loc[returns.groupby("Order_Date")["Return_Value"].idxmax()].sort_values("Order_Date")
        fig, ax = plt.subplots(figsize=(12, 5)); ax.bar(top["Order_Date"].astype(str), top["Return_Value"]); ax.set_title("Highest Sales Return by Date"); ax.tick_params(axis="x", rotation=90); save(fig, "highest_sales_return.png")

    total = df["Order_ID"].nunique()
    fig, ax = plt.subplots(figsize=(6, 4)); ax.text(.5, .5, f"{total:,}", ha="center", va="center", fontsize=38); ax.set_title("Total Bill Count"); ax.axis("off"); save(fig, "total_bill_count.png")

    daily_bills = df.groupby("Order_Date")["Order_ID"].nunique()
    fig, ax = plt.subplots(figsize=(12, 5)); ax.plot(daily_bills.index, daily_bills.values, marker="o"); ax.set_title("Date-wise Bill Count"); ax.tick_params(axis="x", rotation=45); save(fig, "datewise_bill_count.png")

    branch_bills = df.groupby("Branch")["Order_ID"].nunique().sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(9, 5)); ax.bar(branch_bills.index, branch_bills.values); ax.set_title("Branch-wise Bill Count"); save(fig, "branchwise_bill_count.png")

    month_bills = df.groupby("Month")["Order_ID"].nunique()
    fig, ax = plt.subplots(figsize=(8, 5)); ax.bar(month_bills.index, month_bills.values); ax.set_title("Month-wise Bill Count"); save(fig, "monthwise_bill_count.png")

    status = df.groupby("Bill_Status")["Order_ID"].nunique()
    fig, ax = plt.subplots(figsize=(7, 6)); ax.pie(status.values, labels=status.index, autopct="%1.1f%%", startangle=90); ax.set_title("Status-wise Bill Count"); save(fig, "statuswise_bill_count.png")

    print(f"\n8 visualization outputs saved in: {OUT}")

