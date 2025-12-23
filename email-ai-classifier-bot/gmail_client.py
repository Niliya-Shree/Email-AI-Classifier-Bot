import os
import imaplib
import email
from email.header import decode_header
from dotenv import load_dotenv

load_dotenv()

# Gmail IMAP settings
IMAP_SERVER = os.getenv("IMAP_SERVER")
EMAIL_ACCOUNT = os.getenv("EMAIL_ACCOUNT")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

def connect_to_gmail():
    mail = imaplib.IMAP4_SSL(IMAP_SERVER)
    mail.login(EMAIL_ACCOUNT, EMAIL_PASSWORD)
    mail.select("inbox")
    return mail

def fetch_unread_emails(mail, max_emails=5):
    status, messages = mail.search(None, '(UNSEEN)')

    # ✅ SAFETY CHECK
    if status != "OK" or not messages or not messages[0]:
        return []

    email_ids = messages[0].split()
    emails = []

    for e_id in email_ids[:max_emails]:
        status, msg_data = mail.fetch(e_id, "(RFC822)")

        if status != "OK":
            continue

        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])

                # Decode subject
                subject, encoding = decode_header(msg.get("Subject", ""))[0]
                if isinstance(subject, bytes):
                    subject = subject.decode(encoding or "utf-8", errors="ignore")

                from_ = msg.get("From")

                # Extract body
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition")):
                            body = part.get_payload(decode=True).decode(errors="ignore")
                            break
                else:
                    body = msg.get_payload(decode=True).decode(errors="ignore")

                emails.append({
                    "id": e_id,        # ✅ needed for tracking
                    "from": from_,
                    "subject": subject,
                    "body": body
                })

        # ✅ MARK EMAIL AS READ (KEY FEATURE)
        mail.store(e_id, '+FLAGS', '\\Seen')

    return emails
