# 🌾 Kisan AI API

An offline-capable, Hindi-first crop advisory API built with FastAPI. Farmers can ask questions about crop diseases, pests, and nutrition in Hindi (or English) and get instant solutions — via text or voice.

---

## ✨ Features

- 🔍 **Semantic Search** — pgvector + multilingual embeddings for accurate results
- 🎤 **Voice Input (STT)** — Offline Hindi speech-to-text using Vosk
- 🔗 **Voice Search** — Single endpoint: upload audio → transcript → solution
- 💬 **Web Chatbot** — Fully offline chat UI (no CDN dependencies)
- 🌐 **Hindi + English** — Bilingual crop name detection and search
- 📦 **100% Offline** — Runs without internet after initial setup

---

## 🛠️ Tech Stack

| Layer      | Technology                              |
| ---------- | --------------------------------------- |
| API        | FastAPI, Python 3.13                    |
| Database   | PostgreSQL + pgvector                   |
| Embeddings | `paraphrase-multilingual-MiniLM-L12-v2` |
| STT        | Vosk (offline Hindi model)              |
| ORM        | SQLAlchemy                              |

---

## 📁 Project Structure

```
KisanAPI/
├── main.py                        # FastAPI app, all endpoints
├── services.py                    # Hybrid search logic (semantic + keyword boost)
├── embedding_service.py           # Sentence Transformer singleton
├── voice_service.py               # Vosk STT singleton
├── models.py                      # SQLAlchemy models (pgvector)
├── db.py                          # DB engine, session, pgvector setup
├── schema.py                      # Pydantic request/response schemas
├── chatbot.html                   # Offline web chatbot UI
├── requirements.txt               # Python dependencies
├── KisanAPI.postman_collection.json  # Postman collection for all endpoints
├── Procfile                       # For Render/Railway deployment
├── render.yaml                    # Render deployment config
└── .env.example                   # Environment variable template
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- PostgreSQL with **pgvector** extension
- Vosk Hindi model (for voice features)

### 1. Clone & install

```bash
git clone https://github.com/your-username/KisanAPI.git
cd KisanAPI

python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

pip install -r requirements.txt
```

### 2. Set up environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/kisan_db
```

### 3. Set up PostgreSQL with pgvector

**Option A — Docker (recommended):**

```bash
docker run -d --name kisan-db \
  -e POSTGRES_PASSWORD=password \
  -e POSTGRES_USER=user \
  -e POSTGRES_DB=kisan_db \
  -p 5432:5432 \
  pgvector/pgvector:pg16
```

**Option B — Local PostgreSQL:**
Install pgvector extension, then:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### 4. Initialize database & generate embeddings

```bash
# Create tables
curl -X POST http://localhost:8000/init-db

# Generate embeddings for all records
curl -X POST http://localhost:8000/generate-embeddings
```

### 5. Run the API

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Chatbot: http://localhost:8000/chatbot

---

## 🎤 Voice Setup (Optional)

Download the Vosk Hindi model and place it in the project root:

```
KisanAPI/
└── vosk-model-small-hi-0.22/   ← place here
```

Download: https://alphacephei.com/vosk/models → `vosk-model-small-hi-0.22`

---

## 📡 API Endpoints

| Method | Endpoint               | Description                              |
| ------ | ---------------------- | ---------------------------------------- |
| GET    | `/`                    | Root check                               |
| GET    | `/health`              | System health (model, DB, voice)         |
| GET    | `/search?q=...`        | Search by query param — returns top 10   |
| POST   | `/search`              | Search by JSON body — returns top 1      |
| POST   | `/voice`               | Audio → transcript (STT only)            |
| POST   | `/voice-search`        | Audio → transcript → solution (one shot) |
| GET    | `/all`                 | All records                              |
| POST   | `/init-db`             | Create DB tables                         |
| POST   | `/generate-embeddings` | Fill missing embeddings                  |
| GET    | `/chatbot`             | Serve chatbot HTML                       |

### Example — Text Search

```bash
curl "http://localhost:8000/search?q=टमाटर में कीड़े लग गए हैं"
```

```json
[
	{
		"id": 956,
		"problem": "टमाटर के पौधे में कीट लगे हैं...",
		"solution": "क्लोरपाइरीफास 50%+ साइपरमेथिन 5% ई०सी० 1 मिली प्रति लीटर पानी में घोल बनाकर छिड़काव करें।",
		"cropname": "टमाटर",
		"similarity_score": 1.09,
		"search_method": "semantic_crop",
		"detected_crop": "टमाटर"
	}
]
```

### Example — Voice Search

```bash
curl -X POST http://localhost:8000/voice-search \
  -F "audio=@query.wav"
```

```json
{
	"transcript": "आलू में अगेती झुलसा रोग है",
	"result": {
		"id": 308,
		"problem": "आलू के पौधों पर झुलसा रोग...",
		"solution": "कार्बेन्डाजिम 1.2 किग्रा...",
		"cropname": "आलू",
		"similarity_score": 0.873,
		"search_method": "semantic_crop",
		"detected_crop": "आलू"
	}
}
```

---

## 🧪 Testing with Postman

Import `KisanAPI.postman_collection.json` into Postman.

The collection includes all endpoints organized into groups:

- 🌐 General (root, health)
- 🔍 Search (GET & POST, Hindi & English)
- 🎤 Voice (STT only, voice-search)
- ⚙️ Admin (init-db, generate-embeddings, all)

---

## � Deployment

### Render

1. Push to GitHub
2. Create new Web Service on [render.com](https://render.com)
3. Set `DATABASE_URL` environment variable
4. Deploy — `render.yaml` is already configured

### Railway / Fly.io

Use the included `Procfile`:

```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

### Environment Variables

| Variable             | Required | Description                            |
| -------------------- | -------- | -------------------------------------- |
| `DATABASE_URL`       | ✅       | PostgreSQL connection string           |
| `DISABLE_EMBEDDINGS` | ❌       | Set `true` for low-memory environments |
| `VOSK_MODEL_PATH`    | ❌       | Custom path to Vosk model folder       |
| `CACHE_DIR`          | ❌       | Custom path for model cache            |

---

## 📄 License

MIT License — free to use for your projects.

---

**Made with ❤️ for Indian farmers** 🌾
