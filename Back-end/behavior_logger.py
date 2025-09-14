from datetime import datetime
from models import BehaviorLog
from sqlalchemy.orm import Session

def log_behavior(db: Session, action: str, details: str, username="system"):
    log = BehaviorLog(
        username=username,
        action=action,
        details=details,
        timestamp=datetime.utcnow()
    )
    db.add(log)
    db.commit()
