# 🚀 Quick Start Guide

## Installation Options

### **Option 1: Full Install (Recommended for Production)**

```bash
cd backend
pip install -r requirements.txt
```

If you encounter torch installation issues on Windows, try:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### **Option 2: Minimal Install (For Testing)**

```bash
cd backend
pip install -r requirements-minimal.txt
```

Then install ML packages separately:
```bash
# Using conda (recommended for Windows)
conda install pytorch torchvision torchaudio -c pytorch

# Or using pip
pip install torch sentence-transformers transformers qdrant-client
```

## Setup Steps

### 1. Configure Environment

```bash
# Create .env file
copy .env.example .env  # Windows
# or
cp .env.example .env    # Linux/Mac
```

Edit `.env` with your credentials:
```env
GEMINI_API_KEY=your_gemini_api_key_here
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
QDRANT_URL=http://localhost:6333
SECRET_KEY=generate_random_secret_key
```

### 2. Setup Supabase Database

1. Go to https://supabase.com and create a project
2. Copy `database/schema.sql` content
3. Paste in Supabase SQL Editor and run
4. Copy API keys from Project Settings → API
5. Update `.env` file

### 3. Start Qdrant (Vector Database)

**Using Docker:**
```bash
docker run -p 6333:6333 qdrant/qdrant
```

**Or use Qdrant Cloud:**
- Sign up at https://qdrant.tech
- Create a cluster
- Update `QDRANT_URL` and `QDRANT_API_KEY` in `.env`

### 4. Run the Server

```bash
python main.py
```

Server starts at: `http://localhost:8000`

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## Test the API

### Register a User
```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "name": "Test User",
    "gender": "Female",
    "age": 25,
    "preferred_styles": ["Casual", "Elegant"]
  }'
```

### Upload an Image
```bash
curl -X POST "http://localhost:8000/api/upload/image" \
  -F "user_id=your_user_id" \
  -F "file=@path/to/image.jpg"
```

### Chat with AI Stylist
```bash
curl -X POST "http://localhost:8000/api/chatbot/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "your_user_id",
    "message": "I have a party tonight, what should I wear?"
  }'
```

## Troubleshooting

### PyTorch Installation Issues

**Windows:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**Mac (Apple Silicon):**
```bash
pip install torch torchvision torchaudio
```

**Linux:**
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Qdrant Connection Error
```bash
# Check if Qdrant is running
curl http://localhost:6333

# Or check Docker
docker ps | grep qdrant
```

### Supabase Connection Error
- Verify URL and API keys in `.env`
- Check if database schema is created
- Test connection in Supabase dashboard

### ImportError: No module named 'X'
```bash
pip install --upgrade -r requirements.txt
```

## Environment Variables Explained

| Variable | Description | Example |
|----------|-------------|---------|
| `GEMINI_API_KEY` | Google Gemini API key | `AIza...` |
| `SUPABASE_URL` | Supabase project URL | `https://xxx.supabase.co` |
| `SUPABASE_KEY` | Supabase anon/public key | `eyJ...` |
| `SUPABASE_SERVICE_KEY` | Supabase service role key | `eyJ...` |
| `QDRANT_URL` | Qdrant server URL | `http://localhost:6333` |
| `SECRET_KEY` | JWT secret key | Any random string |

## Development Tips

### Enable Debug Logging
```python
# In main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Hot Reload
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Test Individual Services
```python
# Test Gemini
python -c "from services.gemini_service import gemini_service; print('Gemini OK')"

# Test Qdrant
python -c "from services.qdrant_service import qdrant_service; print('Qdrant OK')"
```

## Next Steps

1. ✅ Install dependencies
2. ✅ Setup environment variables
3. ✅ Create Supabase database
4. ✅ Start Qdrant
5. ✅ Run the server
6. 🎯 Test with frontend
7. 🚀 Deploy to production

---

**Need Help?** Check the main [README.md](README.md) for detailed documentation.

