from googleapiclient.discovery import build
from google_auth import get_credentials
from base64 import urlsafe_b64decode
import email
import os
from main import extract_text, scan_patterns, analyze_nlp
from models import BehaviorLog
from datetime import datetime
from utils.db import SessionLocal


def log_behavior(username, action, details):
    db = SessionLocal()
    db.add(BehaviorLog(
        username=username,
        action=action,
        details=details,
        timestamp=datetime.utcnow()
    ))
    db.commit()
    db.close()


def scan_gmail_attachments(user_email):
    creds = get_credentials()
    service = build('gmail', 'v1', credentials=creds)
    results = service.users().messages().list(userId='me', maxResults=5).execute()
    messages = results.get('messages', [])

    for msg in messages:
        try:
            msg_data = service.users().messages().get(userId='me', id=msg['id']).execute()
            payload = msg_data.get('payload', {})
            parts = payload.get('parts', [])

            for part in parts:
                filename = part.get("filename")
                body = part.get("body", {})
                att_id = body.get("attachmentId")

                if filename and att_id:
                    attachment = service.users().messages().attachments().get(
                        userId='me', messageId=msg['id'], id=att_id).execute()
                    data = attachment.get("data")
                    file_data = urlsafe_b64decode(data.encode("UTF-8"))

                    temp_path = f"gmail_{filename}"
                    with open(temp_path, "wb") as f:
                        f.write(file_data)

                    print(f"\n📧 Scanning: {filename}")
                    text = extract_text(temp_path)
                    patterns = scan_patterns(text)
                    nlp = analyze_nlp(text)

                    print(f"🔍 Patterns: {patterns}")
                    print(f"🧠 NLP Inference: {nlp}")
                    
                    # Log the scan
                    log_behavior(user_email, "gmail_attachment_scan", filename)
                    
        except Exception as e:
            print(f"[!] Error scanning Gmail attachments: {e}")
            log_behavior(user_email, "gmail_scan_error", f"Error scanning Gmail: {e}")
