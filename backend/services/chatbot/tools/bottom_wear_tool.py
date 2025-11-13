"""
Bottom Wear Search Tool

Tool for searching bottom wear items that match a selected top.
"""

from langchain.tools import tool
from typing import List, Dict
from services.wardrobe_search import search_wardrobe_items


@tool
async def search_bottom_wear(occasion: str, selected_top: Dict, user_id: str, limit: int = 5) -> List[Dict]:
    """
    Search for bottom wear items (pants, jeans, skirts) that match a selected top.
    
    Use this tool after a top has been selected to find matching bottom wear.
    The search considers the color, style, and occasion of the selected top.
    
    Args:
        occasion (str): The occasion or event (e.g., "concert", "work", "party")
        selected_top (Dict): The previously selected top item with fields like color, style, category.
                           Should be a full item object with at least: item_id, color, style, category
        user_id (str): The unique identifier of the user
        limit (int, optional): Maximum number of items to return. Defaults to 5.
    
    Returns:
        List[Dict]: A list of bottom wear items that complement the selected top
    """
    top_color = selected_top.get('color', '')
    top_style = selected_top.get('style', '')
    
    query = f"{occasion} bottom wear pants jeans skirt matching {top_color} {top_style}"
    items = await search_wardrobe_items(query, user_id, limit * 2, None)
    
    # Filter to bottom-like categories
    bottom_categories = ['Jeans', 'Pants', 'Trousers', 'Skirt', 'Shorts', 'Leggings']
    bottom_items = [item for item in items if any(cat.lower() in item.get('category', '').lower() for cat in bottom_categories)]
    
    return bottom_items[:limit]

