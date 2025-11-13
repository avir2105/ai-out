"""
Tool Executor

Handles execution of LangChain tools called by the LLM.
Routes tool calls to appropriate handlers.
"""

import logging
from typing import Dict, List, Optional, Tuple
from services.chatbot.handlers import (
    handle_wardrobe_search,
    handle_search_top_wear,
    handle_search_bottom_wear,
    handle_store_selected_item
)

logger = logging.getLogger(__name__)


async def execute_tool_call(
    tool_name: str,
    args: Dict,
    user_id: str,
    recent_search_results: List[Dict],
    selected_items: Dict
) -> Tuple[List[Dict], Dict, Optional[str]]:
    """
    Execute a tool call and return the results.
    
    Args:
        tool_name: Name of the tool to execute
        args: Arguments for the tool
        user_id: User identifier
        recent_search_results: Results from recent searches (for item lookup)
        selected_items: Currently selected items
        
    Returns:
        Tuple of (wardrobe_items, updated_selected_items, outfit_stage)
    """
    wardrobe_items = []
    updated_selected_items = selected_items.copy()
    outfit_stage = None
    
    try:
        if tool_name == 'wardrobe_search_tool':
            items, new_results = await handle_wardrobe_search(args, user_id)
            wardrobe_items.extend(items)
            recent_search_results = new_results
            
        elif tool_name == 'search_top_wear':
            items, new_results, stage = await handle_search_top_wear(args, user_id)
            wardrobe_items.extend(items)
            recent_search_results = new_results
            if stage:
                outfit_stage = stage
                
        elif tool_name == 'search_bottom_wear':
            items, new_results, stage = await handle_search_bottom_wear(args, user_id, selected_items)
            wardrobe_items.extend(items)
            recent_search_results = new_results
            outfit_stage = stage
            
        elif tool_name == 'store_selected_item':
            updated_items, stage = await handle_store_selected_item(
                args, user_id, recent_search_results, selected_items
            )
            updated_selected_items = updated_items
            if stage:
                outfit_stage = stage
            
    except Exception as e:
        logger.error(f"Error executing tool {tool_name}: {str(e)}")
    
    return wardrobe_items, updated_selected_items, outfit_stage

