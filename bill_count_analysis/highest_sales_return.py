from utils import load_sales_data, display_dataframe
from bill_count_analysis.execution_monitor import track_run

with track_run(__file__) as run:
    df = load_sales_data(); run["rows"] = len(df)
    returned = df[df["Return_Quantity"] > 0].copy()
    grouped = (returned.groupby(["Order_Date", "Branch"], as_index=False)
               .agg(Total_Return=("Return_Value", "sum")))
    if not grouped.empty:
        max_by_date = grouped.groupby("Order_Date")["Total_Return"].transform("max")
        result = grouped[grouped["Total_Return"] == max_by_date].copy()
        result["Ranking"] = 1
        result = result.sort_values("Order_Date")
    else:
        result = grouped.assign(Ranking=[])
    display_dataframe(result, "HIGHEST SALES RETURN BY DATE AND BRANCH")

