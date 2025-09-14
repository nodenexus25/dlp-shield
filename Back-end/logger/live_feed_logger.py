from datetime import datetime
from models import ThreatLog
from sqlalchemy.orm import Session
from database import get_db

def log_threat(threat_data: dict):
    db: Session = next(get_db())
    log = ThreatLog(
        ip=threat_data.get("ip"),
        abuse_score=threat_data.get("abuse_score"),
        tags=",".join(threat_data.get("otx_tags", [])),
        is_malicious=threat_data.get("malicious", False),
        timestamp=datetime.utcnow()
    )
    db.add(log)
    db.commit()
