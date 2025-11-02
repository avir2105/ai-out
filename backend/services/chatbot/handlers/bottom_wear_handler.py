"""
Bottom Wear Search Handler

Handles execution of search_bottom_wear tool.
"""

import logging
from typing import Dict, List, Tuple
from services.chatbot.tools import search_bottom_wear

logger = logging.getLogger(__name__)


async def handle_search_bottom_wear(
    args: Dict,
    user_id: str,
    selected_items: Dict
) -> Tuple[List[Dict], List[Dict], str]:
    """Handle search_bottom_wear execution"""
    occasion = args.get('occasion', '')
    selected_top = args.get('selected_top', {})
    limit = args.get('limit', 5)
    
    # Use stored top if available
    if selected_items.get('top') and (not selected_top or not selected_top.get('color')):
        selected_top = selected_items['top']
    
    items = await search_bottom_wear.ainvoke({
        'occasion': occasion,
        'selected_top': selected_top,
        'user_id': user_id,
        'limit': limit
    })
    logger.info(f"Bottom wear search executed: found {len(items)} items")
    return items, items, "searching_bottoms"

