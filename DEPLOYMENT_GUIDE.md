# DLP Shield Deployment Guide

## Overview

DLP Shield is a comprehensive Data Loss Prevention system with a FastAPI backend and HTML/JavaScript frontend. This guide covers both development and production deployment scenarios.

## Prerequisites

- Python 3.11+
- Node.js 16+ (for frontend development)
- Docker & Docker Compose (for containerized deployment)
- PostgreSQL (for production database)
- Redis (optional, for session management)

## Quick Start (Development)

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd Back-end
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

5. **Initialize database:**
   ```bash
   python -c "from models import Base; from utils.db import engine; Base.metadata.create_all(bind=engine)"
   ```

6. **Start development server:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd Front-End
   ```

2. **Serve static files:**
   ```bash
   # Using Python's built-in server
   python -m http.server 3000
   
   # Or using Node.js serve
   npx serve -s . -l 3000
   ```

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Production Deployment

### Option 1: Docker Compose (Recommended)

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd DLP-Shield
   ```

2. **Configure environment:**
   ```bash
   cp Back-end/.env.example Back-end/.env
   # Edit Back-end/.env with production values
   ```

3. **Deploy with Docker Compose:**
   ```bash
   docker-compose up -d
   ```

4. **Access the application:**
   - Frontend: http://localhost
   - Backend API: http://localhost:8000

### Option 2: Manual Production Setup

#### Backend Deployment

1. **Prepare the server:**
   ```bash
   # Install system dependencies
   sudo apt update
   sudo apt install python3.11 python3.11-venv postgresql redis-server nginx
   ```

2. **Set up application:**
   ```bash
   cd /opt
   sudo git clone <repository-url> dlp-shield
   sudo chown -R $USER:$USER dlp-shield
   cd dlp-shield/Back-end
   ```

3. **Configure environment:**
   ```bash
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   # Edit .env with production settings
   ```

4. **Set up database:**
   ```bash
   sudo -u postgres createdb dlp_shield
   sudo -u postgres createuser dlpuser
   sudo -u postgres psql -c "ALTER USER dlpuser WITH PASSWORD 'your_password';"
   sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE dlp_shield TO dlpuser;"
   ```

5. **Initialize application:**
   ```bash
   python start_production.py
   ```

#### Frontend Deployment

1. **Configure Nginx:**
   ```bash
   sudo cp nginx.conf /etc/nginx/sites-available/dlp-shield
   sudo ln -s /etc/nginx/sites-available/dlp-shield /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl reload nginx
   ```

2. **Copy frontend files:**
   ```bash
   sudo cp -r Front-End/* /var/www/html/
   ```

### Option 3: Cloud Deployment

#### AWS ECS/Fargate

1. **Build and push Docker image:**
   ```bash
   docker build -t dlp-shield-backend ./Back-end
   docker tag dlp-shield-backend:latest <your-ecr-repo>/dlp-shield-backend:latest
   docker push <your-ecr-repo>/dlp-shield-backend:latest
   ```

2. **Deploy using ECS task definition**

#### Google Cloud Run

1. **Deploy backend:**
   ```bash
   gcloud run deploy dlp-shield-backend \
     --source ./Back-end \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated
   ```

2. **Deploy frontend to Cloud Storage + CDN**

## Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `SQLALCHEMY_DATABASE_URL` | Database connection string | `sqlite:///./dlp.db` | No |
| `JWT_SECRET` | JWT signing secret | - | Yes |
| `EMAIL_USER` | SMTP email username | - | Yes |
| `EMAIL_PASS` | SMTP email password | - | Yes |
| `ABUSEIPDB_KEY` | AbuseIPDB API key | - | No |
| `VT_API` | VirusTotal API key | - | No |
| `REDIS_HOST` | Redis host | `localhost` | No |
| `REDIS_PORT` | Redis port | `6379` | No |
| `APP_HOST` | Application host | `0.0.0.0` | No |
| `APP_PORT` | Application port | `8000` | No |
| `DEBUG` | Debug mode | `False` | No |
| `LOG_LEVEL` | Logging level | `INFO` | No |

### Security Considerations

1. **Change default secrets:**
   - Generate a strong JWT secret
   - Use secure database passwords
   - Configure proper CORS origins

2. **Enable HTTPS:**
   - Use SSL certificates (Let's Encrypt recommended)
   - Configure secure headers
   - Enable HSTS

3. **Database security:**
   - Use PostgreSQL in production
   - Enable connection encryption
   - Regular backups

4. **File upload security:**
   - Limit file sizes
   - Validate file types
   - Scan for malware

## Monitoring and Maintenance

### Health Checks

- Backend health: `GET /health`
- Database connectivity check included
- Service status monitoring

### Logging

- Application logs: `dlp_shield.log`
- Access logs via Nginx
- Error tracking and alerting

### Backup Strategy

1. **Database backups:**
   ```bash
   pg_dump dlp_shield > backup_$(date +%Y%m%d).sql
   ```

2. **File backups:**
   - Quarantined files
   - Upload directory
   - Configuration files

### Updates

1. **Pull latest changes:**
   ```bash
   git pull origin main
   ```

2. **Update dependencies:**
   ```bash
   pip install -r requirements.txt --upgrade
   ```

3. **Restart services:**
   ```bash
   docker-compose restart
   # or
   sudo systemctl restart dlp-shield
   ```

## Troubleshooting

### Common Issues

1. **Database connection errors:**
   - Check database credentials
   - Verify database server is running
   - Check network connectivity

2. **File upload failures:**
   - Check disk space
   - Verify upload directory permissions
   - Check file size limits

3. **NLP model loading errors:**
   - Ensure model files are present
   - Check available memory
   - Verify transformers library version

### Debug Mode

Enable debug mode for development:
```bash
export DEBUG=True
uvicorn main:app --reload
```

### Log Analysis

```bash
# View application logs
tail -f dlp_shield.log

# Check Docker logs
docker-compose logs -f dlp-backend

# Monitor system resources
htop
df -h
```

## Support

For issues and questions:
1. Check the logs for error messages
2. Review this deployment guide
3. Check the API documentation at `/docs`
4. Create an issue in the repository

## License

This project is licensed under the MIT License. See LICENSE file for details.