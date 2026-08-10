import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load credentials from .env file
load_dotenv()

# ── Credentials ──────────────────────────────────────────────
SENDER_EMAIL = os.getenv("GMAIL_ADDRESS")
APP_PASSWORD  = os.getenv("GMAIL_APP_PASSWORD")

# ── Email Content ─────────────────────────────────────────────
RECIPIENT_EMAIL = SENDER_EMAIL  # sending to yourself
SUBJECT         = "Hello from Python"
BODY            = """\
Hi there,

This email was sent automatically using Python and Gmail's SMTP server.

It uses:
  - smtplib  : to connect and send
  - App Password : to authenticate securely (no real password stored)
  - dotenv   : to keep credentials out of the code

Pretty cool, right?

-- Sent by your Python script
"""

# ── Build the Email ───────────────────────────────────────────
def build_email(sender: str, recipient: str, subject: str, body: str) -> MIMEMultipart:
    msg = MIMEMultipart()
    msg["From"]    = sender
    msg["To"]      = recipient
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))
    return msg


# ── Send via Gmail SMTP ───────────────────────────────────────
def send_email(msg: MIMEMultipart) -> None:
    """Connect to Gmail SMTP and send the message."""
    try:
        print("Connecting to Gmail SMTP server...")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, msg.as_string())
        print(f"✅ Email sent successfully to {RECIPIENT_EMAIL}")

    except smtplib.SMTPAuthenticationError:
        print("❌ Authentication failed. Check your GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
    except smtplib.SMTPException as e:
        print(f"❌ SMTP error occurred: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")


# ── Entry Point ───────────────────────────────────────────────
if __name__ == "__main__":
    if not SENDER_EMAIL or not APP_PASSWORD:
        print("❌ Missing credentials. Make sure .env has GMAIL_ADDRESS and GMAIL_APP_PASSWORD set.")
    else:
        email = build_email(SENDER_EMAIL, RECIPIENT_EMAIL, SUBJECT, BODY)
        send_email(email)
