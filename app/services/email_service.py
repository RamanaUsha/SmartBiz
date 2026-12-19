import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv

load_dotenv()


def send_password_reset_email(
    recipient_email: str,
    reset_token: str
) -> None:
    api_key = os.getenv("SENDGRID_API_KEY")
    from_email = os.getenv("SMTP_FROM_EMAIL")
    app_base_url = os.getenv("APP_BASE_URL", "").rstrip("/")

    required_settings = {
        "SENDGRID_API_KEY": api_key,
        "SMTP_FROM_EMAIL": from_email,
        "APP_BASE_URL": app_base_url,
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
        f"{app_base_url}/dashboard?"
        f"{urlencode({'token': reset_token})}"
    )

    payload = {
        "personalizations": [
            {
                "to": [{"email": recipient_email}]
            }
        ],
        "from": {
            "email": from_email,
            "name": "SmartBiz",
        },
        "subject": "Reset your SmartBiz password",
        "content": [
            {
                "type": "text/plain",
                "value": f"""Hello,

We received a request to reset your SmartBiz password.

Use the link below to choose a new password:

{reset_url}

This link expires in 15 minutes and can only be used once.

If you did not request a password reset, you can safely ignore
this email.

Regards,
SmartBiz Team
""",
            }
        ],
    }

    request = Request(
        "https://api.sendgrid.com/v3/mail/send",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    with urlopen(request, timeout=20) as response:
        if response.status != 202:
            raise RuntimeError(
                f"SendGrid returned unexpected status: {response.status}"
            )
