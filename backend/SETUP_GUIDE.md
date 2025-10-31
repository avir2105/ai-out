# 🚀 Setup Guide with Your Supabase Credentials

## Step 1: Create Backend .env File

Create `backend/.env` with this content:

```env
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
ENVIRONMENT=development

# Google Gemini API (Get from https://makersuite.google.com/app/apikey)
GEMINI_API_KEY=your_gemini_api_key_here

# Supabase Configuration (✅ Already configured)
SUPABASE_URL=https://txickomwpuqpwnpidkie.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InR4aWNrb213cHVxcHducGlka2llIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjA5NDk1MjIsImV4cCI6MjA3NjUyNTUyMn0.g9nMIQgL6K3GOoiyKm-O2iwdvGNIipKr4AxlNmDQcg0
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InR4aWNrb213cHVxcHducGlka2llIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjA5NDk1MjIsImV4cCI6MjA3NjUyNTUyMn0.g9nMIQgL6K3GOoiyKm-O2iwdvGNIipKr4AxlNmDQcg0

# Qdrant Configuration
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=
QDRANT_COLLECTION_NAME=wardrobe_items

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# JWT
SECRET_KEY=ai-stylist-secret-key-2025-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Upload
MAX_FILE_SIZE=10485760
UPLOAD_DIR=./uploads
```

## Step 2: Create Frontend .env File

Create `.env` in the root directory (next to package.json):

```env
# Frontend Environment Variables
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=https://txickomwpuqpwnpidkie.supabase.co
VITE_SUPABASE_ANON_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InR4aWNrb213cHVxcHducGlka2llIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjA5NDk1MjIsImV4cCI6MjA3NjUyNTUyMn0.g9nMIQgL6K3GOoiyKm-O2iwdvGNIipKr4AxlNmDQcg0
```

## Step 3: Get Gemini API Key

1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key
4. Replace `your_gemini_api_key_here` in backend/.env

## Step 4: Setup Supabase Database

### Option A: Using Supabase Dashboard (Recommended)

1. Go to https://supabase.com/dashboard
2. Select your project: `txickomwpuqpwnpidkie`
3. Click on "SQL Editor" in the left sidebar
4. Click "New Query"
5. Copy the entire content from `backend/database/schema.sql`
6. Paste it in the query editor
7. Click "Run" or press Ctrl+Enter
8. Verify tables created in "Table Editor"

### Option B: Using Python Script

```bash
cd backend
python setup_database.py
```

## Step 5: Start Qdrant (Vector Database)

### Using Docker (Recommended):
```bash
docker run -p 6333:6333 qdrant/qdrant
```

### Or use Qdrant Cloud:
1. Sign up at https://qdrant.tech
2. Create a cluster
3. Update `QDRANT_URL` and `QDRANT_API_KEY` in backend/.env

## Step 6: Test Connections

```bash
cd backend
python test_connection.py
```

This will verify:
- ✅ Supabase connection
- ✅ Gemini API
- ✅ Qdrant connection

## Step 7: Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

If you get PyTorch errors:
```bash
pip install -r requirements-minimal.txt
pip install torch --index-url https://download.pytorch.org/whl/cu118
pip install sentence-transformers transformers qdrant-client
```

## Step 8: Run Backend Server

```bash
cd backend
python main.py
```

Server will start at: http://localhost:8000

API Docs: http://localhost:8000/api/docs

## Step 9: Run Frontend

In a new terminal:
```bash
npm run dev
```

Frontend will start at: http://localhost:3000

## ✅ Verification Checklist

- [ ] backend/.env file created with credentials
- [ ] .env file created in root directory
- [ ] Gemini API key added
- [ ] Supabase database schema created
- [ ] Qdrant running on port 6333
- [ ] Backend dependencies installed
- [ ] Backend server running on port 8000
- [ ] Frontend running on port 3000

## 🎉 You're Ready!

Your AI Virtual Stylist is now fully configured with:
- ✅ Supabase database
- ✅ Gemini AI
- ✅ Qdrant vector store
- ✅ LangGraph chatbot
- ✅ FastAPI backend
- ✅ React frontend

## 📝 Quick Commands

```bash
# Start backend
cd backend && python main.py

# Start frontend (new terminal)
npm run dev

# Test API
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/api/docs
```

## 🐛 Troubleshooting

### Port 8000 already in use
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:8000 | xargs kill -9
```

### Module not found errors
```bash
pip install --upgrade -r requirements.txt
```

### Supabase connection failed
- Verify URL and keys in .env
- Check if schema is created in Supabase dashboard

---

**Need help?** Check the main README.md or QUICKSTART.md

