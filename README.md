# Automate Email — Gmail Sender with Python

Send automated plain text emails from your Gmail account using Python and an App Password.

---

## How It Works

```
Run script → Connect to Gmail SMTP → Authenticate → Send email → Done
```

The script uses Python's built-in `smtplib` library to connect to Gmail's SMTP server
and sends a plain text email to yourself (or any recipient you configure).

---

## Prerequisites

- Python 3.7+
- A Gmail account with **2-Step Verification enabled**
- A Gmail **App Password** (not your regular Gmail password)

---

## Setup

### 1. Install the only dependency

```bash
pip install python-dotenv
```

### 2. Generate a Gmail App Password

1. Go to your Google Account → **Security**
2. Under "How you sign in to Google", click **2-Step Verification**
3. Scroll to the bottom → click **App passwords**
4. Select app: `Mail` | Select device: `Windows Computer`
5. Click **Generate** → copy the 16-character password (e.g. `abcd efgh ijkl mnop`)

### 3. Fill in your credentials

Open `.env` and replace the placeholders:

```
GMAIL_ADDRESS=your_actual_email@gmail.com
GMAIL_APP_PASSWORD=abcd efgh ijkl mnop
```

> Keep spaces in the app password exactly as Google gives them — that's fine.

### 4. Run the script

```bash
python send_email.py
```

You should see:
```
Connecting to Gmail SMTP server...
✅ Email sent successfully to your_actual_email@gmail.com
```

---

## Project Structure

```
1.Automate Email/
├── send_email.py       # Main script
├── .env                # Your credentials (never commit this)
├── .gitignore          # Keeps .env out of Git
└── README.md           # This file
```

---

## Customizing

To change the recipient, subject, or body, edit these lines in `send_email.py`:

```python
RECIPIENT_EMAIL = "someone_else@example.com"
SUBJECT         = "Your custom subject"
BODY            = "Your custom message body."
```

---

## Troubleshooting

| Error | Fix |
|---|---|
| `SMTPAuthenticationError` | Wrong email or app password in `.env` |
| `App passwords` option missing | Enable 2-Step Verification first |
| `.env` not loading | Make sure `python-dotenv` is installed |
| Email not arriving | Check spam folder |

---

## Security Notes

- Never use your real Gmail password — always use an App Password.
- `.env` is listed in `.gitignore` so it won't be accidentally pushed to GitHub.
- Revoke the App Password anytime from your Google Account settings.
