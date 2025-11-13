"""
Tool Processor

Processes tool calls and auto-triggers from LLM responses.
"""

import logging
from typing import Dict, List, Optional, Tuple
from services.chatbot.wardrobe_trigger import (
    should_auto_trigger_wardrobe_search,
    auto_trigger_top_wear_search
)

logger = logging.getLogger(__name__)


async def process_tools_and_triggers(
    response,
    user_id: str,
    messages: List,
    selected_items: Dict,
    execute_tools_func
) -> Tuple[List[Dict], Dict, Optional[str]]:
    """
    Process tool calls and auto-triggers from LLM response.
    
    Args:
        response: LLM response object
        user_id: User identifier
        messages: Conversation messages
        selected_items: Currently selected items
        execute_tools_func: Function to execute tool calls
        
    Returns:
        Tuple of (wardrobe_items, updated_selected_items, outfit_stage)
    """
    wardrobe_items = []
    recent_search_results = []
    current_selected_items = selected_items.copy() if selected_items else {}
    current_outfit_stage = None
    
    # Check for auto-trigger
    user_message_content = messages[-1].content if hasattr(messages[-1], 'content') else str(messages[-1])
    has_tool_calls = hasattr(response, 'tool_calls') and response.tool_calls
    made_top_wear_call = any(tc.get('name') == 'search_top_wear' for tc in response.tool_calls) if has_tool_calls else False
    
    if should_auto_trigger_wardrobe_search(user_message_content, has_tool_calls, made_top_wear_call):
        logger.warning("User chose wardrobe but LLM didn't call search_top_wear")
        auto_items, auto_stage = await auto_trigger_top_wear_search(None, user_id, messages)
        if auto_items:
            wardrobe_items.extend(auto_items)
            recent_search_results = auto_items
            current_outfit_stage = auto_stage
    
    # Execute tool calls
    if has_tool_calls:
        for tool_call in response.tool_calls:
            items, updated_selected, stage = await execute_tools_func(
                tool_call['name'],
                tool_call['args'],
                user_id,
                recent_search_results,
                current_selected_items
            )
            wardrobe_items.extend(items)
            if updated_selected:
                current_selected_items = updated_selected
            if stage:
                current_outfit_stage = stage
            if items:
                recent_search_results = items
    
    return wardrobe_items, current_selected_items, current_outfit_stage

