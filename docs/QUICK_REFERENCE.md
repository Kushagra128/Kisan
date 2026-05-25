# 🚀 Quick Reference Guide

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [API Endpoints](#api-endpoints)
- [Environment Variables](#environment-variables)
- [Common Commands](#common-commands)
- [Troubleshooting](#troubleshooting)
- [Documentation Links](#documentation-links)

---

## Quick Start

### 1. Setup & Run Locally

```bash
# Clone repository
git clone <your-repo-url>
cd KisanAPI

# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
echo "DATABASE_URL=postgresql://user:pass@localhost:5432/kisan_db" > .env
echo "DISABLE_EMBEDDINGS=false" >> .env

# Run application
uvicorn main:app --reload
```

### 2. Open Chatbot

Open `chatbot.html` in your browser.

---

## API Endpoints

### Base URL

- **Local**: `http://localhost:8000`
- **Production**: `https://your-app.onrender.com`

### Endpoints

| Method | Endpoint          | Description       | Example                                                                                               |
| ------ | ----------------- | ----------------- | ----------------------------------------------------------------------------------------------------- |
| GET    | `/`               | Health check      | `curl http://localhost:8000/`                                                                         |
| GET    | `/crop-questions` | List all problems | `curl http://localhost:8000/crop-questions`                                                           |
| GET    | `/search?q=query` | Search (GET)      | `curl "http://localhost:8000/search?q=अनार"`                                                          |
| POST   | `/search`         | Search (POST)     | `curl -X POST -H "Content-Type: application/json" -d '{"query":"अनार"}' http://localhost:8000/search` |

### Example Response

```json
[
	{
		"id": 30,
		"crop": "अनार",
		"problem": "फल खट्टे हैं",
		"solution": "फलों के मीठे होने के लिए पोटाश का प्रयोग करें...",
		"keywords": "खट्टा, मीठे, पकने, स्वाद",
		"score": 0.95
	}
]
```

---

## Environment Variables

### Required

```env
DATABASE_URL=postgresql://user:password@host:5432/database
```

### Optional

```env
# Disable embeddings for low-memory environments (< 1GB RAM)
DISABLE_EMBEDDINGS=false

# Database connection pool settings
DB_POOL_SIZE=5
DB_MAX_OVERFLOW=10
```

---

## Common Commands

### Development

```bash
# Run development server
uvicorn main:app --reload

# Run on specific port
uvicorn main:app --reload --port 8080

# Run with specific host
uvicorn main:app --reload --host 0.0.0.0
```

### Database

```bash
# Connect to PostgreSQL
psql $DATABASE_URL

# Check pgvector extension
psql $DATABASE_URL -c "SELECT * FROM pg_extension WHERE extname='vector';"

# Count records
psql $DATABASE_URL -c "SELECT COUNT(*) FROM crop_questions;"
```

### Python

```bash
# Install dependencies
pip install -r requirements.txt

# Freeze dependencies
pip freeze > requirements.txt

# Check Python version
python --version

# Activate virtual environment
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

### Git

```bash
# Check status
git status

# Add all changes
git add .

# Commit changes
git commit -m "Your message"

# Push to GitHub
git push origin main

# Pull latest changes
git pull origin main
```

---

## Troubleshooting

### Issue: Port already in use

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Issue: Module not found

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Issue: Database connection error

```bash
# Check DATABASE_URL
echo $DATABASE_URL  # Linux/Mac
echo %DATABASE_URL%  # Windows

# Test connection
psql $DATABASE_URL -c "SELECT 1;"
```

### Issue: Memory error (embeddings)

```env
# Set in .env file
DISABLE_EMBEDDINGS=true
```

### Issue: CORS error in chatbot

Update `main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Or specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Documentation Links

### Core Documentation

- [README](../README.md) - Main documentation
- [Project Structure](PROJECT_STRUCTURE.md) - Code organization
- [Cleanup Summary](../CLEANUP_SUMMARY.md) - Recent changes

### Deployment Guides

- [Deployment Requirements](DEPLOYMENT_REQUIREMENTS.md) - System requirements
- [Oracle Cloud Free Setup](ORACLE_CLOUD_FREE_SETUP.md) - Free 4GB RAM
- [Render Setup](RENDER_SETUP.md) - Free 512MB RAM
- [Platform Comparison](PLATFORM_COMPARISON.md) - Compare options

### Feature Guides

- [Chatbot Integration](CHATBOT_INTEGRATION_GUIDE.md) - Integrate chatbot
- [Voice Feature](VOICE_FEATURE_FINAL.md) - Voice input details

---

## File Locations

### Core Files

```
main.py                 # FastAPI application
models.py              # Database models
services.py            # Search logic
embedding_service.py   # AI embeddings
db.py                  # Database connection
schema.py              # Pydantic schemas
chatbot.html           # Web chatbot
```

### Configuration

```
requirements.txt       # Python dependencies
.python-version        # Python 3.11.9
Procfile              # Render deployment
render.yaml           # Render service config
.env                  # Environment variables
.gitignore            # Git ignore rules
```

### Documentation

```
README.md                              # Main docs
CLEANUP_SUMMARY.md                     # Cleanup log
docs/QUICK_REFERENCE.md                # This file
docs/PROJECT_STRUCTURE.md              # Code structure
docs/DEPLOYMENT_REQUIREMENTS.md        # Deploy requirements
docs/ORACLE_CLOUD_FREE_SETUP.md        # Oracle setup
docs/RENDER_SETUP.md                   # Render setup
docs/PLATFORM_COMPARISON.md            # Platform comparison
docs/CHATBOT_INTEGRATION_GUIDE.md      # Chatbot guide
docs/VOICE_FEATURE_FINAL.md            # Voice feature
```

---

## Keyboard Shortcuts (VS Code)

| Shortcut           | Action          |
| ------------------ | --------------- |
| `Ctrl + ``         | Toggle terminal |
| `Ctrl + P`         | Quick file open |
| `Ctrl + Shift + P` | Command palette |
| `Ctrl + /`         | Toggle comment  |
| `Ctrl + S`         | Save file       |
| `Ctrl + F`         | Find in file    |
| `Ctrl + Shift + F` | Find in project |

---

## Useful URLs

### Local Development

- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Chatbot: Open `chatbot.html` in browser

### Production (Example)

- API: https://your-app.onrender.com
- Docs: https://your-app.onrender.com/docs

---

## Quick Tips

### 1. Test API Quickly

```bash
# Health check
curl http://localhost:8000/

# Search
curl "http://localhost:8000/search?q=अनार"
```

### 2. Check Logs

```bash
# View recent logs
tail -f logs/app.log

# Render logs
render logs -t <service-name>
```

### 3. Update Dependencies

```bash
# Update all packages
pip install --upgrade -r requirements.txt

# Update specific package
pip install --upgrade fastapi
```

### 4. Database Backup

```bash
# Backup database
pg_dump $DATABASE_URL > backup.sql

# Restore database
psql $DATABASE_URL < backup.sql
```

### 5. Performance Testing

```bash
# Install Apache Bench
# Windows: Download from Apache website
# Linux: sudo apt install apache2-utils

# Test API
ab -n 1000 -c 10 http://localhost:8000/
```

---

## Support

### Getting Help

1. Check [documentation](../README.md)
2. Review [troubleshooting](#troubleshooting)
3. Check API docs at `/docs` endpoint
4. Open GitHub issue

### Reporting Bugs

Include:

- Error message
- Steps to reproduce
- Environment (OS, Python version)
- Logs

---

**Last Updated**: May 22, 2026
**Quick Reference Version**: 1.0
