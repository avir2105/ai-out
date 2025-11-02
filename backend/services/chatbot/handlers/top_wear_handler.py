"""
Top Wear Search Handler

Handles execution of search_top_wear tool.
"""

import logging
from typing import Dict, List, Optional, Tuple
from services.chatbot.tools import search_top_wear

logger = logging.getLogger(__name__)


async def handle_search_top_wear(
    args: Dict,
    user_id: str
) -> Tuple[List[Dict], List[Dict], Optional[str]]:
    """Handle search_top_wear execution"""
    occasion = args.get('occasion', '')
    limit = args.get('limit', 5)
    
    items = await search_top_wear.ainvoke({
        'occasion': occasion,
        'user_id': user_id,
        'limit': limit
    })
    
    if items:
        logger.info(f"Top wear search executed for '{occasion}': found {len(items)} items")
        return items, items, "searching_tops"
    else:
        logger.warning(f"No top wear items found for occasion: {occasion}")
        return [], [], None

