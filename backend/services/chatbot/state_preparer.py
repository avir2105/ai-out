"""
State Preparer

Prepares chat state from user input and history.
"""

from langchain.schema import HumanMessage, AIMessage
from services.chatbot.state import ChatState
from typing import Optional, Dict, List


def prepare_chat_state(
    message: str,
    user_id: str,
    user_context: Optional[Dict] = None,
    chat_history: Optional[List] = None
) -> ChatState:
    """
    Prepare initial chat state from user input.
    
    Args:
        message: User's message
        user_id: User identifier
        user_context: User profile information
        chat_history: Previous conversation messages
        
    Returns:
        Initial chat state
    """
    messages = []
    if chat_history:
        for msg in chat_history:
            if msg.get("role") == "user":
                messages.append(HumanMessage(content=msg["content"]))
            else:
                messages.append(AIMessage(content=msg["content"]))
    
    messages.append(HumanMessage(content=message))
    
    return ChatState(
        messages=messages,
        user_id=user_id,
        user_context=user_context or {},
        wardrobe_items=None,
        final_response=None,
        selected_items=None,
        outfit_stage=None
    )

