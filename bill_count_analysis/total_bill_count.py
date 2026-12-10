import pandas as pd
from utils import load_sales_data, display_dataframe
from bill_count_analysis.execution_monitor import track_run

with track_run(__file__) as run:
    df = load_sales_data(); run["rows"] = len(df)
    result = pd.DataFrame({"Total_Bill_Count": [df["Order_ID"].nunique()]})
    display_dataframe(result, "TOTAL BILL COUNT")

