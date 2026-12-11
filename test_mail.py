
import json
import smtplib
from pathlib import Path
from email.message import EmailMessage

BASE_DIR = Path(__file__).resolve().parent

config = json.loads(
    (BASE_DIR / "json" / "mail.json").read_text(encoding="utf-8")
)

if not config.get("enabled"):
    raise ValueError("Gmail is disabled in mail.json")

msg = EmailMessage()
msg["Subject"] = "Sales Analytics Gmail Test"
msg["From"] = config["sender_email"]
msg["To"] = config["receiver_email"]

msg.set_content("Gmail SMTP test successful!")

try:
    with smtplib.SMTP(
        config["smtp_server"],
        config["smtp_port"]
    ) as server:

        server.starttls()

        server.login(
            config["sender_email"],
            config["app_password"].replace(" ", "")
        )

        server.send_message(msg)

    print("SUCCESS: Email sent!")

except Exception as error:
    print("FAILED:", error)
