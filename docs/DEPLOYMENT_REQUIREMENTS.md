# Deployment Requirements for KisanAPI

## 📋 System Requirements

### Minimum Requirements (Without Embeddings)

- **RAM:** 512 MB
- **CPU:** 1 vCPU
- **Storage:** 1 GB
- **Python:** 3.11.x
- **Database:** PostgreSQL 12+ with pgvector extension
- **Network:** HTTPS support

**Use Case:** Keyword-based search only (set `DISABLE_EMBEDDINGS=true`)

---

### Recommended Requirements (With Embeddings)

- **RAM:** 2 GB minimum (4 GB recommended)
- **CPU:** 2 vCPU
- **Storage:** 2 GB
- **Python:** 3.11.9
- **Database:** PostgreSQL 14+ with pgvector extension
- **Network:** HTTPS support

**Use Case:** Full semantic search with multilingual model

---

## 🐍 Python Requirements

### Python Version

```
Python 3.11.9 (Required)
```

**Why 3.11?**

- TensorFlow compatibility
- Sentence Transformers support
- Stable and tested

**Not Compatible:**

- ❌ Python 3.13+ (TensorFlow not supported)
- ❌ Python 3.10- (Missing features)

### Python Dependencies

See `requirements.txt`:

```txt
fastapi==0.115.12
uvicorn==0.34.2
sqlalchemy==2.0.40
psycopg[binary]==3.2.6
python-dotenv==1.1.0
sentence-transformers==3.4.1
pgvector==0.4.2
torch==2.6.0+cpu
numpy==1.26.4
pydantic==2.11.4
```

---

## 🗄️ Database Requirements

### PostgreSQL

- **Version:** 14+ (12+ minimum)
- **Extension:** pgvector
- **Storage:** 500 MB minimum (1 GB recommended)

### Database Schema

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE solutions (
    id SERIAL PRIMARY KEY,
    problem TEXT NOT NULL,
    solution TEXT NOT NULL,
    cropname VARCHAR(100) NOT NULL,
    embedding vector(384)
);

CREATE INDEX ON solutions USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

### Connection String Format

```
postgresql://username:password@host:port/database
```

---

## 🌐 Deployment Platform Options

### Option 1: Render (Current)

**Free Tier:**

- ✓ RAM: 512 MB
- ✓ CPU: Shared
- ✓ Storage: Ephemeral
- ✓ Database: PostgreSQL with pgvector
- ❌ **Limitation:** Not enough RAM for embeddings
- ✓ **Solution:** Use `DISABLE_EMBEDDINGS=true`

**Paid Tier ($25/month):**

- ✓ RAM: 2 GB
- ✓ CPU: 1 vCPU
- ✓ Storage: Persistent
- ✓ Database: PostgreSQL with pgvector
- ✓ **Can run embeddings:** Yes

---

### Option 2: Railway (Recommended)

**Pricing:** $5-10/month

**Specifications:**

- ✓ RAM: 2 GB
- ✓ CPU: 2 vCPU
- ✓ Storage: Persistent (10 GB)
- ✓ Database: PostgreSQL with pgvector
- ✓ **Can run embeddings:** Yes
- ✓ **Advantages:** Better performance, persistent storage

**Setup:**

1. Connect GitHub repository
2. Add PostgreSQL database
3. Set environment variables
4. Deploy

---

### Option 3: Oracle Cloud Free Tier (Best Free Option)

**Pricing:** FREE forever

**Specifications:**

- ✓ RAM: 4 GB (2 instances × 2 GB)
- ✓ CPU: 2 vCPU
- ✓ Storage: 200 GB
- ✓ Database: PostgreSQL (self-hosted)
- ✓ **Can run embeddings:** Yes
- ✓ **Advantages:** Most resources, completely free

**Setup:**

1. Create Oracle Cloud account
2. Launch Compute instance (Ubuntu)
3. Install PostgreSQL + pgvector
4. Deploy FastAPI app
5. Configure Nginx reverse proxy

---

### Option 4: Fly.io

**Pricing:** ~$5-10/month

**Specifications:**

- ✓ RAM: 2 GB
- ✓ CPU: 2 vCPU
- ✓ Storage: Persistent
- ✓ Database: PostgreSQL with pgvector
- ✓ **Can run embeddings:** Yes

