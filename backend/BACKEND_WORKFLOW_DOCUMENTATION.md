# AI Virtual Stylist Backend - Complete Workflow Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Components](#architecture-components)
3. [API Endpoints & Workflows](#api-endpoints--workflows)
4. [Data Flow Diagrams](#data-flow-diagrams)
5. [Module Interactions](#module-interactions)
6. [Service Dependencies](#service-dependencies)
7. [Database Schema](#database-schema)
8. [External Services](#external-services)

---

## System Overview

The AI Virtual Stylist backend is a FastAPI-based application that provides intelligent fashion advice and wardrobe management through AI-powered features. The system uses a simplified LangGraph architecture with LLM-driven function calling for natural language processing.

### Key Features
- **User Authentication & Profile Management**
- **AI-Powered Image Classification** (Gemini Vision)
- **Intelligent Wardrobe Search** (Vector Database + CLIP)
- **Conversational AI Stylist** (LangGraph + Gemini 2.0)
- **Wardrobe Management** (CRUD operations)
- **Chat Session Management**

---

## Architecture Components

### 1. **Main Application** (`main.py`)
- **Purpose**: FastAPI application entry point
- **Responsibilities**:
  - CORS middleware configuration
  - Request timing middleware
  - Global exception handling
  - Static file serving for uploads
  - Router registration
  - Health check endpoints

### 2. **Configuration** (`config.py`)
- **Purpose**: Centralized configuration management
- **Key Settings**:
  - API configuration (host, port, debug mode)
  - External service credentials (Gemini, Supabase, Qdrant)
  - File upload settings
  - CORS origins
  - JWT settings

### 3. **API Routes** (`api/routes/`)
- **auth.py**: User authentication and profile management
- **wardrobe.py**: Wardrobe item CRUD operations and search
- **upload.py**: Image upload and AI classification
- **chatbot.py**: AI conversation and styling advice

### 4. **Core Services** (`services/`)
- **chatbot_functions.py**: LangGraph-based AI conversation processing
- **system_prompts.py**: Centralized AI prompts
- **wardrobe_search.py**: Wardrobe search functionality
- **simplified_gemini_service.py**: Image classification service
- **qdrant_service.py**: Vector database operations

### 5. **Database Layer** (`database/`)
- **models.py**: Pydantic data models
- **supabase_client.py**: Supabase database client
- **schema.sql**: Database schema definitions

---

## API Endpoints & Workflows

### Authentication Workflow (`/api/auth`)

#### User Registration
```
POST /api/auth/register
```
**Flow**:
1. Receive user data (email, password, profile info)
2. Hash password using bcrypt
3. Generate UUID for user
4. Store in Supabase `users` table
5. Return user profile (excluding password)

**Modules Used**:
- `auth.py` → `supabase_client.py` → Supabase Database

#### User Login
```
POST /api/auth/login
```
**Flow**:
1. Validate email/password
2. Verify password hash
3. Return user profile

#### User Profile Management
```
GET /api/auth/user/{user_id}
POST /api/auth/create-user
```

### Wardrobe Management Workflow (`/api/wardrobe`)

#### Get User Wardrobe
```
GET /api/wardrobe/user/{user_id}
```
**Flow**:
1. Query Supabase for user's wardrobe items
2. Apply optional filters (category, color, occasion)
3. Return filtered results

#### Wardrobe Search
```
GET /api/wardrobe/search
```
**Flow**:
1. Receive search query and user_id
2. Call Qdrant vector search
3. Return semantically similar items

**Modules Used**:
- `wardrobe.py` → `qdrant_service.py` → Qdrant Vector DB

#### Wardrobe Statistics
```
GET /api/wardrobe/stats/{user_id}
```
**Flow**:
1. Query all user items
2. Calculate category/color/occasion distributions
3. Return statistical summary

### Image Upload & Classification Workflow (`/api/upload`)

#### AI-Powered Upload
```
POST /api/upload/image
```
**Flow**:
1. **File Validation**: Check file size and type
2. **File Storage**: Save image to local filesystem
3. **AI Classification**: Use Gemini Vision to analyze clothing
4. **Database Storage**: Store metadata in Supabase
5. **Vector Indexing**: Add to Qdrant for semantic search
6. **Response**: Return classified wardrobe item

**Modules Used**:
- `upload.py` → `simplified_gemini_service.py` → Gemini Vision API
- `upload.py` → `supabase_client.py` → Supabase Database
- `upload.py` → `qdrant_service.py` → Qdrant Vector DB

#### Manual Upload
```
POST /api/upload/image/manual
```
**Flow**:
1. **File Validation**: Check file size and type
2. **File Storage**: Save image to local filesystem
3. **Manual Metadata**: Use provided classification data
4. **Database Storage**: Store in Supabase
5. **Vector Indexing**: Add to Qdrant
6. **Response**: Return wardrobe item

#### Batch Upload
```
POST /api/upload/batch
```
**Flow**:
1. Process multiple files sequentially
2. Handle individual errors gracefully
3. Return successful uploads and error list

### AI Chatbot Workflow (`/api/chatbot`)

#### Chat with AI Stylist
```
POST /api/chatbot/chat
```
**Flow**:
1. **User Context**: Retrieve user profile from database
2. **Session Management**: Get or create chat session
3. **Chat History**: Load previous messages
4. **AI Processing**: Use LangGraph to process query
5. **Function Calling**: LLM decides when to search wardrobe
6. **Response Generation**: Generate contextual response
7. **Message Storage**: Save user and AI messages
8. **Outfit Recommendations**: Return relevant wardrobe items

**Modules Used**:
- `chatbot.py` → `chatbot_functions.py` → LangGraph
- `chatbot_functions.py` → `system_prompts.py` → AI Prompts
- `chatbot_functions.py` → `wardrobe_search.py` → Wardrobe Search
- `wardrobe_search.py` → `qdrant_service.py` → Vector Search

#### Chat Session Management
```
GET /api/chatbot/sessions/{user_id}
GET /api/chatbot/session/{session_id}/messages
POST /api/chatbot/session
DELETE /api/chatbot/session/{session_id}
```

---

## Data Flow Diagrams

### Image Upload & Classification Flow
```
User Upload → File Validation → Local Storage → Gemini Vision → 
Supabase Storage → Qdrant Indexing → Response
```

### AI Chat Flow
```
User Message → User Context → LangGraph Processing → 
Function Calling Decision → Wardrobe Search (if needed) → 
Response Generation → Message Storage → Response
```

### Wardrobe Search Flow
```
Search Query → CLIP Embedding → Qdrant Vector Search → 
Filter by User → Similarity Ranking → Results
```

---

## Module Interactions

### Core Service Dependencies
```
main.py
├── config.py (settings)
├── api/routes/
│   ├── auth.py → database/supabase_client.py
│   ├── wardrobe.py → services/qdrant_service.py
│   ├── upload.py → services/simplified_gemini_service.py
│   └── chatbot.py → services/chatbot_functions.py
└── services/
    ├── chatbot_functions.py → services/system_prompts.py
    ├── chatbot_functions.py → services/wardrobe_search.py
    ├── wardrobe_search.py → services/qdrant_service.py
    ├── simplified_gemini_service.py → services/system_prompts.py
    └── qdrant_service.py → sentence-transformers (CLIP)
```

### External Service Dependencies
```
Backend Services
├── Google Gemini API
│   ├── Gemini 2.0 Flash (Text + Vision)
│   └── Used for: AI chat, image classification
├── Supabase Database
│   ├── PostgreSQL with RLS
│   └── Used for: User data, wardrobe items, chat history
└── Qdrant Vector Database
    ├── CLIP embeddings (512 dimensions)
    └── Used for: Semantic wardrobe search
```

---

## Service Dependencies

### 1. **Chatbot Functions** (`services/chatbot_functions.py`)
**Dependencies**:
- `langgraph` - State machine for conversation flow
- `langchain_google_genai` - Gemini LLM integration
- `services.system_prompts` - AI prompts
- `services.wardrobe_search` - Wardrobe search tool

**Key Classes**:
- `ChatState`: LangGraph state definition
- `ChatbotProcessor`: Main processing logic
- `wardrobe_search_tool`: LangChain tool for wardrobe search

### 2. **System Prompts** (`services/system_prompts.py`)
**Dependencies**: None (pure functions)
**Functions**:
- `get_fashion_assistant_system_prompt()`: Main AI personality
- `get_clothing_classification_prompt()`: Image analysis prompt
- `get_wardrobe_search_context_prompt()`: Search result formatting

### 3. **Wardrobe Search** (`services/wardrobe_search.py`)
**Dependencies**:
- `services.qdrant_service` - Vector database operations
**Functions**:
- `search_wardrobe_items()`: Main search function
- `get_outfit_suggestions()`: Outfit building helper

### 4. **Simplified Gemini Service** (`services/simplified_gemini_service.py`)
**Dependencies**:
- `google.generativeai` - Gemini API client
- `PIL` - Image processing
- `services.system_prompts` - Classification prompts
**Functions**:
- `classify_clothing()`: Image analysis and classification

### 5. **Qdrant Service** (`services/qdrant_service.py`)
**Dependencies**:
- `qdrant_client` - Vector database client
- `sentence_transformers` - CLIP model for embeddings
**Functions**:
- `generate_embedding()`: Text to vector conversion
- `add_wardrobe_item()`: Add item to vector store
- `search_similar_items()`: Semantic search
- `delete_item()`: Remove item from vector store

---

## Database Schema

### Supabase Tables

#### Users Table
```sql
users (
    user_id: UUID (Primary Key)
    email: TEXT (Unique)
    name: TEXT
    gender: TEXT
    age: INTEGER
    body_type: TEXT
    skin_tone: TEXT
    preferred_styles: TEXT[]
    password_hash: TEXT
    created_at: TIMESTAMP
)
```

#### Wardrobe Items Table
```sql
wardrobe_items (
    item_id: TEXT (Primary Key)
    user_id: UUID (Foreign Key)
    category: TEXT
    color: TEXT
    style: TEXT
    fabric: TEXT
    occasion: TEXT[]
    description: TEXT
    image_path: TEXT
    image_url: TEXT
    created_at: TIMESTAMP
)
```

#### Chat Sessions Table
```sql
chat_sessions (
    session_id: UUID (Primary Key)
    user_id: UUID (Foreign Key)
    session_name: TEXT
    created_at: TIMESTAMP
    updated_at: TIMESTAMP
)
```

#### Chat Messages Table
```sql
chat_messages (
    message_id: UUID (Primary Key)
    session_id: UUID (Foreign Key)
    role: TEXT ('user' or 'assistant')
    content: TEXT
    timestamp: TIMESTAMP
)
```

### Qdrant Vector Store
```
Collection: wardrobe_items
- Vector Dimension: 512 (CLIP ViT-B/32)
- Distance Metric: Cosine Similarity
- Payload: Complete wardrobe item metadata
- Filtering: user_id, category, occasion
```

---

## External Services

### 1. **Google Gemini API**
- **Model**: `gemini-2.0-flash-exp`
- **Usage**: 
  - Text generation for AI chat
  - Vision analysis for image classification
- **Configuration**: API key in environment variables

### 2. **Supabase**
- **Service**: PostgreSQL database with real-time features
- **Authentication**: Service key for backend operations
- **Features**: Row Level Security (RLS), real-time subscriptions
- **Configuration**: URL and service key in environment variables

### 3. **Qdrant Vector Database**
- **Purpose**: Semantic search for wardrobe items
- **Model**: CLIP ViT-B/32 for embeddings
- **Features**: Vector similarity search, filtering
- **Configuration**: URL and API key in environment variables

---

## Key Workflow Examples

### Example 1: Complete Image Upload Flow
```
1. User uploads image via POST /api/upload/image
2. File validation (size, type)
3. Save to local filesystem
4. Gemini Vision analyzes image → JSON classification
5. Store metadata in Supabase wardrobe_items table
6. Generate CLIP embedding from text description
7. Store vector in Qdrant with user_id filter
8. Return WardrobeItemResponse to frontend
```

### Example 2: AI Chat with Wardrobe Search
```
1. User sends message via POST /api/chatbot/chat
2. Retrieve user profile and chat history
3. LangGraph processes message with system prompt
4. LLM decides to call wardrobe_search_tool
5. Tool searches Qdrant with user query
6. LLM generates response with wardrobe context
7. Save both messages to database
8. Return response with outfit recommendations
```

### Example 3: Wardrobe Search Flow
```
1. User searches via GET /api/wardrobe/search
2. Generate CLIP embedding from search query
3. Query Qdrant with user_id filter
4. Apply additional filters (category, occasion)
5. Rank results by similarity score
6. Return top matching items
```

---

## Error Handling & Logging

### Global Exception Handling
- **Location**: `main.py`
- **Purpose**: Catch unhandled exceptions
- **Response**: Generic error message (detailed in debug mode)

### Service-Level Error Handling
- **Pattern**: Try-catch blocks with logging
- **Fallbacks**: Default values for failed operations
- **Logging**: Structured logging with context

### Database Error Handling
- **Supabase**: HTTP status code mapping
- **Qdrant**: Connection and query error handling
- **File Operations**: Cleanup on failure

---

## Performance Considerations

### Caching Strategy
- **Singleton Services**: Reuse service instances
- **Model Loading**: CLIP model loaded once at startup
- **Database Connections**: Connection pooling via Supabase client

### Optimization Points
- **Vector Search**: Limit results and use filters
- **Image Processing**: Resize images before analysis
- **Chat History**: Limit to recent messages
- **Batch Operations**: Process multiple uploads efficiently

---

## Security Considerations

### Authentication
- **Password Hashing**: bcrypt with salt
- **Service Keys**: Environment variable storage
- **CORS**: Configured for specific origins

### Data Protection
- **RLS**: Row Level Security in Supabase
- **File Validation**: Type and size checking
- **Input Sanitization**: Pydantic model validation

---

This documentation provides a comprehensive overview of the AI Virtual Stylist backend workflow, showing how each module interacts and contributes to the overall system functionality.
