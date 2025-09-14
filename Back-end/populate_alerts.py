#!/usr/bin/env python3
"""
Script to populate the alerts table with sample data for testing
"""

import os
import sys
from datetime import datetime
from sqlalchemy.orm import Session
from models import Alert
from utils.db import SessionLocal

def populate_alerts():
    """Add sample alerts to the database"""
    db = SessionLocal()
    
    try:
        # Sample alerts data
        sample_alerts = [
            {
                "alert_type": "Critical Leak",
                "description": "Sensitive document detected with AWS credentials",
                "level": "Critical",
                "source": "DLP Scanner",
                "timestamp": datetime.utcnow()
            },
            {
                "alert_type": "Suspicious Login",
                "description": "Multiple failed login attempts from unknown IP",
                "level": "High",
                "source": "Login Monitor",
                "timestamp": datetime.utcnow()
            },
            {
                "alert_type": "Malware Detected",
                "description": "Malicious file uploaded to system",
                "level": "High",
                "source": "Malware Scanner",
                "timestamp": datetime.utcnow()
            },
            {
                "alert_type": "Data Exfiltration",
                "description": "Large amount of data downloaded from sensitive folder",
                "level": "Medium",
                "source": "Behavior Monitor",
                "timestamp": datetime.utcnow()
            },
            {
                "alert_type": "Fake Document",
                "description": "Fake document detected in upload queue",
                "level": "Low",
                "source": "Document Verifier",
                "timestamp": datetime.utcnow()
            }
        ]
        
        # Add sample alerts
        for alert_data in sample_alerts:
            alert = Alert(**alert_data)
            db.add(alert)
        
        db.commit()
        print("✅ Sample alerts added successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error adding sample alerts: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    populate_alerts()
