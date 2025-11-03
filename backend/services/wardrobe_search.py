"""
Wardrobe Search Service

This service provides a single function for searching wardrobe items based on user queries.
The function is designed to be called by LLM through function calling based on its docstring.
"""

import logging
from typing import List, Dict, Optional
from services.qdrant_service import qdrant_service
from database.supabase_client import supabase_client

logger = logging.getLogger(__name__)


async def search_wardrobe_items(
    query: str,
    user_id: str,
    limit: int = 10,
    filters: Optional[Dict] = None
) -> List[Dict]:
    """
    Search for wardrobe items based on user query and preferences.
    
    This function searches through the user's wardrobe to find items that match
    the given query. It can be used to find specific clothing items, colors,
    styles, or items suitable for particular occasions.
    
    If the query indicates the user wants to see their entire wardrobe
    (e.g., "show me my wardrobe", "show wardrobe", "all my clothes"),
    it will return items grouped by category (2-3 per category).
    
    Args:
        query (str): The search query describing what the user is looking for.
                    Examples: "blue jeans", "formal shirt", "casual wear", 
                    "party dress", "winter jacket", "black shoes", "show me my wardrobe"
        user_id (str): The unique identifier of the user whose wardrobe to search
        limit (int, optional): Maximum number of items to return. Defaults to 10.
        filters (Dict, optional): Additional filters to apply. Can include:
                                 - category: specific clothing category
                                 - occasion: specific occasion type
                                 - color: specific color preference
                                 - style: specific style preference
    
    Returns:
        List[Dict]: A list of wardrobe items matching the query. Each item contains:
                   - item_id: unique identifier
                   - category: clothing category (e.g., "Jeans", "Dress", "T-Shirt")
                   - color: primary color
                   - style: style description (e.g., "Casual", "Formal")
                   - occasion: suitable occasions
                   - description: brief description
                   - score: relevance score (0-1)
    
    Example:
        >>> items = await search_wardrobe_items(
        ...     query="casual blue jeans for weekend",
        ...     user_id="user123",
        ...     limit=5
        ... )
        >>> print(f"Found {len(items)} items")
    """
    try:
        # Check if user wants to see entire wardrobe
        query_lower = query.lower().strip()
        wardrobe_show_keywords = [
            "show me my wardrobe",
            "show my wardrobe",
            "show wardrobe",
            "show me wardrobe",
            "my wardrobe",
            "show me all my clothes",
            "show all my clothes",
            "all my clothes",
            "what's in my wardrobe",
            "what is in my wardrobe",
            "just show me whatever is in my wardrobe"
        ]
        
        if any(keyword in query_lower for keyword in wardrobe_show_keywords):
            logger.info(f"User requested full wardrobe view - returning items by category")
            return await get_wardrobe_by_category(user_id, items_per_category=3)
        
        logger.info(f"Searching wardrobe for user {user_id} with query: {query}")
        
        # Search using Qdrant service
        items = await qdrant_service.search_similar_items(
            query=query,
            user_id=user_id,
            limit=limit,
            filters=filters
        )
        
        logger.info(f"Found {len(items)} wardrobe items for query: {query}")
        return items
        
    except Exception as e:
        logger.error(f"Error searching wardrobe items: {str(e)}")
        return []


# Additional helper function for building outfit recommendations
async def get_outfit_suggestions(
    occasion: str,
    user_id: str,
    preferred_colors: Optional[List[str]] = None,
    style_preference: Optional[str] = None
) -> Dict:
    """
    Get outfit suggestions for a specific occasion.
    
    This function searches for clothing items suitable for a given occasion
    and provides outfit recommendations based on the user's wardrobe.
    
    Args:
        occasion (str): The occasion to dress for (e.g., "work", "party", "casual", "formal")
        user_id (str): The unique identifier of the user
        preferred_colors (List[str], optional): List of preferred colors
        style_preference (str, optional): Preferred style (e.g., "casual", "formal", "trendy")
    
    Returns:
        Dict: Contains outfit suggestions with different clothing categories:
              - tops: suggested tops/shirts
              - bottoms: suggested pants/skirts
              - shoes: suggested footwear
              - accessories: suggested accessories
    """
    try:
        outfit_suggestions = {
            "occasion": occasion,
            "tops": [],
            "bottoms": [],
            "shoes": [],
            "accessories": []
        }
        
        # Search for different categories
        categories = ["tops", "bottoms", "shoes", "accessories"]
        
        for category in categories:
            query = f"{occasion} {category}"
            if style_preference:
                query += f" {style_preference}"
            
            filters = {"occasion": occasion}
            if preferred_colors:
                # This would need to be implemented in qdrant_service
                # For now, we'll search without color filter
                pass
            
            items = await search_wardrobe_items(
                query=query,
                user_id=user_id,
                limit=3,
                filters=filters
            )
            
            outfit_suggestions[category] = items
        
        return outfit_suggestions
        
    except Exception as e:
        logger.error(f"Error getting outfit suggestions: {str(e)}")
        return {
            "occasion": occasion,
            "tops": [],
            "bottoms": [],
            "shoes": [],
            "accessories": []
        }


async def get_wardrobe_by_category(
    user_id: str,
    items_per_category: int = 3
) -> List[Dict]:
    """
    Get wardrobe items grouped by category with a limit per category.
    Used when user wants to see their entire wardrobe overview.
    
    Args:
        user_id (str): The unique identifier of the user
        items_per_category (int): Maximum number of items to return per category. Defaults to 3.
    
    Returns:
        List[Dict]: A list of wardrobe items grouped by category (2-3 items per category).
                   Returns empty list if wardrobe is empty.
    """
    try:
        logger.info(f"Getting wardrobe items by category for user {user_id}")
        
        # Get all wardrobe items from database
        supabase = supabase_client.get_client()
        result = supabase.table("wardrobe_items").select("*").eq("user_id", user_id).execute()
        
        all_items = result.data
        
        # Check if wardrobe is empty
        if not all_items:
            logger.info(f"No items found in wardrobe for user {user_id}")
            return []
        
        # Group items by category
        items_by_category = {}
        for item in all_items:
            category = item.get('category', 'Other')
            if category not in items_by_category:
                items_by_category[category] = []
            items_by_category[category].append(item)
        
        # Limit items per category
        limited_items = []
        for category, items in items_by_category.items():
            limited_items.extend(items[:items_per_category])
        
        logger.info(f"Found {len(limited_items)} items across {len(items_by_category)} categories")
        return limited_items
        
    except Exception as e:
        logger.error(f"Error getting wardrobe by category: {str(e)}")
        return []
