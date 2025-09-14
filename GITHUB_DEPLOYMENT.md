# 🚀 GitHub Deployment Guide

This guide covers deploying DLP Shield using GitHub and various hosting platforms.

## 📋 Pre-Deployment Checklist

### 1. Repository Setup

- [ ] Create GitHub repository
- [ ] Add all necessary files
- [ ] Configure .gitignore
- [ ] Set up branch protection rules
- [ ] Add repository secrets

### 2. Environment Configuration

- [ ] Create production .env file
- [ ] Generate secure JWT secret
- [ ] Configure email settings
- [ ] Set up external API keys
- [ ] Configure database connection

### 3. Security Setup

- [ ] Review security settings
- [ ] Enable vulnerability alerts
- [ ] Set up code scanning
- [ ] Configure dependency updates

## 🔧 GitHub Repository Setup

### 1. Create Repository

```bash
# Initialize git repository
git init
git add .
git commit -m "Initial commit: DLP Shield v1.0"

# Add GitHub remote
git remote add origin https://github.com/nodenexus25/dlp-shield.git
git branch -M main
git push -u origin main
```

### 2. Repository Secrets

Add these secrets in GitHub Settings > Secrets and variables > Actions:

| Secret Name | Description | Example |
|-------------|-------------|----------|
| `DOCKER_USERNAME` | Docker Hub username | `nodenexus25` |
| `DOCKER_PASSWORD` | Docker Hub password/token | `dckr_pat_...` |
| `JWT_SECRET` | JWT signing secret | `super-secret-key-32-chars` |
| `EMAIL_USER` | SMTP email username | `alerts@yourdomain.com` |
| `EMAIL_PASS` | SMTP email password | `app-specific-password` |
| `ABUSEIPDB_KEY` | AbuseIPDB API key | `your-api-key` |
| `VT_API` | VirusTotal API key | `your-vt-api-key` |
| `DATABASE_URL` | Production database URL | `postgresql://...` |

### 3. Branch Protection

Configure branch protection for `main`:

1. Go to Settings > Branches
2. Add rule for `main` branch
3. Enable:
   - Require pull request reviews
   - Require status checks to pass
   - Require branches to be up to date
   - Include administrators

## 🐳 Docker Hub Deployment

### 1. Docker Hub Setup

1. Create Docker Hub account
2.1. Create repository: `nodenexus25/dlp-shield`
3. Generate access token
4. Add secrets to GitHub repository

### 2. Automated Builds

The GitHub Actions workflow automatically:
- Builds Docker image on push to main
- Pushes to Docker Hub with tags:
  - `latest`
  - `{commit-sha}`

### 3. Manual Docker Deployment

```bash
# Pull and run the image
docker pull nodenexus25/dlp-shield:latest

# Run with environment variables
docker run -d \
  --name dlp-shield \
  -p 8000:8000 \
  -e JWT_SECRET="your-secret" \
  -e EMAIL_USER="your-email" \
  -e EMAIL_PASS="your-password" \
  nodenexus25/dlp-shield:latest
```

## ☁️ Cloud Platform Deployments

### 1. Heroku Deployment

#### Setup
```bash
# Install Heroku CLI
# Create Heroku app
heroku create dlp-shield-app

# Set environment variables
heroku config:set JWT_SECRET="your-secret"
heroku config:set EMAIL_USER="your-email"
heroku config:set EMAIL_PASS="your-password"

# Add PostgreSQL addon
heroku addons:create heroku-postgresql:hobby-dev

# Deploy
git push heroku main
```

#### Procfile
Create `Procfile` in root directory:
```
web: cd Back-end && uvicorn main:app --host 0.0.0.0 --port $PORT
```

#### Runtime
Create `runtime.txt`:
```
python-3.11.6
```

### 2. Railway Deployment

1. Connect GitHub repository to Railway
2. Set environment variables in Railway dashboard
3. Deploy automatically on push

#### railway.json
```json
{
  "build": {
    "builder": "DOCKERFILE",
    "dockerfilePath": "Back-end/Dockerfile"
  },
  "deploy": {
    "startCommand": "uvicorn main:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/health"
  }
}
```

### 3. Render Deployment

#### render.yaml
```yaml
services:
  - type: web
    name: dlp-shield
    env: python
    buildCommand: "cd Back-end && pip install -r requirements.txt"
    startCommand: "cd Back-end && uvicorn main:app --host 0.0.0.0 --port $PORT"
    healthCheckPath: /health
    envVars:
      - key: JWT_SECRET
        sync: false
      - key: EMAIL_USER
        sync: false
      - key: EMAIL_PASS
        sync: false

  - type: pserv
    name: dlp-shield-db
    env: postgresql
    plan: free
```

### 4. Google Cloud Run

