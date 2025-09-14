from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class ScanRecord(Base):
    __tablename__ = "scan_records"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    filetype = Column(String)
    result = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class BehaviorLog(Base):
    __tablename__ = "behavior_logs"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    action = Column(String)
    details = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class AnomalyScore(Base):
    __tablename__ = "anomaly_scores"
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String)
    score = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)

class LoginLog(Base):
    __tablename__ = "login_logs"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    ip_address = Column(String)
    device = Column(String)
    location = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(String)
    description = Column(Text)
    level = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    is_resolved = Column(Boolean, default=False)
    source = Column(String)
    affected_systems = Column(Text)  # JSON array
    recommended_actions = Column(Text)  # JSON array
    alert_metadata = Column(Text)  # JSON object - renamed from 'metadata' to avoid SQLAlchemy reserved keyword conflict

class UserNotification(Base):
    __tablename__ = "user_notifications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    alert_id = Column(Integer)
    type = Column(String)  # 'in_app', 'email', 'sms'
    message = Column(Text)
    is_read = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

class UserPreference(Base):
    __tablename__ = "user_preferences"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    user_email = Column(String)
    email_notifications = Column(Boolean, default=True)
    in_app_notifications = Column(Boolean, default=True)
    notification_frequency = Column(String, default='immediate')  # immediate, hourly, daily
    quiet_hours_start = Column(String)  # HH:MM format
    quiet_hours_end = Column(String)  # HH:MM format

class UserActivity(Base):
    __tablename__ = "user_activity"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer)
    session_id = Column(String)
    last_activity = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    ip_address = Column(String)
    user_agent = Column(String)

class FakeDoc(Base):
    __tablename__ = "fake_documents"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    document_type = Column(String)
    is_fake = Column(Boolean)
    confidence = Column(Integer)
    timestamp = Column(DateTime, default=datetime.utcnow)

class FakeDocumentResult(Base):
    __tablename__ = "fake_document_results"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    document_type = Column(String)
    is_fake = Column(Boolean)
    confidence = Column(Integer)
    analysis_summary = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class LeakedData(Base):
    __tablename__ = "leaked_data"
    id = Column(Integer, primary_key=True, index=True)
    data_type = Column(String)
    value = Column(String)
    found_on = Column(String)
    severity = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

class DeletionRequest(Base):
    __tablename__ = "deletion_requests"
    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String)
    data_identifier = Column(String)
    status = Column(String, default="Pending")
    timestamp = Column(DateTime, default=datetime.utcnow)

class MalwareReport(Base):
    __tablename__ = "malware_reports"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    malware_type = Column(String)
    severity = Column(String)
    source = Column(String)  # e.g., "yara", "virustotal"
    details = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class UserBehaviorLog(Base):
    __tablename__ = "user_behavior_logs"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    session_id = Column(String)
    ip_address = Column(String)
    fingerprint = Column(String)
    anomaly_detected = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

class DocumentCheck(Base):
    __tablename__ = "document_checks"
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    doc_type = Column(String)
    is_fake = Column(Boolean)
    confidence = Column(Integer)
    analysis_details = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)

class LeakRecord(Base):
    __tablename__ = "leak_records"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String)
    leaked = Column(Boolean)
    platforms = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

class ThreatLog(Base):
    __tablename__ = "threat_logs"

    id = Column(Integer, primary_key=True, index=True)
    ip = Column(String)
    abuse_score = Column(Integer)
    tags = Column(String)
    is_malicious = Column(Boolean)
    timestamp = Column(DateTime)

class BlockedEntity(Base):
    __tablename__ = "blocked_entities"

    id = Column(Integer, primary_key=True, index=True)
    ip = Column(String, unique=True)
    reason = Column(String)
    blocked_at = Column(DateTime)
