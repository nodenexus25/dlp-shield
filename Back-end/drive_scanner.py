from googleapiclient.discovery import build
from google_auth import get_credentials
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


def scan_drive_files(user_email):
    creds = get_credentials()
    service = build('drive', 'v3', credentials=creds)

    results = service.files().list(q="mimeType!='application/vnd.google-apps.folder'",
                                   pageSize=10,
                                   fields="files(id, name, mimeType)").execute()
    files = results.get('files', [])

    for file in files:
        print(f"\n📁 Scanning: {file['name']} ({file['mimeType']})")
        
        try:
            request = service.files().get_media(fileId=file['id'])
            file_data = request.execute()

            # Save temp file
            temp_path = f"drive_{file['name']}"
            with open(temp_path, "wb") as f:
                f.write(file_data)

            text = extract_text(temp_path)
            patterns = scan_patterns(text)
            nlp = analyze_nlp(text)

            print(f"🔍 Patterns: {patterns}")
            print(f"🧠 NLP Inference: {nlp}")
            
            # Log the scan
            log_behavior(user_email, "drive_file_scan", file["name"])
            
        except Exception as e:
            print(f"[!] Error scanning file {file['name']}: {e}")
            log_behavior(user_email, "drive_file_scan_error", f"Error scanning {file['name']}: {e}")
