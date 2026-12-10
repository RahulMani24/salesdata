import pandas as pd
from utils import load_sales_data, display_dataframe
from bill_count_analysis.execution_monitor import track_run

with track_run(__file__) as run:
    df = load_sales_data(); run["rows"] = len(df)
    result = df.groupby("Branch", as_index=False).agg(Bill_Count=("Order_ID", "nunique")).sort_values("Bill_Count", ascending=False)
    display_dataframe(result, "BRANCH-WISE BILL COUNT")

