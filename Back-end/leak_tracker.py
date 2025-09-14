# leak_tracker.py

import requests
from datetime import datetime
from models import LeakRecord, BehaviorLog
from sqlalchemy.orm import Session
from utils.db import SessionLocal

DUMMY_ENDPOINTS = [
    "https://dataleak-check1.fakeapi.io",
    "https://dataleak-check2.fakeapi.io"
]

# Simulated API scan
def search_leaked_data(email: str, db: Session):
    platforms = []
    for url in DUMMY_ENDPOINTS:
        try:
            response = requests.get(f"{url}/check?email={email}")
            if response.status_code == 200:
                result = response.json()
                if result.get("found"):
                    platforms.append(result.get("platform", "Unknown"))
        except Exception as e:
            print(f"[!] Leak check error: {e}")

    is_leaked = len(platforms) > 0
    record = LeakRecord(
        email=email,
        leaked=is_leaked,
        platforms=", ".join(platforms),
        timestamp=datetime.utcnow()
    )
    db.add(record)
    db.commit()

    return {
        "email": email,
        "leaked": is_leaked,
        "platforms": platforms,
        "timestamp": record.timestamp.isoformat()
    }

# Delete request simulation
def request_data_removal(email: str):
    try:
        return {
            "status": "requested",
            "message": f"Data removal request submitted for {email}."
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Failed to request data removal: {e}"
        }
