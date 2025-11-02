"""
Wardrobe Search Tool

Tool for searching wardrobe items based on user query and preferences.
"""

from langchain.tools import tool
from typing import List, Dict, Optional
from services.wardrobe_search import search_wardrobe_items


@tool
async def wardrobe_search_tool(query: str, user_id: str, limit: int = 10, category: Optional[str] = None) -> List[Dict]:
    """
    Search for wardrobe items based on user query and preferences.
    
    This function searches through the user's wardrobe to find items that match
    the given query. It can be used to find specific clothing items, colors,
    styles, or items suitable for particular occasions.
    
    Args:
        query (str): The search query describing what the user is looking for.
                    Examples: "blue jeans", "formal shirt", "casual wear", 
                    "party dress", "winter jacket", "black shoes", "concert outfit"
        user_id (str): The unique identifier of the user whose wardrobe to search
        limit (int, optional): Maximum number of items to return. Defaults to 10.
        category (str, optional): Filter by clothing category. Examples: "T-Shirt", "Shirt", "Jeans", "Pants", "Dress", "Top"
    
    Returns:
        List[Dict]: A list of wardrobe items matching the query. Each item contains:
                   - item_id: unique identifier
                   - category: clothing category (e.g., "Jeans", "Dress", "T-Shirt")
                   - color: primary color
                   - style: style description (e.g., "Casual", "Formal")
                   - occasion: suitable occasions
                   - description: brief description
                   - score: relevance score (0-1)
    """
    filters = {}
    if category:
        filters['category'] = category
    return await search_wardrobe_items(query, user_id, limit, filters)

