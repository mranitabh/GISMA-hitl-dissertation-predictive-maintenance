import logging
import smtplib
from email.message import EmailMessage

from .config import Settings

log = logging.getLogger("drishti.mail")


def send_login_code(to: str, code: str, s: Settings) -> None:
    """Send the sign-in code. Without SMTP settings the code is only logged (dev)."""
    body = (
        f"Your Drishti sign-in code is {code}.\n\n"
        f"It expires in {s.otp_ttl_minutes} minutes. If you did not ask for it, ignore this email."
    )
    if not s.smtp_host:
        if s.env == "prod":
            raise RuntimeError("SMTP is not configured")
        log.warning("SMTP not configured; login code for %s is %s", to, code)
        return
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = s.mail_from, to, f"{code} is your Drishti sign-in code"
    msg.set_content(body)
    with smtplib.SMTP(s.smtp_host, s.smtp_port, timeout=10) as smtp:
        smtp.starttls()
        if s.smtp_user:
            smtp.login(s.smtp_user, s.smtp_password or "")
        smtp.send_message(msg)
