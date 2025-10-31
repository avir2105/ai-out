"""
Wardrobe Search Service

This service provides a single function for searching wardrobe items based on user queries.
The function is designed to be called by LLM through function calling based on its docstring.
"""

import logging
from typing import List, Dict, Optional
from services.qdrant_service import qdrant_service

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
    
    Args:
        query (str): The search query describing what the user is looking for.
                    Examples: "blue jeans", "formal shirt", "casual wear", 
                    "party dress", "winter jacket", "black shoes"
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
