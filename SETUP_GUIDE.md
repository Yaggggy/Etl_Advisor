# ETL Advisor - Setup & Installation Guide

## Step 1: Environment Setup

### 1.1 Clone/Navigate to Project
```bash
cd y:\Etl_Advisor
```

### 1.2 Create Python Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# You should see (venv) prefix in terminal
```

### 1.3 Upgrade pip
```bash
python -m pip install --upgrade pip
```

### 1.4 Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

Expected output: "Successfully installed [X] packages"

### 1.5 Verify Installation
```bash
pip list | findstr fastapi
pip list | findstr langchain
pip list | findstr google
```

## Step 2: Database Setup

### 2.1 Start PostgreSQL and Redis (Docker)
```bash
# From project root (y:\Etl_Advisor)
docker-compose up -d

# Verify containers running
docker ps
# You should see etl_advisor_postgres and etl_advisor_redis

# Check logs
docker-compose logs postgres
docker-compose logs redis
```

### 2.2 Verify Database Connection
```bash
# From backend directory
python -c "from app.db.session import engine; engine.connect(); print('✓ Database connected')"
```

## Step 3: Configure Gemini API

### 3.1 Get Gemini API Key
1. Go to https://aistudio.google.com/apikey
2. Create an API key
3. Copy the key

### 3.2 Update .env File
```bash
# Edit .env in project root
nano .env
# Or open with VS Code
```

Update:
```
GEMINI_API_KEY=your_api_key_here
```

### 3.3 Test API Connection
```bash
cd backend
python -c "
import google.generativeai as genai
from app.core.config import settings
genai.configure(api_key=settings.gemini_api_key)
print('Gemini API configured')
"
```

## Step 4: Initialize Database

```bash
cd backend
python -c "from app.db.session import init_db; init_db(); print('✓ Database initialized')"
```

## Step 5: Run Backend Server

### 5.1 Start FastAPI Server
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### 5.2 Test API (in new terminal)
```bash
# Keep venv activated and run:
curl http://localhost:8000/
# Should return: {"application": "ETL_Advisor", ...}

# Check health
curl http://localhost:8000/api/health
# Should return: {"status": "healthy", ...}
```

### 5.3 Access Documentation
Open browser to: http://localhost:8000/docs

## Step 6: Initialize Knowledge Base (Optional)

First, let's populate with some sample data:

```bash
# In a new terminal with venv activated:
cd backend
python scripts/init_tools.py
```

Then trigger refresh:

```bash
# Make API call to refresh
curl -X POST http://localhost:8000/api/refresh \
  -H "Content-Type: application/json" \
  -d '{"tool_names": ["apache_airflow"], "force": true}'
```

## Step 7: Test Query Endpoint

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "use_case": "batch",
    "scale": "enterprise",
    "budget": "high",
    "cloud_preference": "hybrid",
    "realtime_needed": false,
    "ease_vs_flexibility": "balanced"
  }'
```

Expected response:
```json
{
  "status": "success",
  "top_3_tools": [...],
  "reasoning": "...",
  "overall_confidence": 0.85,
  "execution_time_ms": 1250.45
}
```

## Step 8: Frontend Setup (Optional - Coming Next)

```bash
cd frontend
npm install
npm start
```

## Troubleshooting

### Port Already in Use
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F
```

### Database Connection Error
```bash
# Check if Docker containers are running
docker-compose ps

# Restart containers
docker-compose restart postgres
```

### Gemini API Error
- Verify API key in .env
- Check API key has not expired
- Ensure quota not exceeded

### Module Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Vector Store Issues
```bash
# Reset FAISS index
rm -r vector_store/
python -c "from app.services.retrieval import get_vector_store; get_vector_store()"
```

## Next Steps

1. **Populate Knowledge Base**: Run knowledge base refresh to crawl official documentation
2. **Frontend Development**: Create React frontend (coming next)
3. **Testing**: Run unit tests and integration tests
4. **Deployment**: Containerize with Docker and deploy

## Production Deployment

### Docker Setup
```bash
# Build Docker image
docker build -t etl-advisor-backend:latest -f backend/Dockerfile .

# Run container
docker run -p 8000:8000 --env-file .env etl-advisor-backend:latest
```

### Environment Variables (Production)
```
APP_ENV=production
DEBUG=False
DATABASE_URL=postgresql://user:pass@prod-host:5432/db
GEMINI_API_KEY=<production-key>
```

## Monitoring

### Logs
```bash
# View application logs
tail -f logs/etl_advisor.json

# View request logs
curl http://localhost:8000/api/query/stats
```

### Database Status
```bash
# Connect to PostgreSQL
psql -U etl_user -d etl_advisor_db -h localhost

# Check tables
\dt

# Check document count
SELECT COUNT(*) FROM documents;
```



