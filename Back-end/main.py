import os
import re
import jwt
import json
import requests
import logging
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, Request, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pdfminer.high_level import extract_text as extract_pdf
from docx import Document
from openpyxl import load_workbook
from transformers import pipeline
from sqlalchemy.orm import Session
from sqlalchemy import text, func, desc
from models import (
    Base, BehaviorLog, AnomalyScore, ScanRecord, LoginLog,
    FakeDoc, LeakedData, DeletionRequest, Alert
)
from alerts import send_alert
from malware_scanner import scan_file_for_malware
from document_verifier import detect_fake_document
from utils.db import SessionLocal, engine
from utils.session import REDIS_AVAILABLE

# === Logging Setup ===
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('dlp_shield.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# === Lifespan Events ===
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    db = SessionLocal()
    try:
        db.add(BehaviorLog(
            username="system",
            action="startup",
            details="App started",
            timestamp=datetime.utcnow()
        ))
        db.commit()
        logger.info("Application started successfully")
    except Exception as e:
        logger.error(f"Startup failed: {e}")
    finally:
        db.close()
    
    yield
    
    # Shutdown
    logger.info("Application shutting down")

# === FastAPI Setup ===
app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, set specific frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes will be defined below, then static files mounted at the end

# === Database Init ===
Base.metadata.create_all(bind=engine)

# === Dependencies ===
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# === NLP Pipeline ===
try:
    classifier = pipeline("text-classification", model="./models/distilbert-base-uncased-finetuned-sst-2-english")
    logger.info("NLP model loaded successfully")
except Exception as e:
    logger.error(f"Failed to load NLP model: {e}")
    classifier = None

# === Constants ===
JWT_SECRET = os.getenv("JWT_SECRET", "supersecretjwtkey")
PATTERNS = {
    "Aadhaar": r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b",
    "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    "DOB": r"\b\d{2}[/-]\d{2}[/-]\d{4}\b",
    "AWS Key": r"\bAKIA[0-9A-Z]{16}\b",
    "Email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
    "Phone": r"\b\d{10}\b"
}

# Startup behavior is now handled in the lifespan function above

# === Text Extraction ===
def extract_text(file_path):
    try:
        if file_path.lower().endswith(".pdf"):
            return extract_pdf(file_path)
        elif file_path.lower().endswith(".docx"):
            return "\n".join([p.text for p in Document(file_path).paragraphs])
        elif file_path.lower().endswith(".xlsx"):
            wb = load_workbook(file_path)
            text = []
            for sheet in wb.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    text.extend([str(cell) for cell in row if cell])
            return "\n".join(text)
        elif file_path.lower().endswith(".txt"):
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        elif file_path.lower().endswith((".png", ".jpg", ".jpeg")):
            return "[OCR Skipped - Tesseract not installed]"
    except Exception as e:
        print(f"[!] Text extraction error: {e}")
    return ""

# === Pattern + NLP Analysis ===
def scan_patterns(text):
    findings = []
    for label, pattern in PATTERNS.items():
        matches = re.findall(pattern, text)
        if matches:
            findings.append((label, matches))
    return findings

def analyze_nlp(text):
    try:
        if not text.strip() or classifier is None:
            return "safe"
        short_text = text[:512]
        result = classifier(short_text)[0]
        return "critical" if result['label'] == "NEGATIVE" and result['score'] > 0.9 else "safe"
    except Exception as e:
        logger.error(f"NLP analysis failed: {e}")
        return "safe"

def check_ip_reputation(ip):
    API_KEY = os.getenv("ABUSEIPDB_KEY", "")
    if not API_KEY:
        logger.warning("AbuseIPDB API key not configured")
        return "Unknown"
    try:
        res = requests.get(
            f"https://api.abuseipdb.com/api/v2/check?ipAddress={ip}&maxAgeInDays=90",
            headers={"Accept": "application/json", "Key": API_KEY},
            timeout=10
        )
        if res.status_code == 200:
            return res.json()['data']['abuseConfidenceScore']
        else:
            logger.warning(f"AbuseIPDB API returned status {res.status_code}")
            return "Unknown"
    except Exception as e:
        logger.error(f"IP reputation check failed: {e}")
        return "Unknown"

# === Routes ===

@app.post("/scan")
async def scan_file(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")
    
    # Validate file size (max 50MB)
    if file.size and file.size > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 50MB)")
    
    temp_path = f"temp_{file.filename}"
    try:
        content = await file.read()
        with open(temp_path, "wb") as f:
            f.write(content)
        logger.info(f"File uploaded: {file.filename} ({len(content)} bytes)")
    except Exception as e:
        logger.error(f"File upload failed: {e}")
        raise HTTPException(status_code=500, detail="File upload failed")

    try:
        text = extract_text(temp_path)
        pattern_hits = scan_patterns(text)
        nlp_status = analyze_nlp(text)
        status = "Safe"

        db = SessionLocal()

        # Fake document logging
        if any(f[0] in ["Aadhaar", "PAN", "DOB"] for f in pattern_hits):
            status = "Critical"
            db.add(FakeDoc(
                filename=file.filename,
                document_type="Multiple",
                is_fake=True,
                confidence=90,
                timestamp=datetime.utcnow()
            ))
        elif pattern_hits:
            status = "Sensitive"

        db.add(ScanRecord(
            filename=file.filename,
            filetype=",".join([f[0] for f in pattern_hits]) if pattern_hits else "None",
            result=json.dumps({
                "status": status,
                "findings": pattern_hits,
                "nlp_inference": nlp_status
            }),
            timestamp=datetime.utcnow()
        ))

        db.add(AnomalyScore(
            session_id="file_scan",
            score=20,
            timestamp=datetime.utcnow()
        ))

        db.add(BehaviorLog(
            username="system",
            action="scan_file",
            details=file.filename,
            timestamp=datetime.utcnow()
        ))

        try:
            scan_file_for_malware(db, temp_path, file.filename)
        except Exception as e:
            logger.error(f"Malware scan failed: {e}")

        db.commit()
        
        if status == "Critical":
            try:
                send_alert("admin@example.com", "🚨 Critical Leak Detected", f"File: {file.filename}\nDetails: {pattern_hits}")
            except Exception as e:
                logger.error(f"Failed to send alert: {e}")

        return JSONResponse(content={
            "status": status,
            "findings": pattern_hits,
            "nlp_inference": nlp_status
        })
    
    except Exception as e:
        logger.error(f"File scan failed: {e}")
        raise HTTPException(status_code=500, detail="File scan failed")
    
    finally:
        # Cleanup
        try:
            if db:
                db.close()
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception as e:
            logger.error(f"Cleanup failed: {e}")

@app.get("/scan/{filename}")
def get_scan_details(filename: str):
    try:
        db = SessionLocal()
        scan = db.query(ScanRecord).filter(ScanRecord.filename == filename).order_by(desc(ScanRecord.timestamp)).first()
        
        if not scan:
            raise HTTPException(status_code=404, detail="Scan not found")
        
        result = json.loads(scan.result) if scan.result else {}
        return {
            "id": scan.id,
            "filename": scan.filename,
            "filetype": scan.filetype,
            "timestamp": scan.timestamp.isoformat(),
            "result": result
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get scan details: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve scan details")
    finally:
        try:
            if 'db' in locals():
                db.close()
        except Exception as e:
            logger.error(f"Database cleanup failed: {e}")

@app.get("/scans")
def get_recent_scans():
    try:
        db = SessionLocal()
        # Subquery to get max timestamp per filename
        subquery = db.query(
            ScanRecord.filename,
            func.max(ScanRecord.timestamp).label("max_timestamp")
        ).group_by(ScanRecord.filename).subquery()

        # Join ScanRecord with subquery on filename and timestamp to get latest record per filename
        scans = db.query(ScanRecord).join(
            subquery,
            (ScanRecord.filename == subquery.c.filename) & (ScanRecord.timestamp == subquery.c.max_timestamp)
        ).order_by(desc(ScanRecord.timestamp)).limit(50).all()

        return [{
            "timestamp": r.timestamp.isoformat(),
            "filename": r.filename,
            "result": json.loads(r.result) if r.result else {}
        } for r in scans]
    except Exception as e:
        logger.error(f"Failed to get recent scans: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve scan records")
    finally:
        try:
            if 'db' in locals():
                db.close()
        except Exception as e:
            logger.error(f"Database cleanup failed: {e}")

@app.get("/login-logs")
def get_login_logs():
    db = SessionLocal()
    logs = db.query(LoginLog).order_by(LoginLog.timestamp.desc()).limit(50).all()
    db.close()
    
    # Calculate brute force attempts
    attempt_count = {}
    for log in logs:
        key = f"{log.username}-{log.ip_address}"
        if key not in attempt_count:
            attempt_count[key] = 0
    
    # Return logs with additional fields expected by frontend
    return [{
        "username": log.username,
        "ip_address": log.ip_address,
        "abuse_score": 0,  # Default value since we don't have abuse score in LoginLog
        "success": True,   # Default value since we don't track success/failure in LoginLog
        "user_agent": log.device,
        "timestamp": log.timestamp.isoformat()
    } for log in logs]

@app.get("/alerts")
def get_alerts():
    try:
        db = SessionLocal()
        # Query only the basic columns that exist in all Alert table versions
        result = db.connection().execute(text("""
            SELECT id, alert_type, description, level, timestamp
            FROM alerts
            ORDER BY timestamp DESC
            LIMIT 50
        """))
        alerts = result.fetchall()
        
        # Return alerts with all required fields for frontend
        return [{
            "id": row[0],
            "username": "System",  # Default username
            "ip_address": "N/A",  # Default value since Alert model doesn't have IP
            "expected_fingerprint": "Normal",  # Default value
            "detected_fingerprint": row[1] or "Unknown",  # Use alert_type as detected fingerprint
            "timestamp": row[4].isoformat() if row[4] else None,
            "type": row[1] or "Alert",
            "description": row[2] or "No description",
            "level": row[3] or "High"  # Default level
        } for row in alerts]
    except Exception as e:
        logger.error(f"Failed to get alerts: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve alerts")
    finally:
        try:
            if 'db' in locals():
                db.close()
        except Exception as e:
            logger.error(f"Database cleanup failed: {e}")

@app.get("/fake-documents")
def get_fake_docs():
    db = SessionLocal()
    entries = db.query(FakeDoc).order_by(FakeDoc.timestamp.desc()).all()
    db.close()
    return [{
        "filename": e.filename,
        "document_type": e.document_type,
        "is_fake": e.is_fake,
        "confidence": e.confidence,
        "timestamp": e.timestamp.isoformat()
    } for e in entries]

@app.get("/leaked-data-log")
def get_leaked_data_log():
    db = SessionLocal()
    data = db.query(LeakedData).order_by(LeakedData.timestamp.desc()).all()
    db.close()
    return [{
        "data_type": d.data_type,
        "value": d.value,
        "platforms": json.loads(d.found_on) if d.found_on else [],
        "severity": d.severity,
        "timestamp": d.timestamp.isoformat()
    } for d in data]

@app.get("/deletion-requests")
def get_deletion_requests():
    db = SessionLocal()
    reqs = db.query(DeletionRequest).order_by(DeletionRequest.timestamp.desc()).all()
    db.close()
    return [{
        "data_value": r.data_identifier,
        "user_email": r.user_email,
        "status": r.status,
        "timestamp": r.timestamp.isoformat()
    } for r in reqs]

@app.post("/log-login-attempt")
async def log_login_attempt(request: Request):
    data = await request.json()
    db = SessionLocal()
    abuse_score = check_ip_reputation(data.get("ip"))
    db.add(LoginLog(
        username=data.get("username"),
        ip_address=data.get("ip"),
        device=data.get("user_agent", "")[:255],
        location=f"Screen: {data.get('screen', 'Unknown')}, Timezone: {data.get('timezone', 'Unknown')}",
        timestamp=datetime.utcnow()
    ))
    db.commit()
    db.close()
    return {"message": "Login attempt logged."}

@app.post("/verify-document")
async def verify_document_route(file: UploadFile = File(...)):
    path = f"verify_{file.filename}"
    with open(path, "wb") as f:
        f.write(await file.read())
    text = extract_text(path)
    detected_type, reason = "", ""

    if re.search(PATTERNS["Aadhaar"], text):
        detected_type = "Aadhaar"
        if "UIDAI" not in text:
            reason = "Missing UIDAI header"
    elif re.search(PATTERNS["PAN"], text):
        detected_type = "PAN"
        if "Income Tax Department" not in text:
            reason = "Missing department header"
    elif re.search(PATTERNS["DOB"], text):
        detected_type = "DOB"
        if "Date of Birth" not in text:
            reason = "No DOB label found"

    db = SessionLocal()
    db.add(FakeDoc(
        filename=file.filename,
        document_type=detected_type,
        is_fake=bool(reason),
        confidence=90 if reason else 100,
        timestamp=datetime.utcnow()
    ))
    db.commit()
    db.close()
    os.remove(path)

    if reason:
        send_alert("admin@example.com", "🚨 Fake Document Detected", f"File: {file.filename}\nType: {detected_type}\nReason: {reason}")

    return {
        "detected_type": detected_type,
        "status": "Fake" if reason else "Legit",
        "reason": reason or "All checks passed",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/leaked-data")
async def check_leaked_data(request: Request):
    data = await request.json()
    data_type = data.get("type")
    value = data.get("value")
    platforms = ["Dark Web", "Telegram Group", "Pastebin"]
    leak_count = 3 if value else 0

    db = SessionLocal()
    db.add(LeakedData(
        data_type=data_type,
        value=value,
        found_on=json.dumps(platforms),
        severity="High" if leak_count > 0 else "Low",
        timestamp=datetime.utcnow()
    ))
    db.commit()
    db.close()

    return {
        "leak_detected": leak_count > 0,
        "platforms": platforms,
        "leak_count": leak_count
    }

@app.post("/deletion-request")
async def request_deletion(request: Request):
    data = await request.json()
    db = SessionLocal()
    db.add(DeletionRequest(
        user_email=data.get("email"),
        data_identifier=data.get("value"),
        status="Pending",
        timestamp=datetime.utcnow()
    ))
    db.commit()
    db.close()
    return {"message": "Request submitted."}

@app.post("/send-alert")
async def send_alert_endpoint(request: Request):
    data = await request.json()
    send_alert(
        to_email="admin@example.com",
        subject=data.get("title", "Alert"),
        content=data.get("message", "No message provided")
    )
    return {"message": "Alert sent successfully"}

@app.get("/health")
def health_check():
    """Health check endpoint for monitoring and load balancers"""
    try:
        # Test database connection
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "version": "1.0.0",
            "services": {
                "database": "connected",
                "redis": "available" if REDIS_AVAILABLE else "unavailable",
                "nlp_model": "loaded" if classifier else "unavailable"
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=503, detail="Service unhealthy")

@app.get("/admin-secret")
def trap():
    send_alert("admin@example.com", "🧨 Honeypot Triggered", "Accessed /admin-secret endpoint!")
    return {"message": "You are being watched 👀"}

# Mount static files for frontend (must be last to avoid catching API routes)
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Front-End")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="static")
    logger.info(f"Frontend static files mounted from: {frontend_path}")
else:
    logger.warning(f"Frontend directory not found: {frontend_path}")
