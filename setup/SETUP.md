# 🌾 Kisan AI — Complete Setup Guide

**GitHub:** https://github.com/Kushagra128/Kisan

This guide sets up the full project from scratch on any Windows machine.

---

## 📋 What You Need

| Tool           | Version | Download                                   |
| -------------- | ------- | ------------------------------------------ |
| Python         | 3.11+   | https://python.org/downloads               |
| Docker Desktop | Latest  | https://docker.com/products/docker-desktop |
| Git            | Latest  | https://git-scm.com                        |

---

## Step 1 — Clone the Project

Open Command Prompt or PowerShell and run:

```cmd
git clone https://github.com/Kushagra128/Kisan.git
cd Kisan
```

---

## Step 2 — Create Virtual Environment

```cmd
python -m venv .venv
.venv\Scripts\activate
```

You should see `(.venv)` in your terminal prompt.

---

## Step 3 — Install Python Dependencies

```cmd
pip install -r requirements.txt
```

This installs FastAPI, SQLAlchemy, sentence-transformers, pgvector, vosk, and all other packages.

> ⏳ Takes 2–5 minutes depending on internet speed (~1.5GB total)

---

## Step 4 — Download the Embedding Model

The model downloads automatically on first use, but you can pre-download it:

```cmd
python setup\download_model.py
```

This saves the model to `C:\Users\YourName\.cache\sentence_transformers\`

> 📦 Model size: ~420MB  
> Model name: `paraphrase-multilingual-MiniLM-L12-v2`  
> Supports Hindi, English, and 50+ languages

---

## Step 5 — Start PostgreSQL with pgvector (Docker)

Make sure Docker Desktop is running, then:

```cmd
docker run -d --name kisan-db -e POSTGRES_PASSWORD=admin123 -e POSTGRES_USER=querymind -e POSTGRES_DB=Kisan_AI -p 5051:5432 pgvector/pgvector:pg16
```

Verify it's running:

```cmd
docker ps
```

You should see `kisan-db` with status `Up`.

---

## Step 6 — Configure Environment

```cmd
copy .env.example .env
```

The default `.env` content is already correct for the Docker setup above:

```env
DATABASE_URL=postgresql://querymind:admin123@localhost:5051/Kisan_AI
```

No changes needed if you used the exact Docker command in Step 5.

---

## Step 7 — Download Vosk Hindi Model (for Voice Features)

1. Go to: https://alphacephei.com/vosk/models
2. Find and download: **`vosk-model-small-hi-0.22.zip`** (~50MB)
3. Extract the zip file
4. Move the extracted folder into your project:

```
Kisan\
└── vosk-model-small-hi-0.22\   ← place here (next to main.py)
    ├── am\
    ├── conf\
    ├── graph\
    └── ...
```

---

## Step 8 — Run the API

```cmd
.venv\Scripts\uvicorn.exe main:app --reload --host 0.0.0.0 --port 8000
```

You should see:

```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

---

## Step 9 — Initialize the Database

Open a new terminal (keep the API running) and run:

```cmd
curl -X POST http://localhost:8000/init-db
```

Expected response:

```json
{ "message": "Database tables created successfully" }
```

---

## Step 10 — Load Your Data

You need to import the crop solutions data into the database.

### Option A: Import from a SQL backup file

If you have a backup file (`kisan_backup.sql`):

```cmd
docker exec -i kisan-db psql -U querymind -d Kisan_AI < kisan_backup.sql
```

### Option B: Generate embeddings for existing data

If data is already in the database:

```cmd
curl -X POST http://localhost:8000/generate-embeddings
```

> ⏳ Takes ~2 minutes for 1513 records (~40ms per record)

---

## Step 11 — Verify Everything Works

```cmd
curl http://localhost:8000/health
```

Expected:

```json
{
	"status": "healthy",
	"model_loaded": true,
	"database_connected": true,
	"voice_model_loaded": true
}
```

---

## Step 12 — Test the API

**Text search:**

```cmd
curl "http://localhost:8000/search?q=tomato pest"
```

**Open chatbot:**

```
http://localhost:8000/chatbot
```

**API docs:**

```
http://localhost:8000/docs
```

---

## 🔁 Starting the Project Again (After Restart)

Every time you restart your PC:

```cmd
# 1. Start Docker Desktop (from Start menu)

# 2. Start the database container
docker start kisan-db

# 3. Activate virtual environment
cd Kisan
.venv\Scripts\activate

# 4. Run the API
.venv\Scripts\uvicorn.exe main:app --reload --host 0.0.0.0 --port 8000
```

---

## 🧪 Testing with Postman

1. Open Postman
2. Click **Import**
3. Select `KisanAPI.postman_collection.json` from the project folder
4. All 12 endpoints are ready to test

---

## ❗ Troubleshooting

| Problem                     | Solution                                                   |
| --------------------------- | ---------------------------------------------------------- |
| `DATABASE_URL not set`      | Make sure `.env` file exists and has the correct URL       |
| `docker: command not found` | Start Docker Desktop first                                 |
| `port 5051 already in use`  | Change port in docker command and `.env`                   |
| `Model not loaded`          | First search request triggers download — wait ~30 seconds  |
| `Voice model not available` | Check `vosk-model-small-hi-0.22` folder is in project root |
| `pip install fails`         | Make sure `.venv` is activated (`(.venv)` in prompt)       |

---

## 📁 Final Project Structure

```
Kisan\
├── main.py                          # FastAPI app
├── services.py                      # Search logic
├── embedding_service.py             # AI embeddings
├── voice_service.py                 # Hindi STT
├── models.py                        # Database models
├── db.py                            # DB connection
├── schema.py                        # API schemas
├── chatbot.html                     # Web chatbot
├── requirements.txt                 # Dependencies
├── .env                             # Your config (not in git)
├── .env.example                     # Config template
├── KisanAPI.postman_collection.json # API tests
├── setup\
│   ├── SETUP.md                     # This file
│   └── download_model.py            # Model pre-downloader
└── vosk-model-small-hi-0.22\        # Voice model (not in git)
```
