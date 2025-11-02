"""
Store Selected Item Handler

Handles execution of store_selected_item tool.
"""

import logging
from typing import Dict, List, Optional, Tuple
from services.chatbot.tools import store_selected_item

logger = logging.getLogger(__name__)


async def handle_store_selected_item(
    args: Dict,
    user_id: str,
    recent_search_results: List[Dict],
    selected_items: Dict
) -> Tuple[Dict, Optional[str]]:
    """Handle store_selected_item execution"""
    item_id = args.get('item_id')
    item_category = args.get('item_category')
    
    # Find full item details from recent search results
    full_item = None
    for item in recent_search_results:
        if item.get('item_id') == item_id:
            full_item = item
            break
    
    if not full_item:
        full_item = {'item_id': item_id, 'category': item_category}
    
    await store_selected_item.ainvoke({
        'item_id': item_id,
        'item_category': item_category,
        'user_id': user_id
    })
    
    # Store based on category
    top_categories = ['T-Shirt', 'Shirt', 'Blouse', 'Top', 'Sweater', 'Hoodie']
    bottom_categories = ['Jeans', 'Pants', 'Skirt', 'Shorts', 'Trousers', 'Leggings']
    
    updated_items = selected_items.copy()
    outfit_stage = None
    
    if any(cat.lower() in item_category.lower() for cat in top_categories):
        updated_items['top'] = full_item
        outfit_stage = "tops_selected"
    elif any(cat.lower() in item_category.lower() for cat in bottom_categories):
        updated_items['bottom'] = full_item
        outfit_stage = "complete"
    
    logger.info(f"Stored selected item: {item_category} ({item_id})")
    return updated_items, outfit_stage

