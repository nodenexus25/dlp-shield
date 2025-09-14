#!/usr/bin/env python3
"""
DLP Shield Production Startup Script

This script handles production deployment with proper configuration,
database initialization, and service health checks.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_environment():
    """Check if all required environment variables are set"""
    required_vars = [
        'JWT_SECRET',
        'EMAIL_USER',
        'EMAIL_PASS'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set these variables or create a .env file")
        return False
    
    print("✅ Environment variables check passed")
    return True

def setup_directories():
    """Create necessary directories"""
    directories = ['uploads', 'quarantine', 'logs', 'models']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def install_dependencies():
    """Install Python dependencies"""
    print("📦 Installing dependencies...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'], 
                      check=True, capture_output=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def initialize_database():
    """Initialize database with tables"""
    print("🗄️ Initializing database...")
    try:
        from models import Base
        from utils.db import engine
        
        Base.metadata.create_all(bind=engine)
        print("✅ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Failed to initialize database: {e}")
        return False

def start_server():
    """Start the FastAPI server"""
    host = os.getenv('APP_HOST', '0.0.0.0')
    port = int(os.getenv('APP_PORT', 8000))
    workers = int(os.getenv('WORKERS', 1))
    
    print(f"🚀 Starting DLP Shield server on {host}:{port}")
    
    cmd = [
        'uvicorn',
        'main:app',
        '--host', host,
        '--port', str(port),
        '--workers', str(workers),
        '--access-log',
        '--log-level', os.getenv('LOG_LEVEL', 'info').lower()
    ]
    
    if os.getenv('DEBUG', 'False').lower() != 'true':
        cmd.append('--no-reload')
    
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Server failed to start: {e}")
        return False
    
    return True

def main():
    """Main startup function"""
    print("🛡️ DLP Shield Production Startup")
    print("=" * 40)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Setup directories
    setup_directories()
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Initialize database
    if not initialize_database():
        sys.exit(1)
    
    # Start server
    if not start_server():
        sys.exit(1)

if __name__ == '__main__':
    main()