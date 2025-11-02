"""
Item Validator

Validates wardrobe items to ensure they have required fields.
"""

import logging
from typing import List, Dict

logger = logging.getLogger(__name__)


def validate_wardrobe_items(items: List[Dict]) -> List[Dict]:
    """
    Validate wardrobe items and filter out invalid ones.
    
    Args:
        items: List of wardrobe items to validate
        
    Returns:
        List of valid wardrobe items
    """
    valid_items = []
    
    for item in items:
        if item.get('item_id') and item.get('category'):
            valid_items.append(item)
        else:
            logger.warning(f"Skipping invalid item: {item}")
    
    if not valid_items and items:
        logger.error("No valid wardrobe items found after validation")
    
    return valid_items

