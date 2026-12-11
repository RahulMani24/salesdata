import os
import json
import logging
import subprocess
import sys


from datetime import datetime
from pathlib import Path
from time import perf_counter

from utils import send_execution_report


# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

# Log directory
LOG_DIR = BASE_DIR / "log"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# JSON directory
JSON_DIR = BASE_DIR / "json"
JSON_DIR.mkdir(parents=True, exist_ok=True)

# Log files
LOG_FILE = LOG_DIR / "billing_execution.log"
JSON_LOG = JSON_DIR / "execution_logs.json"


# ==================================================
# LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    filename=str(LOG_FILE),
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

    # --------------------------------------------------
    # EXECUTE EACH ANALYSIS MODULE
    # --------------------------------------------------

    for index, module in enumerate(modules, start=1):

        file_path = BASE_DIR / module

        file_start = datetime.now().astimezone()
        timer = perf_counter()

        module_name = ".".join(
            Path(module).with_suffix("").parts
        )

        metrics_file = LOG_DIR / f"module_metrics_{index}.json"

        # Remove previous execution metrics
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
        stdout_output = ""
        stderr_output = ""

        print(f"\nRunning: {module}")

        try:

            if not file_path.exists():
                raise FileNotFoundError(
                    f"Python file not found: {module}"
                )

            result = subprocess.run(
                [sys.executable, "-m", module_name],
                cwd=str(BASE_DIR),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env
            )

            stdout_output = result.stdout.strip()
            stderr_output = result.stderr.strip()

            if result.returncode != 0:

                status = "FAILED"

                error_message = (
                    stderr_output
                    or stdout_output
                    or "Unknown execution error"
                )

            else:

                status = "SUCCESS"

                if stdout_output:
                    print(stdout_output)

                if stderr_output:
                    print(stderr_output)

        except Exception as error:

            status = "FAILED"
            error_message = str(error)

        # --------------------------------------------------
        # EXECUTION TIME
        # --------------------------------------------------

        file_end = datetime.now().astimezone()

        runtime = round(
            perf_counter() - timer,
            3
        )

        # --------------------------------------------------
        # READ MODULE METRICS
        # --------------------------------------------------

        rows_loaded = 0
        data_load_count = 0

        if metrics_file.exists():

            try:

                metrics = json.loads(
                    metrics_file.read_text(
                        encoding="utf-8"
                    )
                )

                rows_loaded = metrics.get(
                    "rows_loaded", 0
                )

                data_load_count = metrics.get(
                    "data_load_count", 0
                )

            except (json.JSONDecodeError, OSError) as error:

                logging.warning(
                    "Could not read metrics for %s: %s",
                    module,
                    error
                )

        # --------------------------------------------------
        # MODULE EXECUTION RECORD
        # --------------------------------------------------

        record = {
            "module_number": index,
            "file_name": module,
            "module_name": module_name,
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

        # --------------------------------------------------
        # MODULE STATUS
        # --------------------------------------------------

        if status == "SUCCESS":

            print(f"SUCCESS: {module}")
            print(f"Runtime: {runtime} seconds")
            print(f"Rows loaded: {rows_loaded}")
            print(f"Data load count: {data_load_count}")

            logging.info(
                "%s completed successfully in %s seconds.",
                module,
                runtime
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

    # --------------------------------------------------
    # TOTAL METRICS
    # --------------------------------------------------

    total_rows_loaded = sum(
        item["rows_loaded"]
        for item in execution_results
    )

    total_data_load_count = sum(
        item["data_load_count"]
        for item in execution_results
    )

    # --------------------------------------------------
    # FINAL JSON REPORT
    # --------------------------------------------------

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

        "total_rows_loaded": total_rows_loaded,

        "total_data_load_count": total_data_load_count,

        "modules": execution_results
    }

    # Save complete execution report
    JSON_LOG.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    logging.info(
        "Project execution completed with status: %s",
        project_status
    )

    # ==================================================
    # PROJECT EXECUTION SUMMARY
    # ==================================================

    print("\n" + "=" * 55)
    print("             EXECUTION SUMMARY")
    print("=" * 55)

    print("Project Status:", project_status)

    print("Total Modules:", len(modules))

    print("Executed Modules:", len(execution_results))

    print("Successful Modules:", successful_modules)

    print("Failed Modules:", failed_modules)

    print("Total Rows Loaded:", total_rows_loaded)

    print("Total Data Loads:", total_data_load_count)

    print("Total Runtime:", total_runtime, "seconds")

    print("\nJSON Report:", JSON_LOG)

    print("Log File:", LOG_FILE)

    # ==================================================
    # SEND HTML EMAIL REPORT
    # ==================================================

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

    try:

        success = main()

        if not success:
            sys.exit(1)

    except Exception:

        logging.exception(
            "Critical error during project execution."
        )

        print("\nCRITICAL ERROR: Check billing_execution.log")

        sys.exit(1)
