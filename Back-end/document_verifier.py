import re
import random
from datetime import datetime
from fastapi import UploadFile
from sqlalchemy.orm import Session
from models import DocumentCheck, BehaviorLog, FakeDocumentResult

# Aadhaar Verhoeff validator (placeholder)
def is_valid_aadhaar(aadhaar_number: str) -> bool:
    return bool(re.fullmatch(r"\d{12}", aadhaar_number))

# PAN format check
def is_valid_pan(pan_number: str) -> bool:
    return bool(re.fullmatch(r"[A-Z]{5}[0-9]{4}[A-Z]", pan_number))

# Dummy ML/heuristic fake document detector
def detect_fake_document(file_path: str, db: Session):
    is_fake = "aadhaar" in file_path.lower() and random.random() > 0.5
    reason = "Aadhaar number mismatch" if is_fake else "Verified successfully"
    score = round(random.uniform(0.7, 0.99), 2) if is_fake else 1.0

    result = FakeDocumentResult(
        filename=file_path,
        document_type="Aadhaar",
        is_fake=is_fake,
        confidence=int(score * 100),
        analysis_summary=reason,
        timestamp=datetime.utcnow()
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    return result

# Core document checking logic
async def check_document(file: UploadFile, db: Session):
    content = (await file.read()).decode("utf-8", errors="ignore")
    filename = file.filename.lower()

    doc_type = "Unknown"
    is_fake = True
    reason = "Unrecognized or invalid format."

    if "aadhaar" in filename:
        doc_type = "Aadhaar"
        matches = re.findall(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b", content)
        for num in matches:
            clean = num.replace(" ", "").replace("-", "")
            if is_valid_aadhaar(clean):
                is_fake = False
                reason = "Valid Aadhaar format."
                break

    elif "pan" in filename:
        doc_type = "PAN"
        matches = re.findall(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b", content)
        for pan in matches:
            if is_valid_pan(pan):
                is_fake = False
                reason = "Valid PAN format."
                break

    elif "dob" in filename or "birth" in filename:
        doc_type = "DOB Proof"
        matches = re.findall(r"\b\d{2}[/-]\d{2}[/-]\d{4}\b", content)
        if matches:
            is_fake = False
            reason = "DOB format detected."

    check = DocumentCheck(
        filename=filename,
        doc_type=doc_type,
        is_fake=is_fake,
        confidence=80 if is_fake else 100,
        analysis_details=reason,
        timestamp=datetime.utcnow()
    )
    db.add(check)

    db.add(BehaviorLog(
        username="system",
        action="scan_file",
        details=filename,
        timestamp=datetime.utcnow()
    ))

    db.commit()

    fake_result = None
    if is_fake:
        fake_result = detect_fake_document(filename, db)

    return {
        "filename": filename,
        "doc_type": doc_type,
        "is_fake": is_fake,
        "reason": reason,
        "fake_result": {
            "reason": fake_result.analysis_summary,
            "score": fake_result.confidence
        } if fake_result else None
    }