---

### Option 5: DigitalOcean App Platform

**Pricing:** $12/month

**Specifications:**

- ✓ RAM: 2 GB
- ✓ CPU: 1 vCPU
- ✓ Storage: Persistent
- ✓ Database: PostgreSQL (separate $15/month)
- ✓ **Can run embeddings:** Yes

---

### Option 6: AWS EC2 (Self-Hosted)

**Pricing:** ~$10-20/month (t3.small)

**Specifications:**

- ✓ RAM: 2 GB
- ✓ CPU: 2 vCPU
- ✓ Storage: 20 GB EBS
- ✓ Database: RDS PostgreSQL or self-hosted
- ✓ **Can run embeddings:** Yes
- ✓ **Advantages:** Full control, scalable

---

### Option 7: Google Cloud Run

**Pricing:** Pay per use (~$5-15/month)

**Specifications:**

- ✓ RAM: 2 GB
- ✓ CPU: 2 vCPU
- ✓ Storage: Ephemeral
- ✓ Database: Cloud SQL PostgreSQL
- ✓ **Can run embeddings:** Yes
- ⚠️ **Note:** Cold starts may be slow

---

## 🔧 Environment Variables Required

### Essential Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@host:port/dbname

# Embeddings (optional)
DISABLE_EMBEDDINGS=false  # Set to 'true' for low-memory environments

# Cache (optional)
CACHE_DIR=/path/to/cache  # Default: ~/.cache/sentence_transformers
```

### Optional Variables

```bash
# Logging
LOG_LEVEL=INFO

# Server
PORT=8000
HOST=0.0.0.0

# Model
MODEL_NAME=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
EMBEDDING_DIMENSION=384
```

---

## 📦 Deployment Files Required

### 1. Application Files

```
main.py                 # FastAPI application
embedding_service.py    # Embedding generation
services.py            # Search logic
models.py              # Database models
schema.py              # Pydantic schemas
db.py                  # Database connection
```

### 2. Configuration Files

```
requirements.txt       # Python dependencies
.python-version       # Python version (3.11.9)
Procfile              # Process definition (for Render/Heroku)
render.yaml           # Render configuration
.env                  # Environment variables (local only)
```

### 3. Optional Files

```
Dockerfile            # Docker container (if using containers)
docker-compose.yml    # Docker Compose (for local testing)
nginx.conf            # Nginx configuration (for self-hosted)
```

---

## 🚀 Deployment Steps (General)

### Step 1: Prepare Repository

```bash
# Ensure all files are committed
git add .
git commit -m "Ready for deployment"
git push origin main
```

### Step 2: Create Database

1. Create PostgreSQL database
2. Enable pgvector extension
3. Note connection string

### Step 3: Configure Platform

1. Connect repository
2. Set environment variables
3. Configure build settings

### Step 4: Deploy

1. Trigger deployment
2. Wait for build to complete
3. Check logs for errors

### Step 5: Initialize Database

```bash
# Create tables
curl -X POST https://your-app.com/init-db

# Generate embeddings (if enabled)
curl -X POST https://your-app.com/generate-embeddings
```

### Step 6: Test

```bash
# Health check
curl https://your-app.com/health

