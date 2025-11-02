"""
Wardrobe Trigger

Handles automatic triggering of wardrobe searches when user mentions wardrobe.
"""

import logging
from typing import List, Optional
from services.chatbot.tools import search_top_wear

logger = logging.getLogger(__name__)


def should_auto_trigger_wardrobe_search(user_message: str, has_tool_calls: bool, made_top_wear_call: bool) -> bool:
    """
    Check if wardrobe search should be auto-triggered.
    
    Args:
        user_message: User's message content
        has_tool_calls: Whether LLM made tool calls
        made_top_wear_call: Whether search_top_wear was called
        
    Returns:
        True if wardrobe search should be triggered
    """
    wardrobe_keywords = ['from wardrobe', 'wardrobe', 'my wardrobe', 'from my wardrobe']
    user_wants_wardrobe = any(keyword in user_message.lower() for keyword in wardrobe_keywords)
    
    return user_wants_wardrobe and not made_top_wear_call


def extract_occasion_from_history(messages: List, max_lookback: int = 5) -> Optional[str]:
    """
    Extract occasion from conversation history.
    
    Args:
        messages: Conversation messages
        max_lookback: Maximum messages to look back
        
    Returns:
        Extracted occasion or None
    """
    occasion_keywords = ['concert', 'party', 'work', 'date', 'interview', 'wedding', 'formal', 'casual']
    
    for msg in messages[-max_lookback:]:
        msg_content = msg.content if hasattr(msg, 'content') else str(msg)
        for occ in occasion_keywords:
            if occ in msg_content.lower():
                return occ
    
    return None


async def auto_trigger_top_wear_search(
    occasion: Optional[str],
    user_id: str,
    messages: List
) -> tuple[List[dict], Optional[str]]:
    """
    Automatically trigger top wear search.
    
    Args:
        occasion: Extracted occasion
        user_id: User identifier
        messages: Conversation messages
        
    Returns:
        Tuple of (found_items, outfit_stage)
    """
    if not occasion:
        occasion = extract_occasion_from_history(messages) or 'casual'
    
    logger.info(f"Attempting automatic search_top_wear for occasion: {occasion}")
    
    try:
        items = await search_top_wear.ainvoke({
            'occasion': occasion,
            'user_id': user_id,
            'limit': 5
        })
        
        if items:
            logger.info(f"Auto-triggered search found {len(items)} items")
            return items, "searching_tops"
    except Exception as e:
        logger.error(f"Error in auto-triggered search: {str(e)}")
    
    return [], None

