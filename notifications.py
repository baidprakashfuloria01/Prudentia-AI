import os
import smtplib
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_APP_PASSWORD = os.getenv("SMTP_APP_PASSWORD")


def send_otp_email(to_email: str, otp: str, purpose: str = "verify your account") -> tuple[bool, str]:
    """Sends a real OTP email via SMTP. Returns (success, message)."""
    if not SMTP_EMAIL or not SMTP_APP_PASSWORD:
        return False, "SMTP_EMAIL / SMTP_APP_PASSWORD not set in .env"

    subject = "Your Prudentia AI verification code"
    body = (
        f"Your one-time verification code to {purpose} is:\n\n"
        f"    {otp}\n\n"
        f"This code expires shortly. If you didn't request this, ignore this email."
    )

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SMTP_EMAIL
    msg["To"] = to_email

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=10) as server:
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_APP_PASSWORD)
            server.sendmail(SMTP_EMAIL, [to_email], msg.as_string())
        return True, "OTP sent"
    except smtplib.SMTPAuthenticationError:
        return False, "SMTP auth failed — check SMTP_EMAIL/SMTP_APP_PASSWORD (use a Gmail App Password, not your login password)"
    except Exception as e:
        return False, f"Failed to send email: {e}"
