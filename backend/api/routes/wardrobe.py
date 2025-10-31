from fastapi import APIRouter, HTTPException, Depends, Query
from supabase import Client
from database.supabase_client import get_supabase
from database.models import WardrobeItemResponse
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/user/{user_id}", response_model=List[WardrobeItemResponse])
async def get_user_wardrobe(
    user_id: str,
    category: Optional[str] = Query(None),
    color: Optional[str] = Query(None),
    occasion: Optional[str] = Query(None),
    supabase: Client = Depends(get_supabase)
):
    """Get all wardrobe items for a user with optional filters"""
    try:
        query = supabase.table("wardrobe_items").select("*").eq("user_id", user_id)
        
        if category:
            query = query.eq("category", category)
        if color:
            query = query.eq("color", color)
        if occasion:
            query = query.contains("occasion", [occasion])
        
        result = query.execute()
        
        return [WardrobeItemResponse(**item) for item in result.data]
        
    except Exception as e:
        logger.error(f"Error getting wardrobe: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/item/{item_id}", response_model=WardrobeItemResponse)
async def get_wardrobe_item(
    item_id: str,
    supabase: Client = Depends(get_supabase)
):
    """Get a specific wardrobe item"""
    try:
        result = supabase.table("wardrobe_items").select("*").eq("item_id", item_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Item not found")
        
        return WardrobeItemResponse(**result.data[0])
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting item: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/item/{item_id}")
async def delete_wardrobe_item(
    item_id: str,
    supabase: Client = Depends(get_supabase)
):
    """Delete a wardrobe item"""
    try:
        # Delete from vector store
        from services.qdrant_service import qdrant_service
        await qdrant_service.delete_item(item_id)
        
        # Delete from database
        result = supabase.table("wardrobe_items").delete().eq("item_id", item_id).execute()
        
        return {"message": "Item deleted successfully"}
        
    except Exception as e:
        logger.error(f"Error deleting item: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search", response_model=List[WardrobeItemResponse])
async def search_wardrobe(
    user_id: str = Query(...),
    query: str = Query(...),
    supabase: Client = Depends(get_supabase)
):
    """Search wardrobe items using semantic search via Qdrant"""
    try:
        from services.qdrant_service import qdrant_service
        
        # Search using Qdrant
        results = await qdrant_service.search_wardrobe(user_id=user_id, query=query, limit=20)
        
        return results
        
    except Exception as e:
        logger.error(f"Error searching wardrobe: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/{user_id}")
async def get_wardrobe_stats(
    user_id: str,
    supabase: Client = Depends(get_supabase)
):
    """Get wardrobe statistics"""
    try:
        result = supabase.table("wardrobe_items").select("*").eq("user_id", user_id).execute()
        
        items = result.data
        total_items = len(items)
        
        # Calculate stats
        categories = {}
        colors = {}
        occasions = {}
        
        for item in items:
            # Count categories
            cat = item.get('category', 'Unknown')
            categories[cat] = categories.get(cat, 0) + 1
            
            # Count colors
            col = item.get('color', 'Unknown')
            colors[col] = colors.get(col, 0) + 1
            
            # Count occasions
            for occ in item.get('occasion', []):
                occasions[occ] = occasions.get(occ, 0) + 1
        
        return {
            "total_items": total_items,
            "categories": categories,
            "colors": colors,
            "occasions": occasions,
            "most_common_category": max(categories, key=categories.get) if categories else None,
            "most_common_color": max(colors, key=colors.get) if colors else None
        }
        
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

