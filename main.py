
import logging
import subprocess
import os
import sys
import json

from datetime import datetime
from pathlib import Path
from time import perf_counter

from utils import send_execution_report


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

LOG_DIR = BASE_DIR / "log"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR /"log"/"billing_execution.log"
JSON_LOG = BASE_DIR /"json"/"execution_logs.json"


# ==================================================
# LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
    force=True
)


# ==================================================
# ANALYSIS MODULES
# ==================================================

modules = [
    "bill_count_analysis/datewise_revenue.py",
    "bill_count_analysis/branchwise_revenue.py",
    "bill_count_analysis/highest_sales_return.py",
    "bill_count_analysis/total_bill_count.py",
    "bill_count_analysis/branch_wise_bill_count.py",
    "bill_count_analysis/month_wise_bill_count.py",
    "bill_count_analysis/status_wise_bill_count.py",
    "bill_count_analysis/date_wise_bill_count.py",
    "bill_count_analysis/sales_visualization.py"
]


# ==================================================
# MAIN FUNCTION
# ==================================================

def main():

    start_time = datetime.now().astimezone()
    overall_start = perf_counter()

    execution_results = []

    print("\n" + "=" * 55)
    print("       SALES ANALYTICS EXECUTION STARTED")
    print("=" * 55)

    logging.info("Sales Analytics execution started.")

    for index, module in enumerate(modules, start=1):

        file_path = BASE_DIR / module

        file_start = datetime.now().astimezone()
        timer = perf_counter()

        module_name = ".".join(
            Path(module).with_suffix("").parts
        )

        metrics_file = LOG_DIR / f"module_metrics_{index}.json"

        # Remove old metrics so previous runs are not reused.
        if metrics_file.exists():
            metrics_file.unlink()

        env = os.environ.copy()

        env["PYTHONPATH"] = (
            str(BASE_DIR)
            + os.pathsep
            + env.get("PYTHONPATH", "")
        )

        env["SALES_METRICS_FILE"] = str(metrics_file)

        error_message = ""

        print(f"\nRunning: {module}")

        try:

            if not file_path.exists():
                raise FileNotFoundError(
                    f"Python file not found: {module}"
                )

            result = subprocess.run(
                [sys.executable, "-m", module_name],
                cwd=BASE_DIR,
                capture_output=True,
                text=True,
                env=env
            )

            if result.returncode != 0:

                status = "FAILED"

                error_message = (
                    result.stderr.strip()
                    or result.stdout.strip()
                    or "Unknown execution error"
                )

            else:
                status = "SUCCESS"

                if result.stdout:
                    print(result.stdout)

        except Exception as error:

            status = "FAILED"
            error_message = str(error)

        file_end = datetime.now().astimezone()

        runtime = round(
            perf_counter() - timer,
            3
        )

        # Read metrics recorded by utils.py.
        rows_loaded = 0
        data_load_count = 0

        if metrics_file.exists():

            try:
                metrics = json.loads(
                    metrics_file.read_text(encoding="utf-8")
                )

                rows_loaded = metrics.get("rows_loaded", 0)
                data_load_count = metrics.get(
                    "data_load_count", 0
                )

            except (json.JSONDecodeError, OSError) as error:
                logging.warning(
                    "Could not read metrics for %s: %s",
                    module,
                    error
                )

        record = {
            "file_name": module,
            "start_time": file_start.isoformat(),
            "end_time": file_end.isoformat(),
            "runtime_seconds": runtime,
            "status": status,
            "execution_datetime": file_end.isoformat(),
            "rows_loaded": rows_loaded,
            "data_load_count": data_load_count,
            "error": error_message
        }

        execution_results.append(record)

        if status == "SUCCESS":

            print(f"SUCCESS: {module}")
            print(f"Runtime: {runtime} seconds")
            print(f"Rows loaded: {rows_loaded}")

            logging.info(
                "%s completed successfully.",
                module
            )

        else:

            print(f"FAILED: {module}")
            print(error_message)

            logging.error(
                "%s failed:\n%s",
                module,
                error_message
            )

    # ==================================================
    # PROJECT EXECUTION SUMMARY
    # ==================================================

    end_time = datetime.now().astimezone()

    total_runtime = round(
        perf_counter() - overall_start,
        3
    )

    successful_modules = sum(
        1 for item in execution_results
        if item["status"] == "SUCCESS"
    )

    failed_modules = sum(
        1 for item in execution_results
        if item["status"] == "FAILED"
    )

    project_status = (
        "SUCCESS"
        if failed_modules == 0
        else "FAILED"
    )

    summary = {
        "project": "Billing Analytics",
        "status": project_status,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "runtime_seconds": total_runtime,
        "execution_datetime": end_time.isoformat(),
        "total_modules": len(modules),
        "modules_executed": len(execution_results),
        "successful_modules": successful_modules,
        "failed_modules": failed_modules,
        "modules": execution_results
    }

    # Save complete execution report.
    JSON_LOG.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    # ==================================================
    # SEND HTML EMAIL REPORT
    # ==================================================

    print("\n" + "=" * 55)
    print("             EXECUTION SUMMARY")
    print("=" * 55)

    print("Project Status:", project_status)
    print("Total Modules:", len(modules))
    print("Successful Modules:", successful_modules)
    print("Failed Modules:", failed_modules)
    print("Total Runtime:", total_runtime, "seconds")

    print("\nExecution log:", JSON_LOG)
    print("Log file:", LOG_FILE)

    try:

        send_execution_report(summary)

        print("\nSUCCESS: HTML Gmail report sent!")

        logging.info(
            "HTML execution report sent successfully."
        )

    except Exception as error:

        print("\nEMAIL FAILED:", error)

        logging.exception(
            "Could not send HTML execution report."
        )

    print("\n" + "=" * 55)

    return failed_modules == 0


# ==================================================
# PROGRAM EXECUTION
# ==================================================

if __name__ == "__main__":

    success = main()

    if not success:
        sys.exit(1)
