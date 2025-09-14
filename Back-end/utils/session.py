import hashlib
import json
from datetime import datetime

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Redis setup for session anomaly detection (optional)
try:
    import redis
    r = redis.Redis(host='localhost', port=6379, decode_responses=True)
    REDIS_AVAILABLE = True
except ImportError:
    print("[WARNING] Redis not available. Session anomaly detection will be disabled.")
    r = None
    REDIS_AVAILABLE = False
except Exception as e:
    print(f"[WARNING] Redis connection failed: {e}. Session anomaly detection will be disabled.")
    r = None
    REDIS_AVAILABLE = False

def generate_fingerprint(user_agent: str, screen_size: str, timezone: str) -> str:
    key = user_agent + screen_size + timezone
    return hashlib.sha256(key.encode()).hexdigest()

def store_session(username: str, session_id: str, ip: str, fingerprint: str):
    if not REDIS_AVAILABLE or r is None:
        return
    
    try:
        session_data = {
            "ip": ip,
            "fingerprint": fingerprint,
            "timestamp": datetime.utcnow().isoformat()
        }
        r.set(f"session:{username}:{session_id}", json.dumps(session_data))
    except Exception as e:
        print(f"[ERROR] Failed to store session: {e}")

def is_anomalous_session(username: str, session_id: str, ip: str, fingerprint: str) -> bool:
    if not REDIS_AVAILABLE or r is None:
        return False
    
    try:
        key = f"session:{username}:{session_id}"
        data = r.get(key)
        if not data:
            return False

        stored = json.loads(data)
        ip_changed = stored['ip'] != ip
        fingerprint_changed = stored['fingerprint'] != fingerprint
        return ip_changed or fingerprint_changed
    except Exception as e:
        print(f"[ERROR] Failed to check session anomaly: {e}")
        return False

# SQLAlchemy setup for database access
# Import the database URL from utils/db.py to ensure consistency
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.db import SQLALCHEMY_DATABASE_URL

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in SQLALCHEMY_DATABASE_URL else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
