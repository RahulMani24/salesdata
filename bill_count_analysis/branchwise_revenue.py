from utils import load_sales_data, display_dataframe
from bill_count_analysis.execution_monitor import track_run

with track_run(__file__) as run:
    df = load_sales_data(); run["rows"] = len(df)
    result = (df.groupby("Branch", as_index=False)
              .agg(Total_Revenue=("Revenue", "sum"))
              .sort_values("Total_Revenue", ascending=False))
    result["Ranking"] = result["Total_Revenue"].rank(method="dense", ascending=False).astype(int)
    display_dataframe(result, "BRANCH-WISE REVENUE AND RANKING")

