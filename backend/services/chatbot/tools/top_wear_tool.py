"""
Top Wear Search Tool

Tool for searching top wear items suitable for a specific occasion.
"""

from langchain.tools import tool
from typing import List, Dict
from services.wardrobe_search import search_wardrobe_items


@tool
async def search_top_wear(occasion: str, user_id: str, limit: int = 5) -> List[Dict]:
    """
    Search for top wear items (shirts, t-shirts, blouses, tops) suitable for a specific occasion.
    
    Use this tool when the user wants to select top wear from their wardrobe.
    This searches for items in categories like T-Shirt, Shirt, Blouse, Top, etc.
    
    Args:
        occasion (str): The occasion or event (e.g., "concert", "work", "party", "casual", "formal")
        user_id (str): The unique identifier of the user
        limit (int, optional): Maximum number of items to return. Defaults to 5.
    
    Returns:
        List[Dict]: A list of top wear items suitable for the occasion
    """
    query = f"{occasion} top wear shirt t-shirt blouse"
    items = await search_wardrobe_items(query, user_id, limit * 2, None)
    
    # Filter to top-like categories
    top_categories = ['T-Shirt', 'Shirt', 'Blouse', 'Top', 'Sweater', 'Hoodie', 'Tank Top', 'Crop Top']
    top_items = [item for item in items if any(cat.lower() in item.get('category', '').lower() for cat in top_categories)]
    
    return top_items[:limit]

