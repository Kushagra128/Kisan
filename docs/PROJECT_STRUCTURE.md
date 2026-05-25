# 📁 Project Structure

## Overview

This document describes the organization of the Kisan API codebase.

## Directory Structure

```
KisanAPI/
├── 📄 main.py                          # FastAPI application entry point
├── 📄 models.py                        # SQLAlchemy database models
├── 📄 services.py                      # Business logic & search algorithms
├── 📄 embedding_service.py             # AI embeddings & model management
├── 📄 db.py                            # Database connection & session
├── 📄 schema.py                        # Pydantic schemas for validation
├── 📄 chatbot.html                     # Web chatbot interface
│
├── 📋 requirements.txt                 # Python dependencies
├── 📋 .python-version                  # Python version (3.11.9)
├── 📋 Procfile                         # Render deployment config
├── 📋 render.yaml                      # Render service config
├── 📋 .gitignore                       # Git ignore rules
├── 📋 .env                             # Environment variables (not in git)
├── 📄 README.md                        # Main documentation
│
├── 📁 docs/                            # Documentation folder
│   ├── DEPLOYMENT_REQUIREMENTS.md      # System requirements
│   ├── ORACLE_CLOUD_FREE_SETUP.md      # Free cloud deployment
│   ├── PLATFORM_COMPARISON.md          # Hosting platforms
│   ├── RENDER_SETUP.md                 # Render deployment
│   ├── CHATBOT_INTEGRATION_GUIDE.md    # Chatbot integration
│   ├── VOICE_FEATURE_FINAL.md          # Voice feature docs
│   └── PROJECT_STRUCTURE.md            # This file
│
├── 📁 .venv/                           # Virtual environment (not in git)
├── 📁 __pycache__/                     # Python cache (not in git)
├── 📁 .pytest_cache/                   # Pytest cache (not in git)
├── 📁 .hypothesis/                     # Hypothesis testing (not in git)
├── 📁 .git/                            # Git repository
├── 📁 .vscode/                         # VS Code settings
└── 📁 .kiro/                           # Kiro AI settings
```

## Core Files

### Backend (Python/FastAPI)

#### `main.py`

- FastAPI application setup
- API endpoints definition
- CORS middleware configuration
- Exception handlers
- Health check endpoint

**Key Endpoints:**

- `GET /` - Health check
- `GET /crop-questions` - List all problems
- `GET /search?q=query` - Search (GET)
- `POST /search` - Search (POST)

#### `models.py`

- SQLAlchemy ORM models
- Database table definitions
- `CropQuestion` model with pgvector support

**Fields:**

- `id` - Primary key
- `crop` - Crop name (Hindi)
- `problem` - Problem description (Hindi)
- `solution` - Solution text (Hindi)
- `keywords` - Searchable keywords (Hindi)
- `embedding` - Vector embedding (384 dimensions)

#### `services.py`

- Search algorithm implementation
- Keyword boosting logic
- Semantic similarity calculation
- Result ranking & scoring

**Key Functions:**

- `search_crop_questions()` - Main search function
- Keyword matching with boost scoring
- Cosine similarity calculation
- Hybrid ranking (semantic + keyword)

#### `embedding_service.py`

- Sentence Transformer model management
- Text embedding generation
- Model lazy loading
- CPU-only optimization

**Model:**

- `paraphrase-multilingual-MiniLM-L12-v2`
- 384-dimensional embeddings
- 50+ language support
- ~420MB model size

#### `db.py`

- Database connection setup
- SQLAlchemy engine configuration
- Session management
- Connection pooling

#### `schema.py`

- Pydantic models for validation
- Request/response schemas
- Data serialization

### Frontend

#### `chatbot.html`

- Standalone web chatbot
- Voice input (Web Speech API)
- Streaming responses
- Mobile responsive
- TailwindCSS styling

**Features:**

- 🎤 Hindi voice recognition
- 💬 Real-time chat interface
- ⚡ Streaming bot responses
- 📱 Mobile responsive
- 🎨 Beautiful gradient UI

## Configuration Files

### `requirements.txt`

Python dependencies:

- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `sqlalchemy` - ORM
- `psycopg2-binary` - PostgreSQL driver
- `pgvector` - Vector similarity
- `sentence-transformers` - AI embeddings
- `torch` - PyTorch (CPU-only)

### `.python-version`

Specifies Python 3.11.9 for deployment compatibility.

### `Procfile`

Render deployment command:

```
web: uvicorn main:app --host 0.0.0.0 --port $PORT
```

### `render.yaml`

Render service configuration (optional).

### `.env`

Environment variables (not in git):

```env
DATABASE_URL=postgresql://...
DISABLE_EMBEDDINGS=false
```

### `.gitignore`

Excludes from git:

