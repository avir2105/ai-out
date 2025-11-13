"""
Wardrobe Search Handler

Handles execution of wardrobe_search_tool.
"""

import logging
from typing import Dict, List, Tuple
from services.chatbot.tools import wardrobe_search_tool

logger = logging.getLogger(__name__)


async def handle_wardrobe_search(
    args: Dict,
    user_id: str
) -> Tuple[List[Dict], List[Dict]]:
    """Handle wardrobe_search_tool execution"""
    search_query = args.get('query', '')
    limit = args.get('limit', 10)
    category = args.get('category')
    
    items = await wardrobe_search_tool.ainvoke({
        'query': search_query,
        'user_id': user_id,
        'limit': limit,
        'category': category
    })
    logger.info(f"Wardrobe search executed: '{search_query}' found {len(items)} items")
    return items, items

