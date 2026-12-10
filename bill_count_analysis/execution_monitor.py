import json
import smtplib
import traceback
from contextlib import contextmanager
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from time import perf_counter

BASE_DIR = Path(__file__).resolve().parent
LOG_FILE = BASE_DIR / "execution_logs.json"


def _read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def _send_email(record):
    settings = _read_json(BASE_DIR / "mail.json", {})
    if not settings.get("enabled", False):
        print("Email disabled. Update mail.json to enable Gmail reports.")
        return
    required = ["sender_email", "receiver_email", "app_password"]
    missing = [key for key in required if not settings.get(key) or "YOUR_" in str(settings.get(key))]
    if missing:
        print(f"Email not sent. Configure these mail.json fields: {', '.join(missing)}")
        return

    msg = EmailMessage()
    msg["Subject"] = f"[{record['status']}] Sales Analytics - {record['file_name']}"
    msg["From"] = settings["sender_email"]
    msg["To"] = settings["receiver_email"]
    msg.set_content(
        "Sales Analytics Execution Report\n\n"
        f"File: {record['file_name']}\n"
        f"Start time: {record['start_time']}\n"
        f"End time: {record['end_time']}\n"
        f"Runtime: {record['runtime_seconds']} seconds\n"
        f"Rows processed: {record['rows_processed']}\n"
        f"Execution date/time: {record['execution_datetime']}\n"
        f"Status: {record['status']}\n"
        f"Error: {record.get('error') or 'None'}\n"
    )
    with smtplib.SMTP(settings.get("smtp_server", "smtp.gmail.com"), int(settings.get("smtp_port", 587))) as server:
        server.starttls()
        server.login(settings["sender_email"], settings["app_password"].replace(" ", ""))
        server.send_message(msg)
    print(f"Execution report emailed to {settings['receiver_email']}")



def record_execution(
    file_name,
    start_time,
    rows,
    status,
    error=None
):
    import json
    from datetime import datetime
    from pathlib import Path

    end_time = datetime.now().astimezone()

    record = {
        "file_name": file_name,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "runtime_seconds": round(
            (end_time - start_time).total_seconds(), 3
        ),
        "number_of_rows": rows,
        "execution_datetime": end_time.isoformat(),
        "status": status,
        "error": error
    }

    log_file = (
        Path(__file__).resolve().parent
        / "execution_history.json"
    )

    logs = []

    if log_file.exists():
        try:
            data = json.loads(
                log_file.read_text(encoding="utf-8")
            )

            if isinstance(data, list):
                logs = data

            elif isinstance(data, dict):
                logs = data.get("executions", [])

            if not isinstance(logs, list):
                logs = []

        except (json.JSONDecodeError, OSError):
            logs = []

    logs.append(record)

    log_file.write_text(
        json.dumps(logs, indent=4),
        encoding="utf-8"
    )



@contextmanager
def track_run(file_name, send_email=True):
    start = datetime.now().astimezone()
    record_execution._timer = perf_counter()
    tracker = {"rows": 0}
    try:
        yield tracker
    except Exception as exc:
        if send_email:
            record_execution(Path(file_name).name, start, tracker["rows"], "FAILED", traceback.format_exc())
        raise
    else:
        if send_email:
            record_execution(Path(file_name).name, start, tracker["rows"], "SUCCESS")

