import imaplib
import email
from email.header import decode_header
import os
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()

GMAIL_ADDRESS  = os.getenv("GMAIL_ADDRESS")
APP_PASSWORD   = os.getenv("GMAIL_APP_PASSWORD")
IMAP_SERVER    = "imap.gmail.com"
FETCH_COUNT    = 5   # how many recent unread emails to fetch


# ── Decode Header ─────────────────────────────────────────────
def decode_mime_header(raw_header: str) -> str:
    """
    Email headers (Subject, From) can be encoded like:
      =?utf-8?b?SGVsbG8gV29ybGQ=?=   (base64)
      =?utf-8?q?Hello_World?=         (quoted-printable)

    decode_header() decodes these back to plain text.
    """
    if not raw_header:
        return "(no value)"

    parts = decode_header(raw_header)
    decoded = []
    for part, charset in parts:
        if isinstance(part, bytes):
            decoded.append(part.decode(charset or "utf-8", errors="replace"))
        else:
            decoded.append(part)
    return "".join(decoded)


# ── Extract Body ──────────────────────────────────────────────
def get_body(msg: email.message.Message) -> str:
    """
    Walks the MIME structure of the email to find the text body.

    An email can be:
      - Simple: just a text/plain body
      - Multipart: text/plain + text/html + attachments

    We prefer text/plain. If not found, fall back to text/html (stripped).
    """
    body = ""

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            disposition  = str(part.get("Content-Disposition", ""))

            # Skip attachments
            if "attachment" in disposition:
                continue

            if content_type == "text/plain":
                charset = part.get_content_charset() or "utf-8"
                body = part.get_payload(decode=True).decode(charset, errors="replace")
                break  # prefer plain text, stop once found

            elif content_type == "text/html" and not body:
                charset = part.get_content_charset() or "utf-8"
                raw_html = part.get_payload(decode=True).decode(charset, errors="replace")
                # Very basic tag stripping — just remove < > blocks
                import re
                body = re.sub(r"<[^>]+>", "", raw_html).strip()

    else:
        # Not multipart — single body part
        charset = msg.get_content_charset() or "utf-8"
        body = msg.get_payload(decode=True).decode(charset, errors="replace")

    return body.strip()


# ── Fetch Unread Emails ───────────────────────────────────────
def fetch_unread_emails(count: int = 5) -> None:
    try:
        print(f"Connecting to {IMAP_SERVER}...")
        mail = imaplib.IMAP4_SSL(IMAP_SERVER)

        print(f"Logging in as {GMAIL_ADDRESS}...")
        mail.login(GMAIL_ADDRESS, APP_PASSWORD)

        # Select the INBOX (readonly=True means we won't mark emails as read)
        mail.select("INBOX", readonly=True)

        # Search for UNSEEN (unread) emails
        # Returns: status and list of email IDs as a space-separated byte string
        status, data = mail.search(None, "UNSEEN")

        if status != "OK" or not data[0]:
            print("No unread emails found.")
            mail.logout()
            return

        # data[0] looks like: b'1 2 3 4 5 6 7'
        email_ids = data[0].split()
        print(f"Found {len(email_ids)} unread email(s). Fetching last {count}...\n")

        # Take the last N IDs (most recent are at the end)
        recent_ids = email_ids[-count:]

        # Fetch in reverse so newest appears first
        for email_id in reversed(recent_ids):
            # RFC822 = fetch the full raw email
            status, msg_data = mail.fetch(email_id, "(RFC822)")

            if status != "OK":
                print(f"Failed to fetch email ID {email_id}")
                continue

            # msg_data[0][1] is the raw email bytes
            raw_email = msg_data[0][1]

            # Parse raw bytes into a structured email.message.Message object
            msg = email.message_from_bytes(raw_email)

            # Extract and decode fields
            sender  = decode_mime_header(msg.get("From", ""))
            subject = decode_mime_header(msg.get("Subject", ""))
            date    = msg.get("Date", "(no date)")
            body    = get_body(msg)
            preview = body[:100].replace("\n", " ").replace("\r", "")

            # Print formatted output
            print("-" * 60)
            print(f"From    : {sender}")
            print(f"Subject : {subject}")
            print(f"Date    : {date}")
            print(f"Preview : {preview}...")
            print("-" * 60)

        mail.logout()
        print("\nDone.")

    except imaplib.IMAP4.error as e:
        print(f"[ERROR] IMAP error: {e}")
        print("Make sure IMAP is enabled in Gmail Settings > See all settings > Forwarding and POP/IMAP")
    except Exception as e:
        print(f"[ERROR] Unexpected error: {e}")


# ── Entry Point ───────────────────────────────────────────────
if __name__ == "__main__":
    if not GMAIL_ADDRESS or not APP_PASSWORD:
        print("[ERROR] Missing credentials. Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env")
    else:
        fetch_unread_emails(count=FETCH_COUNT)
