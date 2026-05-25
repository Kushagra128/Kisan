# Render Deployment Setup

## Memory Issue Solution

The Sentence Transformer model requires more than 512MB RAM (free tier limit).

### Option 1: Disable Semantic Search (Free Tier)

Add this environment variable in Render dashboard:

```
DISABLE_EMBEDDINGS=true
```

**Steps:**

1. Go to your Render dashboard
2. Select your service (FarmerAPI)
3. Go to "Environment" tab
4. Add new environment variable:
   - Key: `DISABLE_EMBEDDINGS`
   - Value: `true`
5. Save changes (will trigger auto-redeploy)

**Result:** API will use keyword-based search only (no semantic embeddings)

### Option 2: Upgrade to Paid Plan (Recommended for Production)

Upgrade to a plan with at least 1GB RAM:

- **Starter Plan**: $7/month, 512MB RAM (still might be tight)
- **Standard Plan**: $25/month, 2GB RAM (recommended)

**Steps:**

1. Go to your Render dashboard
2. Select your service
3. Go to "Settings" → "Instance Type"
4. Upgrade to Standard or higher
5. Keep `DISABLE_EMBEDDINGS` unset or set to `false`

**Result:** Full semantic search with embeddings enabled

## Current Configuration

- **Python Version**: 3.11.9 (from `.python-version`)
- **Model**: paraphrase-multilingual-MiniLM-L12-v2 (384 dimensions)
- **Database**: PostgreSQL with pgvector extension
- **Fallback**: Keyword-based search when embeddings disabled

## Testing After Deployment

### Health Check

```bash
curl https://your-app.onrender.com/health
```

### Search Test (Keyword-based)

```bash
curl -X POST https://your-app.onrender.com/search \
  -H "Content-Type: application/json" \
  -d '{"q": "अनार के फल गिर रहे हैं"}'
```

## Notes

- Keyword search works well for exact crop name matches
- Semantic search provides better results for varied queries
- Free tier is suitable for development/testing
- Production deployments should use paid plans for full features
