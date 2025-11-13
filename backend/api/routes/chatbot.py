from fastapi import APIRouter, HTTPException, Depends
from supabase import Client
from database.supabase_client import get_supabase
from database.models import (
    ChatRequest,
    ChatResponse,
    ChatMessage,
    ChatSessionCreate,
    ChatSessionResponse
)
from services.chatbot import chatbot_processor
from typing import List, Set
import logging
from datetime import datetime
import uuid
import re

logger = logging.getLogger(__name__)
router = APIRouter()


def extract_item_ids_from_response(response_text: str) -> Set[str]:
    """
    Extract item IDs mentioned in the LLM response.
    The LLM mentions items in format like "item_id: Pd46350f1" or "(item_id: Pd46350f1)"
    
    Args:
        response_text: The LLM response text
        
    Returns:
        Set of item IDs found in the response
    """
    # Pattern to match item_id: followed by alphanumeric ID
    pattern = r'item_id[:\s]+([A-Za-z0-9]+)'
    matches = re.findall(pattern, response_text, re.IGNORECASE)
    return set(matches)


@router.post("/chat", response_model=ChatResponse)
async def chat_with_stylist(
    request: ChatRequest,
    supabase: Client = Depends(get_supabase)
):
    """
    Chat with AI stylist using simplified LangGraph
    - Single system prompt handles all fashion queries
    - LLM determines when to search wardrobe
    - Function calling based on docstrings
    """
    try:
        # Get user context
        user_result = supabase.table("users").select("*").eq("user_id", request.user_id).execute()
        
        if not user_result.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        user_context = user_result.data[0]
        
        # Get or create chat session
        session_id = request.session_id
        if not session_id:
            # Create new session
            session_data = {
                "session_id": str(uuid.uuid4()),
                "user_id": request.user_id,
                "session_name": "New Chat",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            session_result = supabase.table("chat_sessions").insert(session_data).execute()
            session_id = session_result.data[0]["session_id"]
        
        # Get chat history
        history_result = supabase.table("chat_messages")\
            .select("*")\
            .eq("session_id", session_id)\
            .order("timestamp", desc=False)\
            .execute()
        
        chat_history = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in history_result.data
        ]
        
        # Get AI response using chatbot processor
        ai_result = await chatbot_processor.process_chat(
            message=request.message,
            user_id=request.user_id,
            user_context=user_context,
            chat_history=chat_history
        )
        
        # Save user message
        user_message_data = {
            "message_id": str(uuid.uuid4()),
            "session_id": session_id,
            "role": "user",
            "content": request.message,
            "timestamp": datetime.now().isoformat()
        }
        supabase.table("chat_messages").insert(user_message_data).execute()
        
        # Save AI message
        ai_message_data = {
            "message_id": str(uuid.uuid4()),
            "session_id": session_id,
            "role": "assistant",
            "content": ai_result["response"],
            "timestamp": datetime.now().isoformat()
        }
        supabase.table("chat_messages").insert(ai_message_data).execute()
        
        # Update session timestamp
        supabase.table("chat_sessions")\
            .update({"updated_at": datetime.now().isoformat()})\
            .eq("session_id", session_id)\
            .execute()
        
        # Get wardrobe items if any
        outfit_recommendations = None
        if ai_result.get("wardrobe_items"):
            wardrobe_items = ai_result["wardrobe_items"]
            
            # Extract item IDs mentioned in the LLM response to filter only relevant items
            # This fixes the issue where search returns more items than what LLM mentions
            response_text = ai_result.get("response", "")
            mentioned_item_ids = extract_item_ids_from_response(response_text)
            
            # Filter wardrobe_items to only include items mentioned in the response
            filtered_items = wardrobe_items
            if mentioned_item_ids:
                # Only include items whose item_id is mentioned in the response
                filtered_items = [
                    item for item in wardrobe_items 
                    if item.get("item_id") in mentioned_item_ids
                ]
                logger.info(f"Filtered wardrobe_items from {len(wardrobe_items)} to {len(filtered_items)} based on LLM response")
            
            # If no items matched the response, fall back to filtering by category/query context
            if not filtered_items and wardrobe_items:
                # Extract category keywords from user query for fallback filtering
                query_lower = request.message.lower()
                category_keywords = {
                    'pants': ['pants', 'pant', 'trousers', 'cargo', 'jeans', 'trouser'],
                    'shirts': ['shirt', 'shirts', 'top', 'tops', 'blouse', 't-shirt', 'tshirt'],
                    'dresses': ['dress', 'dresses', 'gown'],
                    'shoes': ['shoe', 'shoes', 'sneakers', 'boots', 'sandal'],
                    'jackets': ['jacket', 'coat', 'blazer', 'outerwear']
                }
                
                # Determine which category the query relates to
                matching_category = None
                for category, keywords in category_keywords.items():
                    if any(keyword in query_lower for keyword in keywords):
                        matching_category = category.title()  # Capitalize first letter
                        break
                
                # Filter items by category if we found a match
                if matching_category:
                    # Create a set of category variations to match
                    category_variations = {
                        'pants': ['pants', 'pant', 'trousers', 'trouser', 'bottoms'],
                        'shirts': ['shirt', 'shirts', 'top', 'tops', 'blouse', 't-shirt', 'tshirt'],
                        'dresses': ['dress', 'dresses', 'gown'],
                        'shoes': ['shoe', 'shoes', 'sneakers', 'boots', 'sandal', 'sandals'],
                        'jackets': ['jacket', 'coats', 'coat', 'blazer', 'outerwear']
                    }
                    
                    variations = category_variations.get(matching_category.lower(), [])
                    filtered_items = [
                        item for item in wardrobe_items 
                        if any(
                            var in item.get("category", "").lower() 
                            for var in variations
                        )
                    ]
                    logger.info(f"Fallback: Filtered items by category '{matching_category}' to {len(filtered_items)} items")
            
            # If still no filtered items, use original wardrobe_items (shouldn't happen normally)
            if not filtered_items:
                filtered_items = wardrobe_items
                logger.warning("No filtering applied, using all wardrobe_items")
            
            outfit_recommendations = []
            
            for item in filtered_items[:5]:  # Limit to top 5
                item_result = supabase.table("wardrobe_items")\
                    .select("*")\
                    .eq("item_id", item.get("item_id"))\
                    .execute()
                
                if item_result.data:
                    outfit_recommendations.append(item_result.data[0])
        
        return ChatResponse(
            session_id=session_id,
            message=ChatMessage(
                role="assistant",
                content=ai_result["response"],
                timestamp=datetime.now()
            ),
            outfit_recommendations=outfit_recommendations,
            selected_items=ai_result.get("selected_items"),
            outfit_stage=ai_result.get("outfit_stage")
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in chat: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{user_id}", response_model=List[ChatSessionResponse])
async def get_chat_sessions(
    user_id: str,
    supabase: Client = Depends(get_supabase)
):
    """Get all chat sessions for a user"""
    try:
        result = supabase.table("chat_sessions")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("updated_at", desc=True)\
            .execute()
        
        return [ChatSessionResponse(**session) for session in result.data]
        
    except Exception as e:
        logger.error(f"Error getting sessions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/{session_id}/messages")
async def get_session_messages(
    session_id: str,
    supabase: Client = Depends(get_supabase)
):
    """Get all messages in a chat session"""
    try:
        result = supabase.table("chat_messages")\
            .select("*")\
            .eq("session_id", session_id)\
            .order("timestamp", desc=False)\
            .execute()
        
        return result.data
        
    except Exception as e:
        logger.error(f"Error getting messages: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/session/{session_id}")
async def delete_chat_session(
    session_id: str,
    supabase: Client = Depends(get_supabase)
):
    """Delete a chat session and all its messages"""
    try:
        # Delete messages
        supabase.table("chat_messages").delete().eq("session_id", session_id).execute()
        
        # Delete session
        supabase.table("chat_sessions").delete().eq("session_id", session_id).execute()
        
        return {"message": "Session deleted successfully"}
        
    except Exception as e:
        logger.error(f"Error deleting session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/session", response_model=ChatSessionResponse)
async def create_chat_session(
    session_data: ChatSessionCreate,
    supabase: Client = Depends(get_supabase)
):
    """Create a new chat session"""
    try:
        new_session = {
            "session_id": str(uuid.uuid4()),
            "user_id": session_data.user_id,
            "session_name": session_data.session_name,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        result = supabase.table("chat_sessions").insert(new_session).execute()
        
        return ChatSessionResponse(**result.data[0])
        
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