```bash
# Build and deploy
gcloud run deploy dlp-shield \
  --source ./Back-end \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars JWT_SECRET="your-secret",EMAIL_USER="your-email"
```

### 5. AWS ECS/Fargate

#### Task Definition
```json
{
  "family": "dlp-shield",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "dlp-shield",
      "image": "nodenexus25/dlp-shield:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "JWT_SECRET", "value": "your-secret"},
        {"name": "EMAIL_USER", "value": "your-email"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/dlp-shield",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

## 🌐 Frontend Deployment

### 1. GitHub Pages

1. Enable GitHub Pages in repository settings
2. Set source to `main` branch
3. Configure custom domain (optional)

#### GitHub Actions for Pages
```yaml
name: Deploy to GitHub Pages

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4
    
    - name: Setup Pages
      uses: actions/configure-pages@v3
    
    - name: Upload artifact
      uses: actions/upload-pages-artifact@v2
      with:
        path: './Front-End'
    
    - name: Deploy to GitHub Pages
      uses: actions/deploy-pages@v2
```

### 2. Netlify

1. Connect GitHub repository to Netlify
2. Set build settings:
   - Build command: (none)
   - Publish directory: `Front-End`
3. Configure environment variables
4. Set up custom domain

### 3. Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
cd Front-End
vercel --prod
```

#### vercel.json
```json
{
  "functions": {
    "api/**/*.py": {
      "runtime": "python3.9"
    }
  },
  "rewrites": [
    {
      "source": "/api/(.*)",
      "destination": "https://your-backend-url.com/$1"
    }
  ]
}
```

## 🔄 CI/CD Pipeline

### GitHub Actions Workflow

The included `.github/workflows/ci.yml` provides:

1. **Testing**: Automated tests on multiple Python versions
2. **Security**: Security scanning with Bandit and Safety
3. **Docker**: Automated Docker builds and pushes
4. **Deployment**: Automated deployment to production
5. **Release**: Automated release creation

### Customizing Deployment

Modify the `deploy` job in `.github/workflows/ci.yml`:

```yaml
deploy:
  runs-on: ubuntu-latest
  needs: [docker]
  if: github.ref == 'refs/heads/main'
  environment: production
  
  steps:
  - uses: actions/checkout@v4
  
  # Add your specific deployment steps
  - name: Deploy to your platform
    run: |
      # Example: Deploy to Railway
      curl -X POST "https://api.railway.app/v1/projects/$PROJECT_ID/deployments" \
        -H "Authorization: Bearer $RAILWAY_TOKEN" \
        -H "Content-Type: application/json" \
        -d '{"image": "nodenexus25/dlp-shield:${{ github.sha }}"}'
    env:
      RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
      PROJECT_ID: ${{ secrets.RAILWAY_PROJECT_ID }}
```

## 🔒 Production Security

### 1. Environment Variables

```bash
# Production environment variables
JWT_SECRET="$(openssl rand -base64 32)"
EMAIL_USER="alerts@yourdomain.com"
EMAIL_PASS="your-app-password"
DATABASE_URL="postgresql://user:pass@host:5432/dbname"
REDIS_URL="redis://user:pass@host:6379"
ALLOWED_ORIGINS="https://yourdomain.com"
HTTPS_ONLY="true"
DEBUG="false"
```

### 2. SSL/TLS Configuration

```nginx
# Nginx SSL configuration
server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    
    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 📊 Monitoring and Logging

### 1. Application Monitoring

```python
# Add to main.py
from prometheus_client import Counter, Histogram, generate_latest

# Metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path).inc()
    REQUEST_DURATION.observe(duration)
    
    return response

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

### 2. Log Aggregation

```yaml
# docker-compose.yml addition
services:
  dlp-backend:
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

## 🚨 Troubleshooting

### Common Issues

1. **Build Failures**
   ```bash
   # Check GitHub Actions logs
   # Verify all secrets are set
   # Check Dockerfile syntax
   ```

2. **Database Connection**
   ```bash
   # Verify DATABASE_URL format
   # Check network connectivity
   # Verify credentials
   ```

3. **Environment Variables**
   ```bash
   # Check all required variables are set
   # Verify no typos in variable names
   # Check for special characters in values
   ```

### Health Checks

```bash
# Test application health
curl https://yourdomain.com/health

# Test API endpoints
curl -X POST -F "file=@test.txt" https://yourdomain.com/scan

# Check logs
docker logs dlp-shield
```

## 📚 Additional Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Docker Hub Documentation](https://docs.docker.com/docker-hub/)
- [Heroku Python Guide](https://devcenter.heroku.com/articles/getting-started-with-python)
- [Railway Documentation](https://docs.railway.app/)
- [Render Documentation](https://render.com/docs)

---

**Ready to deploy DLP Shield to the world! 🚀**