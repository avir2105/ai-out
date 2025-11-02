"""
Store Selected Item Tool

Tool for storing a selected wardrobe item for outfit building.
"""

from langchain.tools import tool
from typing import Dict


@tool
async def store_selected_item(item_id: str, item_category: str, user_id: str) -> Dict:
    """
    Store a selected wardrobe item for outfit building.
    
    Use this tool when the user explicitly selects an item (e.g., "I'll take option 1", "the first one", "I like the blue shirt").
    This stores the item so you can use it later when suggesting matching pieces.
    
    Args:
        item_id (str): The unique identifier of the selected item
        item_category (str): The category of the item (e.g., "T-Shirt", "Shirt", "Jeans", "Pants")
        user_id (str): The unique identifier of the user
    
    Returns:
        Dict: Confirmation with stored item information
    """
    return {
        "success": True,
        "item_id": item_id,
        "category": item_category,
        "message": f"Selected {item_category} stored"
    }

