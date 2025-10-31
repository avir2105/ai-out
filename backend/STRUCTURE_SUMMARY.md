# Backend Code Structure Summary

## New Organized Structure

The backend code has been restructured into a clean, organized architecture with clear separation of concerns:

### 1. **System Prompts** (`backend/services/system_prompts.py`)
- **Purpose**: Centralized location for all AI prompts
- **Contains**:
  - `get_fashion_assistant_system_prompt()` - Main chatbot system prompt
  - `get_clothing_classification_prompt()` - Clothing analysis prompt
  - `get_wardrobe_search_context_prompt()` - Wardrobe search context formatting

### 2. **Chatbot Functions** (`backend/services/chatbot_functions.py`)
- **Purpose**: Core chatbot functionality and processing logic
- **Contains**:
  - `ChatState` - LangGraph state definition
  - `wardrobe_search_tool` - LangChain tool for wardrobe search
  - `ChatbotProcessor` - Main chatbot processing class
  - `chatbot_processor` - Singleton instance

### 3. **Routing Logic** (`backend/api/routes/chatbot.py`)
- **Purpose**: Pure API routing and request handling
- **Contains**:
  - FastAPI route handlers
  - Database operations
  - Session management
  - Response formatting

### 4. **Other Services** (Unchanged)
- `backend/services/simplified_gemini_service.py` - Image classification
- `backend/services/wardrobe_search.py` - Wardrobe search functions
- `backend/services/qdrant_service.py` - Vector database operations

## Benefits of New Structure

1. **Separation of Concerns**: Each file has a single, clear responsibility
2. **Maintainability**: Prompts and functions are easier to find and update
3. **Reusability**: Functions can be imported and used across different modules
4. **Testability**: Each component can be tested independently
5. **Scalability**: Easy to add new prompts or functions without affecting routing

## File Dependencies

```
chatbot.py (routing) 
    ↓ imports
chatbot_functions.py (core logic)
    ↓ imports
system_prompts.py (prompts)
    ↓ imports
wardrobe_search.py (search functions)
```

## Migration Notes

- Removed `simplified_chatbot.py` (functionality moved to `chatbot_functions.py`)
- Updated imports in `chatbot.py` and `simplified_gemini_service.py`
- All existing functionality preserved
- No breaking changes to API endpoints
