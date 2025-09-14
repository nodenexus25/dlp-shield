#!/usr/bin/env python3
"""
Script to populate login_logs table with sample data for testing
"""

import os
import sys
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import LoginLog

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Database connection
engine = create_engine("sqlite:///./dlp.db")
Session = sessionmaker(bind=engine)
session = Session()

def populate_login_logs():
    """Add sample login attempt records to the database"""
    
    # Sample login attempt data
    sample_logs = [
        {
            "username": "admin",
            "ip_address": "192.168.1.100",
            "device": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "location": "Screen: 1920x1080, Timezone: America/New_York",
            "timestamp": datetime.utcnow() - timedelta(hours=2)
        },
        {
            "username": "john.doe",
            "ip_address": "203.0.113.45",
            "device": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
            "location": "Screen: 1440x900, Timezone: Europe/London",
            "timestamp": datetime.utcnow() - timedelta(hours=5)
        },
        {
            "username": "sarah.smith",
            "ip_address": "198.51.100.23",
            "device": "Mozilla/5.0 (X11; Linux x86_64)",
            "location": "Screen: 1366x768, Timezone: Asia/Tokyo",
            "timestamp": datetime.utcnow() - timedelta(days=1)
        },
        {
            "username": "admin",
            "ip_address": "192.168.1.100",
            "device": "Python-requests/2.28.1",
            "location": "Screen: Unknown, Timezone: UTC",
            "timestamp": datetime.utcnow() - timedelta(days=2)
        },
        {
            "username": "guest",
            "ip_address": "10.0.0.1",
            "device": "curl/7.68.0",
            "location": "Screen: Unknown, Timezone: America/Los_Angeles",
            "timestamp": datetime.utcnow() - timedelta(days=3)
        },
        {
            "username": "test.user",
            "ip_address": "172.16.0.1",
            "device": "PostmanRuntime/7.29.0",
            "location": "Screen: 1920x1080, Timezone: Europe/Berlin",
            "timestamp": datetime.utcnow() - timedelta(days=4)
        },
        {
            "username": "alice.wilson",
            "ip_address": "203.0.113.99",
            "device": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "location": "Screen: 2560x1440, Timezone: America/Chicago",
            "timestamp": datetime.utcnow() - timedelta(days=5)
        },
        {
            "username": "bob.johnson",
            "ip_address": "198.51.100.77",
            "device": "Safari/605.1.15",
            "location": "Screen: 375x812, Timezone: Asia/Singapore",
            "timestamp": datetime.utcnow() - timedelta(days=6)
        }
    ]
    
    try:
        # Clear existing data
        session.query(LoginLog).delete()
        
        # Add sample data
        for log_data in sample_logs:
            login_log = LoginLog(**log_data)
            session.add(login_log)
        
        session.commit()
        print("✅ Successfully populated login_logs table with sample data!")
        print(f"📊 Added {len(sample_logs)} login attempt records")
        
    except Exception as e:
        session.rollback()
        print(f"❌ Error populating login logs: {str(e)}")
    finally:
        session.close()

if __name__ == "__main__":
    populate_login_logs()
