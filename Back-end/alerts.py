import os
import smtplib
from email.message import EmailMessage
from datetime import datetime
from models import Alert, LoginLog
from utils.session import SessionLocal

EMAIL_USER = os.getenv("EMAIL_USER", "your_email@gmail.com")
EMAIL_PASS = os.getenv("EMAIL_PASS", "your_app_password")

def send_alert(to_email, subject, content):
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = EMAIL_USER
    msg["To"] = to_email
    msg.set_content(content)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL_USER, EMAIL_PASS)
            smtp.send_message(msg)
            print("[+] Email alert sent.")
    except Exception as e:
        print(f"[!] Failed to send alert email: {e}")

    try:
        db = SessionLocal()
        alert_entry = Alert(
            alert_type=subject,
            description=content,
            timestamp=datetime.utcnow()
        )
        db.add(alert_entry)
        db.commit()
        db.close()
        print("[+] Alert logged in database.")
    except Exception as e:
        print(f"[!] Failed to log alert: {e}")

def get_alerts():
    try:
        db = SessionLocal()
        alerts = db.query(Alert).order_by(Alert.timestamp.desc()).limit(50).all()
        db.close()
        return [
            {
                "id": a.id,
                "type": a.alert_type,
                "description": a.description,
                "timestamp": a.timestamp.isoformat()
            } for a in alerts
        ]
    except Exception as e:
        print(f"[!] Failed to fetch alerts: {e}")
        return []

def get_login_logs():
    try:
        db = SessionLocal()
        logs = db.query(LoginLog).order_by(LoginLog.timestamp.desc()).limit(50).all()
        db.close()
        return [
            {
                "username": l.username,
                "ip_address": l.ip_address,
                "device": l.device,
                "location": l.location,
                "timestamp": l.timestamp.isoformat()
            } for l in logs
        ]
    except Exception as e:
        print(f"[!] Failed to fetch login logs: {e}")
        return []
