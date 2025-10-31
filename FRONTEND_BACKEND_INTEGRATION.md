# Frontend-Backend Integration

## Changes Made

The frontend has been fully integrated with the backend API. Previously, all data was stored in localStorage with mock processing. Now it makes real API calls to the backend.

## Files Modified

### 1. New Files Created

- **`src/services/api.js`** - API service layer for all backend communications
  - Auth endpoints (create user, get user)
  - Wardrobe endpoints (get items, delete item, search)
  - Upload endpoints (single/batch upload, update metadata)
  - Chatbot endpoints (send message, stream, clear history)

### 2. Updated Components

#### `src/pages/OnboardingProfile.jsx`
- ✅ Creates user in backend when profile is completed
- ✅ Shows loading state during submission
- ✅ Displays errors if user creation fails
- ✅ Saves userId from backend response

#### `src/pages/Upload.jsx`
- ✅ Uploads images to backend with real AI classification
- ✅ Shows processing progress for each file
- ✅ Displays errors for failed uploads
- ✅ Requires user to be logged in
- ✅ Uses Gemini Vision API for clothing classification
- ✅ Stores items in Supabase and Qdrant

#### `src/pages/Wardrobe.jsx`
- ✅ Fetches wardrobe items from backend on mount
- ✅ Shows loading state while fetching
- ✅ Deletes items via backend API
- ✅ Displays error messages if API calls fail

#### `src/pages/Chatbot.jsx`
- ✅ Sends messages to backend LangGraph chatbot
- ✅ Receives AI-generated outfit recommendations
- ✅ Uses chat history for context-aware responses
- ✅ Shows typing indicator during API calls
- ✅ Handles errors gracefully

## How It Works

### User Flow

1. **Onboarding** → User completes profile → Backend creates user with gender, name, age, body type, skin tone, and preferred styles
2. **Upload** → User uploads clothing images → Backend uses Gemini Vision API to classify items → Stores in Supabase + Qdrant
3. **Wardrobe** → Displays items fetched from backend → Can delete items via API
4. **Chatbot** → User asks questions → LangGraph agent searches wardrobe using RAG → Returns personalized outfit recommendations

### API Communication

All API calls go through `src/services/api.js` which:
- Uses the `VITE_API_URL` environment variable (defaults to `http://localhost:8000`)
- Handles errors and throws meaningful error messages
- Returns parsed JSON responses

### Data Flow

```
Frontend → API Service → FastAPI Backend → Supabase/Qdrant
                                         → Gemini AI
                                         → LangGraph Agent
```

## Testing the Integration

### Prerequisites

1. **Backend must be running:**
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   python main.py
   ```
   Backend should be running on `http://localhost:8000`

2. **Environment variables:**
   - Backend: `backend/.env` must have valid API keys
   - Frontend: `.env` must have `VITE_API_URL=http://localhost:8000`

### Test Steps

1. **Start Frontend:**
   ```bash
   npm install
   npm run dev
   ```

2. **Test User Creation:**
   - Go to `http://localhost:5173`
   - Complete onboarding (gender + profile)
   - Check browser console for API call
   - Verify user created in Supabase

3. **Test Image Upload:**
   - Go to Upload page
   - Select clothing image(s)
   - Click "Process with AI"
   - Watch for:
     - API call to `/upload/image`
     - Gemini Vision classification
     - Progress indicator
     - Success/error messages
   - Check Supabase for new items

4. **Test Wardrobe:**
   - Go to Wardrobe page
   - Should see loading indicator
   - Items should appear from backend
   - Try deleting an item
   - Verify deletion in Supabase

5. **Test Chatbot:**
   - Go to Stylist page
   - Ask: "I'm going to a party tonight"
   - Backend should:
     - Search wardrobe in Qdrant
     - Use LangGraph agent
     - Return outfit recommendations
   - Check response shows items from your wardrobe

## Troubleshooting

### "Failed to fetch" errors
- ✅ Check backend is running on port 8000
- ✅ Check CORS is enabled in backend
- ✅ Verify `.env` has correct `VITE_API_URL`

### "Please complete your profile first"
- ✅ User needs to complete onboarding first
- ✅ Check localStorage for user data
- ✅ Verify user has `userId` field

### Upload errors
- ✅ Check backend env has `GEMINI_API_KEY`
- ✅ Verify Supabase credentials are correct
- ✅ Check file size (max 10MB)
- ✅ Check file type (must be image)

### Chatbot not responding
- ✅ Check backend env has `GOOGLE_API_KEY` and `LANGCHAIN_API_KEY`
- ✅ Verify Qdrant is running
- ✅ Check wardrobe has items
- ✅ Review backend logs for errors

## API Endpoints Used

All endpoints are prefixed with `/api`:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/auth/create-user` | POST | Create new user |
| `/api/auth/user/{user_id}` | GET | Get user profile |
| `/api/wardrobe/user/{user_id}` | GET | Get all wardrobe items |
| `/api/wardrobe/item/{item_id}` | DELETE | Delete wardrobe item |
| `/api/wardrobe/search` | GET | Search wardrobe by query |
| `/api/upload/image` | POST | Upload single image |
| `/api/upload/batch` | POST | Upload multiple images |
| `/api/upload/item/{item_id}/metadata` | PUT | Update item metadata |
| `/api/chatbot/chat` | POST | Send chat message |
| `/api/chatbot/chat/stream` | POST | Stream chat response |
| `/api/chatbot/history/{user_id}` | DELETE | Clear chat history |

## Environment Variables

### Frontend (`.env`)
```env
VITE_API_URL=http://localhost:8000
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_ANON_KEY=your_supabase_anon_key
```

### Backend (`backend/.env`)
See `backend/env.template` for all required variables.

## Notes

- Frontend still uses localStorage for caching user data and wardrobe
- This provides offline access and faster load times
- Backend is the source of truth for all data
- API calls refresh the localStorage cache

