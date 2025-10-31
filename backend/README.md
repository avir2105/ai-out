# AI Virtual Stylist - Backend API

FastAPI backend for AI-Powered Virtual Stylist & Smart Wardrobe application.

## 🚀 Features

- **LangGraph Chatbot** with Gemini Pro for intelligent fashion conversations
- **Gemini Vision** for clothing classification and analysis  
- **Qdrant Vector Store** with CLIP embeddings for semantic wardrobe search
- **Supabase PostgreSQL** for data persistence
- **FastAPI** for high-performance REST API

## 📁 Project Structure

```
backend/
├── api/
│   └── routes/
│       ├── auth.py          # Authentication endpoints
│       ├── wardrobe.py      # Wardrobe management
│       ├── upload.py        # Image upload & processing
│       └── chatbot.py       # LangGraph chatbot
├── database/
│   ├── supabase_client.py   # Supabase connection
│   ├── models.py            # Pydantic models
│   └── schema.sql           # Database schema
├── services/
│   ├── gemini_service.py    # Gemini AI integration
│   ├── langgraph_chatbot.py # LangGraph chat logic
│   └── qdrant_service.py    # Vector store operations
├── config.py                # Configuration
├── main.py                  # FastAPI app
└── requirements.txt         # Dependencies
```

## 🛠️ Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

Create `.env` file:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Gemini API
GEMINI_API_KEY=your_gemini_api_key

# Supabase
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_SERVICE_KEY=your_service_key

# Qdrant
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=optional_api_key

# JWT
SECRET_KEY=generate_a_secure_random_key
```

### 3. Setup Supabase

1. Create a new Supabase project at https://supabase.com
2. Run the SQL schema in Supabase SQL Editor:
   ```sql
   -- Copy contents from database/schema.sql
   ```
3. Get your API keys from Project Settings > API

### 4. Setup Qdrant

**Option A: Docker (Recommended)**
```bash
docker run -p 6333:6333 qdrant/qdrant
```

**Option B: Qdrant Cloud**
1. Sign up at https://qdrant.tech
2. Create a cluster
3. Update `QDRANT_URL` and `QDRANT_API_KEY` in `.env`

### 5. Run the Server

```bash
python main.py
```

Server will start at `http://localhost:8000`

## 📚 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

## 🔑 API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/user/{user_id}` - Get user profile

### Wardrobe
- `GET /api/wardrobe/{user_id}` - Get all wardrobe items
- `GET /api/wardrobe/item/{item_id}` - Get specific item
- `DELETE /api/wardrobe/item/{item_id}` - Delete item
- `GET /api/wardrobe/stats/{user_id}` - Get wardrobe statistics

### Upload
- `POST /api/upload/image` - Upload single image
- `POST /api/upload/batch` - Upload multiple images
- `PUT /api/upload/item/{item_id}/metadata` - Update item metadata

### Chatbot
- `POST /api/chatbot/chat` - Chat with AI stylist
- `GET /api/chatbot/sessions/{user_id}` - Get chat sessions
- `GET /api/chatbot/session/{session_id}/messages` - Get messages
- `POST /api/chatbot/session` - Create new session
- `DELETE /api/chatbot/session/{session_id}` - Delete session

## 🤖 LangGraph Chatbot Flow

```
User Message
    ↓
[Analyze Intent]
    ↓
Intent Classification → {occasion_request, style_advice, general, ...}
    ↓
    ├─→ [Query Wardrobe] → Search Qdrant with CLIP embeddings
    │       ↓
    └─→ [Generate Response] → Gemini Pro with context
            ↓
        AI Response + Outfit Recommendations
```

## 🧠 AI Services

### Gemini Vision
- Classifies clothing items from images
- Extracts: category, color, style, fabric, occasion
- Returns structured JSON response

### LangGraph Chatbot
- State-based conversation flow
- Intent analysis and routing
- Context-aware responses
- Wardrobe integration

### Qdrant + CLIP
- Semantic search over wardrobe items
- CLIP embeddings for visual understanding
- Filters by user, category, occasion

## 🔒 Security

- Row Level Security (RLS) enabled in Supabase
- Password hashing with bcrypt
- JWT authentication ready (extend as needed)
- CORS configured for frontend

## 📊 Database Schema

### Users
- Profile information
- Style preferences
- Body type & skin tone

### Wardrobe Items
- Clothing metadata
- Image paths
- AI-generated classifications

### Chat Sessions
- Conversation history
- User context
- Session management

## 🚀 Deployment

### Docker

```bash
docker build -t ai-stylist-backend .
docker run -p 8000:8000 --env-file .env ai-stylist-backend
```

### Cloud Platforms

- **Google Cloud Run**: Excellent for FastAPI + Gemini integration
- **AWS Lambda**: Use Mangum adapter
- **Heroku**: Simple deployment with Procfile
- **Railway**: Easy deployment with Git

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

## 📝 Example Usage

### Upload Image

```python
import requests

files = {'file': open('dress.jpg', 'rb')}
data = {'user_id': 'user-123'}
response = requests.post(
    'http://localhost:8000/api/upload/image',
    files=files,
    data=data
)
print(response.json())
```

### Chat with AI

```python
import requests

data = {
    "user_id": "user-123",
    "message": "I'm going to a party tonight, what should I wear?"
}
response = requests.post(
    'http://localhost:8000/api/chatbot/chat',
    json=data
)
print(response.json())
```

## 🔧 Configuration

Key settings in `config.py`:

- `MAX_FILE_SIZE`: Maximum upload size (default: 10MB)
- `UPLOAD_DIR`: Image storage directory
- `QDRANT_COLLECTION_NAME`: Vector collection name
- `CORS_ORIGINS`: Allowed frontend origins

## 📈 Performance

- Async/await for non-blocking operations
- Connection pooling for database
- Vector search optimized with HNSW
- Image processing in background tasks

## 🐛 Troubleshooting

### Qdrant Connection Error
```bash
# Ensure Qdrant is running
docker ps | grep qdrant
```

### Gemini API Error
- Check API key in `.env`
- Verify API quota at https://makersuite.google.com

### Supabase Connection Error
- Verify URL and keys
- Check RLS policies

## 📄 License

Part of AI Virtual Stylist project by Avinashsingh Rajput

## 🤝 Contributing

This is a backend implementation for the AI Virtual Stylist BRD specifications.

---

**Built with ❤️ using FastAPI, LangGraph, Gemini, Qdrant, and Supabase**

