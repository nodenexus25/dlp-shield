# DLP Shield - GitHub Deployment Script
# This script helps deploy the DLP Shield project to GitHub

Write-Host "🛡️ DLP Shield - GitHub Deployment Script" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan

# Check if git is installed
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Git is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Git from https://git-scm.com/" -ForegroundColor Yellow
    exit 1
}

# Check if we're in the right directory
if (-not (Test-Path "README.md")) {
    Write-Host "❌ Please run this script from the DLP Shield root directory" -ForegroundColor Red
    exit 1
}

Write-Host "📋 Pre-deployment checklist:" -ForegroundColor Yellow
Write-Host "1. ✅ Create GitHub repository: https://github.com/nodenexus25/dlp-shield" -ForegroundColor Green
Write-Host "2. ✅ Configure repository secrets (see GITHUB_DEPLOYMENT.md)" -ForegroundColor Green
Write-Host "3. ✅ Review .env.example and update production values" -ForegroundColor Green

$confirm = Read-Host "\nDo you want to continue with deployment? (y/N)"
if ($confirm -ne 'y' -and $confirm -ne 'Y') {
    Write-Host "Deployment cancelled." -ForegroundColor Yellow
    exit 0
}

Write-Host "\n🚀 Starting deployment..." -ForegroundColor Cyan

# Initialize git repository if not already done
if (-not (Test-Path ".git")) {
    Write-Host "📦 Initializing Git repository..." -ForegroundColor Blue
    git init
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to initialize Git repository" -ForegroundColor Red
        exit 1
    }
}

# Add all files
Write-Host "📁 Adding files to Git..." -ForegroundColor Blue
git add .
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to add files to Git" -ForegroundColor Red
    exit 1
}

# Check if there are changes to commit
$status = git status --porcelain
if ($status) {
    # Commit changes
    Write-Host "💾 Committing changes..." -ForegroundColor Blue
    git commit -m "Initial commit: DLP Shield v1.0 - Production Ready
    
    ✨ Features:
    - Complete Data Loss Prevention system
    - Document scanning (PDF, DOCX, XLSX, TXT)
    - Pattern recognition (Aadhaar, PAN, DOB, AWS Keys, etc.)
    - NLP analysis with DistilBERT
    - Malware detection with YARA and VirusTotal
    - Real-time alerts and monitoring
    - Modern web interface with Tailwind CSS
    - Docker containerization
    - CI/CD pipeline with GitHub Actions
    - Comprehensive documentation
    
    🛡️ Security:
    - Input validation and sanitization
    - JWT authentication
    - SQL injection protection
    - XSS prevention
    - Security headers
    - Dependency scanning
    
    🚀 Deployment:
    - Docker and Docker Compose
    - Multiple cloud platform support
    - Production-ready configuration
    - Health monitoring
    - Automated testing"
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to commit changes" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "ℹ️ No changes to commit" -ForegroundColor Yellow
}

# Set main branch
Write-Host "🌿 Setting main branch..." -ForegroundColor Blue
git branch -M main
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to set main branch" -ForegroundColor Red
    exit 1
}

# Add remote origin
Write-Host "🔗 Adding GitHub remote..." -ForegroundColor Blue
$remoteExists = git remote get-url origin 2>$null
if (-not $remoteExists) {
    git remote add origin https://github.com/nodenexus25/dlp-shield.git
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Failed to add remote origin" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "ℹ️ Remote origin already exists" -ForegroundColor Yellow
}

# Push to GitHub
Write-Host "⬆️ Pushing to GitHub..." -ForegroundColor Blue
git push -u origin main
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to push to GitHub" -ForegroundColor Red
    Write-Host "\n🔧 Troubleshooting:" -ForegroundColor Yellow
    Write-Host "1. Make sure the repository exists: https://github.com/nodenexus25/dlp-shield" -ForegroundColor White
    Write-Host "2. Check your GitHub authentication (token or SSH key)" -ForegroundColor White
    Write-Host "3. Verify repository permissions" -ForegroundColor White
    exit 1
}

Write-Host "\n🎉 Deployment completed successfully!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green
Write-Host "\n📍 Your repository: https://github.com/nodenexus25/dlp-shield" -ForegroundColor Cyan
Write-Host "📚 Documentation: https://github.com/nodenexus25/dlp-shield#readme" -ForegroundColor Cyan
Write-Host "🔧 Issues: https://github.com/nodenexus25/dlp-shield/issues" -ForegroundColor Cyan
Write-Host "\n🚀 Next steps:" -ForegroundColor Yellow
Write-Host "1. Configure repository secrets (see GITHUB_DEPLOYMENT.md)" -ForegroundColor White
Write-Host "2. Enable GitHub Pages (optional)" -ForegroundColor White
Write-Host "3. Set up branch protection rules" -ForegroundColor White
Write-Host "4. Configure deployment platform" -ForegroundColor White
Write-Host "5. Set up custom domain (optional)" -ForegroundColor White

Write-Host "\n✨ Happy coding! 🛡️" -ForegroundColor Magenta