- Virtual environments
- Python cache
- Environment files
- Database files
- IDE settings
- Test files
- Logs

## Documentation

All documentation is organized in the `docs/` folder:

| File                           | Purpose                                |
| ------------------------------ | -------------------------------------- |
| `DEPLOYMENT_REQUIREMENTS.md`   | System requirements & platform options |
| `ORACLE_CLOUD_FREE_SETUP.md`   | Free 4GB RAM deployment guide          |
| `PLATFORM_COMPARISON.md`       | Compare hosting platforms              |
| `RENDER_SETUP.md`              | Deploy to Render (free tier)           |
| `CHATBOT_INTEGRATION_GUIDE.md` | Integrate chatbot into apps            |
| `VOICE_FEATURE_FINAL.md`       | Voice input implementation             |
| `PROJECT_STRUCTURE.md`         | This file                              |

## Data Flow

### Search Request Flow

```
User Input (Voice/Text)
    ↓
chatbot.html (Frontend)
    ↓
HTTP Request → main.py (FastAPI)
    ↓
services.py (Search Logic)
    ↓
├─→ embedding_service.py (Generate Query Embedding)
│       ↓
│   Sentence Transformer Model
│
└─→ models.py (Database Query)
        ↓
    PostgreSQL + pgvector
        ↓
    Similarity Search + Keyword Matching
        ↓
    Ranked Results
        ↓
    JSON Response
        ↓
chatbot.html (Display with Streaming)
```

### Embedding Generation Flow

```
Text Input (Hindi)
    ↓
embedding_service.py
    ↓
Sentence Transformer Model
(paraphrase-multilingual-MiniLM-L12-v2)
    ↓
384-dimensional Vector
    ↓
Stored in PostgreSQL (pgvector)
```

## Database Schema

### `crop_questions` Table

| Column      | Type        | Description                 |
| ----------- | ----------- | --------------------------- |
| `id`        | INTEGER     | Primary key                 |
| `crop`      | VARCHAR     | Crop name (Hindi)           |
| `problem`   | TEXT        | Problem description (Hindi) |
| `solution`  | TEXT        | Solution text (Hindi)       |
| `keywords`  | TEXT        | Searchable keywords (Hindi) |
| `embedding` | VECTOR(384) | Semantic embedding          |

**Indexes:**

- Primary key on `id`
- pgvector index on `embedding` (for fast similarity search)

## Development Workflow

### 1. Local Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Create .env file
DATABASE_URL=postgresql://localhost/kisan_db
DISABLE_EMBEDDINGS=false
```

### 3. Run Development Server

```bash
uvicorn main:app --reload
```

### 4. Test Chatbot

Open `chatbot.html` in browser.

### 5. Deploy

Follow guides in `docs/` folder.

## Code Style

- **Python**: PEP 8 style guide
- **Imports**: Standard library → Third-party → Local
- **Docstrings**: Google style
- **Type hints**: Used where beneficial
- **Comments**: Explain "why", not "what"

## Testing

Currently no automated tests (removed temporary test files).

**To add tests:**

1. Install pytest: `pip install pytest`
2. Create `tests/` folder
3. Add test files: `test_*.py`
4. Run: `pytest`

## Security

- ✅ Environment variables for secrets
- ✅ CORS configured for specific origins
- ✅ SQL injection prevention (SQLAlchemy ORM)
- ✅ Input validation (Pydantic schemas)
- ⚠️ Add rate limiting for production
- ⚠️ Add authentication for admin endpoints

## Performance

- **Lazy loading**: Model loads on first request
- **Connection pooling**: Database connections reused
- **Vector indexing**: Fast similarity search
- **Keyword boosting**: Improves accuracy
- **CPU-only mode**: No GPU required

## Deployment Considerations

### Memory Requirements

- **Without embeddings**: 512MB RAM (Render free tier)
- **With embeddings**: 2GB+ RAM (Oracle Cloud free tier)

### Environment Variables

- `DATABASE_URL` - PostgreSQL connection string
- `DISABLE_EMBEDDINGS` - Set to `true` for low-memory environments

### Scaling

- Horizontal: Multiple instances behind load balancer
- Vertical: Increase RAM for better performance
- Database: Connection pooling, read replicas

## Future Enhancements

- [ ] Add automated tests
- [ ] Add rate limiting
- [ ] Add user authentication
- [ ] Add admin dashboard
- [ ] Add analytics/logging
- [ ] Add caching (Redis)
- [ ] Add API versioning
- [ ] Add GraphQL endpoint
- [ ] Add WebSocket support
- [ ] Add offline mode

## Contributing

1. Fork repository
2. Create feature branch
3. Follow code style
4. Add documentation
5. Submit pull request

## License

MIT License - See LICENSE file for details.

---

**Last Updated**: May 22, 2026
**Maintained By**: Kisan API Team
