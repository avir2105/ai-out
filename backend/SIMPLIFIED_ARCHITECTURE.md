# Simplified LangGraph Architecture

## Overview

The backend has been restructured to use advanced LangGraph concepts with a clean, simplified architecture:

- **Single System Prompt**: One comprehensive prompt handles all fashion queries
- **LLM-Driven Intent**: No hardcoded rules - the LLM determines when to call functions
- **Function Calling**: Based on docstrings, not hardcoded routing
- **Single Tool**: Only one wardrobe search function
- **Clean Separation**: Each function in its own file

## Architecture Components

### 1. Simplified Chatbot (`services/simplified_chatbot.py`)
- **Single Node Graph**: Uses LangGraph with just one processing node
- **System Prompt**: Comprehensive prompt that handles all fashion queries
- **Function Calling**: LLM decides when to call `wardrobe_search_tool`
- **No Hardcoded Routing**: Intent is determined by LLM, not rules

### 2. Wardrobe Search (`services/wardrobe_search.py`)
- **Single Function**: `search_wardrobe_items()` with detailed docstring
- **LLM Function Calling**: Docstring describes when and how to use the function
- **Helper Function**: `get_outfit_suggestions()` for outfit building
- **Clean Interface**: Simple, focused functionality

### 3. Simplified Gemini Service (`services/simplified_gemini_service.py`)
- **Clothing Classification Only**: Removed all other functionality
- **Vision Model**: Only for analyzing uploaded clothing images
- **Essential Function**: `classify_clothing()` for uploads

### 4. Qdrant Service (`services/qdrant_service.py`)
- **Unchanged**: Still handles vector storage and search
- **Core Functionality**: Embedding generation and similarity search

## Key Features

### Single System Prompt
The system prompt handles all fashion queries and includes:
- User profile context
- Capability descriptions
- Function calling guidelines
- Response style instructions

### LLM-Driven Function Calling
- LLM reads the docstring of `wardrobe_search_tool`
- Decides when to call the function based on user query
- No hardcoded intent classification
- Natural language understanding

### Clean Function Design
```python
@tool
async def wardrobe_search_tool(query: str, user_id: str, limit: int = 10) -> List[Dict]:
    """
    Search for wardrobe items based on user query and preferences.
    
    This function searches through the user's wardrobe to find items that match
    the given query. It can be used to find specific clothing items, colors,
    styles, or items suitable for particular occasions.
    
    Args:
        query (str): The search query describing what the user is looking for.
                    Examples: "blue jeans", "formal shirt", "casual wear", 
                    "party dress", "winter jacket", "black shoes"
        user_id (str): The unique identifier of the user whose wardrobe to search
        limit (int, optional): Maximum number of items to return. Defaults to 10.
    
    Returns:
        List[Dict]: A list of wardrobe items matching the query...
    """
```

## Usage Examples

### General Fashion Advice
```
User: "What should I wear for a job interview?"
LLM: Provides general advice without calling wardrobe search
```

### Wardrobe-Specific Query
```
User: "Do I have any blue shirts?"
LLM: Calls wardrobe_search_tool with query="blue shirts"
```

### Outfit Building
```
User: "Help me build an outfit for a party"
LLM: Calls wardrobe_search_tool multiple times for different categories
```

## Benefits

1. **Simplified Architecture**: Single prompt, single tool, clean separation
2. **LLM-Driven**: No hardcoded rules, natural language understanding
3. **Maintainable**: Each function in its own file with clear purpose
4. **Extensible**: Easy to add new functions with proper docstrings
5. **Efficient**: Minimal overhead, focused functionality

## File Structure

```
backend/services/
├── simplified_chatbot.py      # Main chatbot with LangGraph
├── wardrobe_search.py         # Wardrobe search functions
├── simplified_gemini_service.py # Clothing classification only
└── qdrant_service.py          # Vector storage (unchanged)
```

## Migration Notes

- Old `langgraph_chatbot.py` and `gemini_service.py` removed
- Updated `chatbot.py` route to use `simplified_chatbot`
- Updated `upload.py` route to use `simplified_gemini_service`
- All functionality preserved with cleaner architecture
