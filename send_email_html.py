import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()

SENDER_EMAIL = os.getenv("GMAIL_ADDRESS")
APP_PASSWORD  = os.getenv("GMAIL_APP_PASSWORD")


# ── Template Data ─────────────────────────────────────────────
# Change these values to personalise the email
invoice_data = {
    "name":       "John Doe",
    "invoice_id": "INV-001",
    "date":       "2026-08-10",
    "amount":     "68.00",
}

RECIPIENT_EMAIL = SENDER_EMAIL          # send to yourself for testing
SUBJECT         = f"Your Invoice {invoice_data['invoice_id']} from PythonCo"
PDF_PATH        = "invoice_sample.pdf"  # must exist in the same folder


# ── Load & Fill HTML Template ─────────────────────────────────
def load_template(filepath: str, data: dict) -> str:
    """
    Reads the HTML file and replaces {placeholders} with values from data dict.
    Uses str.format_map() so only the keys we provide are replaced.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        template = f.read()
    return template.format_map(data)


# ── Build the Email ───────────────────────────────────────────
def build_email(sender: str, recipient: str, subject: str,
                html_body: str, plain_body: str, attachment_path: str) -> MIMEMultipart:
    """
    Constructs a MIME email with:
      - Plain text fallback
      - HTML body
      - PDF attachment
    
    Structure:
      MIMEMultipart("mixed")
        ├── MIMEMultipart("alternative")
        │     ├── MIMEText (plain)
        │     └── MIMEText (html)
        └── MIMEBase (PDF attachment)
    """
    # Outer wrapper — holds both body and attachment
    msg = MIMEMultipart("mixed")
    msg["From"]    = sender
    msg["To"]      = recipient
    msg["Subject"] = subject

    # Inner wrapper — holds plain text + HTML alternatives
    body_part = MIMEMultipart("alternative")

    # Plain text version (fallback for email clients that don't support HTML)
    body_part.attach(MIMEText(plain_body, "plain"))

    # HTML version (shown by default in modern email clients)
    body_part.attach(MIMEText(html_body, "html"))

    msg.attach(body_part)

    # ── Attach the PDF ────────────────────────────────────────
    if os.path.exists(attachment_path):
        with open(attachment_path, "rb") as f:
            pdf_data = f.read()

        attachment = MIMEBase("application", "octet-stream")
        attachment.set_payload(pdf_data)

        # Encode the binary data as base64 so it can travel over email
        encoders.encode_base64(attachment)

        # Give the attachment a filename the recipient will see
        filename = os.path.basename(attachment_path)
        attachment.add_header("Content-Disposition", f'attachment; filename="{filename}"')
        msg.attach(attachment)
        print(f"[OK] Attached: {filename}")
    else:
        print(f"[WARN] PDF not found at '{attachment_path}'. Sending without attachment.")

    return msg


# ── Send via Gmail SMTP ───────────────────────────────────────
def send_email(msg: MIMEMultipart) -> None:
    try:
        print("Connecting to Gmail SMTP server...")
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(SENDER_EMAIL, APP_PASSWORD)
            server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, msg.as_string())
        print(f"[OK] Email sent successfully to {RECIPIENT_EMAIL}")

    except smtplib.SMTPAuthenticationError:
        print("[ERROR] Authentication failed. Check GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
    except smtplib.SMTPException as e:
        print(f"[ERROR] SMTP error: {e}")
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")


# ── Entry Point ───────────────────────────────────────────────
if __name__ == "__main__":
    if not SENDER_EMAIL or not APP_PASSWORD:
        print("[ERROR] Missing credentials. Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
    else:
        # Fill template with invoice data
        html_body  = load_template("email_template.html", invoice_data)

        # Plain text fallback (for clients that don't render HTML)
        plain_body = (
            f"Hi {invoice_data['name']},\n\n"
            f"Your invoice {invoice_data['invoice_id']} dated {invoice_data['date']} "
            f"for ${invoice_data['amount']} is attached.\n\n"
            f"Thank you for your business!\n\nPythonCo"
        )

        email = build_email(
            sender          = SENDER_EMAIL,
            recipient       = RECIPIENT_EMAIL,
            subject         = SUBJECT,
            html_body       = html_body,
            plain_body      = plain_body,
            attachment_path = PDF_PATH,
        )

        send_email(email)