# Test search
curl "https://your-app.com/search?q=अनार खट्टे है"
```

---

## 💾 Storage Requirements

### Application Storage

- **Code:** ~50 MB
- **Dependencies:** ~500 MB
- **Model Cache:** ~420 MB (if embeddings enabled)
- **Total:** ~1 GB

### Database Storage

- **Schema:** ~1 MB
- **Data (100 records):** ~5 MB
- **Embeddings (100 records):** ~15 MB
- **Indexes:** ~10 MB
- **Growth:** ~200 KB per 100 records
- **Recommended:** 500 MB minimum, 1 GB for growth

---

## 🔒 Security Requirements

### SSL/TLS

- ✓ HTTPS required for production
- ✓ Use platform-provided certificates
- ✓ Or use Let's Encrypt (self-hosted)

### Database Security

- ✓ Use strong passwords
- ✓ Enable SSL connections
- ✓ Restrict IP access
- ✓ Regular backups

### API Security

- ✓ Rate limiting (recommended)
- ✓ CORS configuration
- ✓ Input validation (already implemented)
- ✓ Error handling (already implemented)

### Environment Variables

- ❌ Never commit `.env` to Git
- ✓ Use platform secret management
- ✓ Rotate credentials regularly

---

## 📊 Performance Requirements

### Response Time Targets

- **Health check:** <100ms
- **Search (no embeddings):** <200ms
- **Search (with embeddings):** <500ms
- **Embedding generation:** <100ms per text

### Throughput

- **Minimum:** 10 requests/second
- **Recommended:** 50 requests/second
- **With caching:** 100+ requests/second

### Availability

- **Target:** 99.9% uptime
- **Downtime:** <8 hours/year
- **Monitoring:** Health checks every 5 minutes

---

## 🔄 Backup Requirements

### Database Backups

- **Frequency:** Daily minimum
- **Retention:** 7 days minimum
- **Type:** Full backup
- **Storage:** Off-site/cloud storage

### Application Backups

- **Code:** Git repository (GitHub)
- **Configuration:** Documented in repo
- **Secrets:** Secure vault (not in repo)

---

## 📈 Scaling Considerations

### Horizontal Scaling

- Use load balancer
- Multiple app instances
- Shared database
- Redis cache (optional)

### Vertical Scaling

- Increase RAM (for more concurrent requests)
- Increase CPU (for faster processing)
- Increase storage (for more data)

### Database Scaling

- Read replicas
- Connection pooling
- Query optimization
- Index tuning

---

## 🎯 Recommended Setup by Use Case

### Small Project (Testing/Development)

- **Platform:** Render Free Tier
- **RAM:** 512 MB
- **Database:** Render PostgreSQL Free
- **Embeddings:** Disabled
- **Cost:** $0/month

### Medium Project (Production, Low Traffic)

- **Platform:** Railway or Render Paid
- **RAM:** 2 GB
- **Database:** Platform PostgreSQL
- **Embeddings:** Enabled
- **Cost:** $5-25/month

### Large Project (Production, High Traffic)

- **Platform:** AWS EC2 or Oracle Cloud
- **RAM:** 4 GB
- **Database:** RDS PostgreSQL or self-hosted
- **Embeddings:** Enabled
- **Caching:** Redis
- **Cost:** $20-50/month (AWS) or $0 (Oracle Free Tier)

---

## ✅ Pre-Deployment Checklist

### Code

- [ ] All tests passing
- [ ] No hardcoded secrets
- [ ] Error handling implemented
- [ ] Logging configured
- [ ] Dependencies up to date

### Database

- [ ] Schema created
- [ ] pgvector extension enabled
- [ ] Indexes created
- [ ] Backup configured
- [ ] Connection string secured

### Configuration

- [ ] Environment variables set
- [ ] Python version specified
- [ ] Build command configured
- [ ] Start command configured
- [ ] Health check endpoint working

### Security

- [ ] HTTPS enabled
- [ ] Database SSL enabled
- [ ] Secrets in environment variables
- [ ] CORS configured
- [ ] Rate limiting considered

### Monitoring

- [ ] Health check endpoint
- [ ] Logging enabled
- [ ] Error tracking (optional)
- [ ] Performance monitoring (optional)

---

## 📞 Support Resources

### Platform Documentation

- **Render:** https://render.com/docs
- **Railway:** https://docs.railway.app
- **Oracle Cloud:** https://docs.oracle.com/cloud
- **Fly.io:** https://fly.io/docs

### Technology Documentation

- **FastAPI:** https://fastapi.tiangolo.com
- **PostgreSQL:** https://www.postgresql.org/docs
- **pgvector:** https://github.com/pgvector/pgvector
- **Sentence Transformers:** https://www.sbert.net

---

## 🎉 Summary

### Minimum for Production (With Embeddings)

- **RAM:** 2 GB
- **Python:** 3.11.9
- **Database:** PostgreSQL 14+ with pgvector
- **Storage:** 2 GB
- **Cost:** $5-25/month

### Best Free Option

- **Platform:** Oracle Cloud Free Tier
- **RAM:** 4 GB
- **Cost:** $0/month
- **Setup:** More complex, but worth it

### Easiest Paid Option

- **Platform:** Railway
- **RAM:** 2 GB
- **Cost:** $5-10/month
- **Setup:** Simple, one-click deploy

Choose based on your budget, technical expertise, and traffic expectations!
