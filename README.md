# 🛡️ DLP Shield - Data Loss Prevention System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-009688.svg)](https://fastapi.tiangolo.com)
[![Docker](https://img.shields.io/badge/docker-%230db7ed.svg?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)

A comprehensive Data Loss Prevention (DLP) system built with FastAPI and modern web technologies. DLP Shield helps organizations protect sensitive data by detecting, monitoring, and preventing data leaks across various channels.

## ✨ Features

### 🔍 **Core Detection Capabilities**
- **Document Scanning**: PDF, DOCX, XLSX, TXT file analysis
- **Pattern Recognition**: Aadhaar, PAN, DOB, AWS Keys, Email, Phone detection
- **NLP Analysis**: Sentiment analysis using DistilBERT for content classification
- **Malware Detection**: YARA rules and VirusTotal integration
- **Fake Document Detection**: AI-powered document authenticity verification

### 🚨 **Security & Monitoring**
- **Real-time Alerts**: Email notifications and dashboard alerts
- **Behavioral Analysis**: User activity monitoring and anomaly detection
- **IP Reputation**: AbuseIPDB integration for threat intelligence
- **Session Management**: Redis-based session tracking
- **Audit Logging**: Comprehensive activity logs

### 🌐 **Web Interface**
- **Modern UI**: Responsive design with Tailwind CSS
- **File Upload**: Drag-and-drop file scanning interface
- **Dashboard**: Real-time monitoring and analytics
- **Alert Management**: Centralized alert viewing and management
- **Data Leak Checker**: Search for compromised data across platforms

### 🔧 **Enterprise Features**
- **RESTful API**: Complete API with OpenAPI documentation
- **Database Support**: SQLite (dev) / PostgreSQL (production)
- **Containerization**: Docker and Docker Compose support
- **Health Monitoring**: Built-in health checks and metrics
- **Production Ready**: Comprehensive deployment guides

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 16+ (for frontend development)
- Docker & Docker Compose (optional)
- PostgreSQL (for production)
- Redis (optional, for session management)

### 🐳 Docker Deployment (Recommended)

1. **Clone the repository:**
   ```bash
   git clone https://github.com/nodenexus25/dlp-shield.git
   cd dlp-shield
   ```

2. **Configure environment:**
   ```bash
   cp Back-end/.env.example Back-end/.env
   # Edit .env with your configuration
   ```

3. **Deploy with Docker Compose:**
   ```bash
   docker-compose up -d
   ```

4. **Access the application:**
   - Frontend: http://localhost
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### 💻 Local Development

#### Backend Setup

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

5. **Start development server:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

#### Frontend Setup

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

## 📖 Documentation

- **[Deployment Guide](DEPLOYMENT_GUIDE.md)** - Comprehensive deployment instructions
- **[API Documentation](http://localhost:8000/docs)** - Interactive API documentation
- **[Environment Configuration](.env.example)** - Environment variables reference

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   Database      │
│   (HTML/JS)     │◄──►│   (FastAPI)     │◄──►│   (SQLite/PG)   │
│   Tailwind CSS  │    │   Python 3.11   │    │   Redis Cache   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         └──────────────►│   Nginx         │◄─────────────┘
                        │   (Production)  │
                        └─────────────────┘
```

### Tech Stack

**Backend:**
- FastAPI (Python web framework)
- SQLAlchemy (ORM)
- Transformers (NLP)
- YARA (Malware detection)
- Redis (Session management)
- Alembic (Database migrations)

**Frontend:**
- HTML5/CSS3/JavaScript
- Tailwind CSS
- Responsive design

**Infrastructure:**
- Docker & Docker Compose
- Nginx (Reverse proxy)
- PostgreSQL (Production database)
- GitHub Actions (CI/CD)

## 🔧 Configuration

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
| `APP_PORT` | Application port | `8000` | No |

### Security Configuration

1. **Generate secure JWT secret:**
   ```bash
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

2. **Configure SMTP for alerts:**
   - Gmail: Use app-specific passwords
   - Other providers: Configure SMTP settings

3. **Set up external APIs:**
   - [AbuseIPDB](https://www.abuseipdb.com/api) for IP reputation
   - [VirusTotal](https://www.virustotal.com/gui/join-us) for malware scanning

## 🧪 Testing

### Run Tests

```bash
# Backend tests
cd Back-end
python -m pytest

# Test specific functionality
python test_alerts.py
python test_offline_mode.py
```

### Health Checks

```bash
# Check application health
curl http://localhost:8000/health

# Test file upload
curl -X POST -F "file=@test.txt" http://localhost:8000/scan
```

## 🚀 Deployment

### Production Deployment

1. **Using Docker Compose:**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

2. **Manual deployment:**
   ```bash
   cd Back-end
   python start_production.py
   ```

3. **Cloud deployment:**
   - AWS ECS/Fargate
   - Google Cloud Run
   - Azure Container Instances

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 for Python code
- Add tests for new features
- Update documentation
- Ensure all tests pass

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) for the excellent web framework
- [Transformers](https://huggingface.co/transformers/) for NLP capabilities
- [Tailwind CSS](https://tailwindcss.com/) for the UI framework
- [YARA](https://virustotal.github.io/yara/) for malware detection

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/nodenexus25/dlp-shield/issues)
- **Discussions**: [GitHub Discussions](https://github.com/nodenexus25/dlp-shield/discussions)
- **Documentation**: [Wiki](https://github.com/nodenexus25/dlp-shield/wiki)

## 🔮 Roadmap

- [ ] Machine Learning model training interface
- [ ] Advanced threat intelligence integration
- [ ] Multi-tenant support
- [ ] Mobile application
- [ ] Advanced analytics dashboard
- [ ] Integration with SIEM systems

---

**Made with ❤️ for data security and privacy protection**