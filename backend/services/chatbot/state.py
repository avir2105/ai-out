"""
Chat State Definition

Defines the TypedDict state structure for LangGraph chat conversations.
"""

from typing import TypedDict, List, Optional, Dict, Annotated
import operator


class ChatState(TypedDict):
    """State for chat conversation"""
    messages: Annotated[List, operator.add]
    user_id: str
    user_context: Optional[Dict]
    wardrobe_items: Optional[List[Dict]]
    final_response: Optional[str]
    selected_items: Optional[Dict]  # Stores selected top/bottom items
    outfit_stage: Optional[str]  # Current outfit selection stage

