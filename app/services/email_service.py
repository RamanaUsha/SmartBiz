import os
import smtplib
from email.message import EmailMessage
from urllib.parse import urlencode
from dotenv import load_dotenv

load_dotenv()


def send_password_reset_email(
    recipient_email: str,
    reset_token: str
) -> None:
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD", "").replace(" ", "")
    from_email = os.getenv("SMTP_FROM_EMAIL")
    use_tls = os.getenv("SMTP_USE_TLS", "true").lower() == "true"
    app_base_url = os.getenv("APP_BASE_URL", "").rstrip("/")

    required_settings = {
        "SMTP_USERNAME": smtp_username,
        "SMTP_PASSWORD": smtp_password,
        "SMTP_FROM_EMAIL": from_email,
        "APP_BASE_URL": app_base_url
    }

    missing_settings = [
        name for name, value in required_settings.items() if not value
    ]

    if missing_settings:
        raise RuntimeError(
            "Email service configuration is incomplete. Missing: "
            + ", ".join(missing_settings)
        )


    reset_url = (
        f"{app_base_url}/dashboard?{urlencode({'token': reset_token})}"
    )

    message = EmailMessage()
    message["Subject"] = "Reset your SmartBiz password"
    message["From"] = from_email
    message["To"] = recipient_email

    message.set_content(
        f"""
Hello,

We received a request to reset your SmartBiz password.

Use the link below to choose a new password:

{reset_url}

This link expires in 15 minutes and can only be used once.

If you did not request a password reset, you can safely ignore
this email.

Regards,
SmartBiz Team
"""
    )

    with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
        if use_tls:
            server.starttls()

        server.login(smtp_username, smtp_password)
        server.send_message(message)

