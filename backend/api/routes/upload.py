from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from supabase import Client
from typing import List
from database.supabase_client import get_supabase
from database.models import WardrobeItemResponse
from services.simplified_gemini_service import simplified_gemini_service
from services.qdrant_service import qdrant_service
from config import settings
import logging
import uuid
import os
from pathlib import Path
import shutil
from datetime import datetime

logger = logging.getLogger(__name__)
router = APIRouter()

# Ensure upload directory exists
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)


@router.post("/image", response_model=WardrobeItemResponse)
async def upload_wardrobe_image(
    user_id: str = Form(...),
    file: UploadFile = File(...),
    supabase: Client = Depends(get_supabase)
):
    """
    Upload and process a wardrobe item image
    - Saves the image
    - Classifies using Gemini Vision
    - Stores metadata in Supabase
    - Adds to Qdrant vector store
    """
    try:
        # Validate file size
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
        
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File size exceeds maximum of {settings.MAX_FILE_SIZE} bytes"
            )
        
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Generate unique filename
        file_ext = file.filename.split('.')[-1]
        unique_filename = f"{uuid.uuid4()}.{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Image saved: {file_path}")
        
        # Classify with simplified Gemini Vision
        classification = await simplified_gemini_service.classify_clothing(file_path)
        
        # Generate item ID
        item_id = f"{classification['category'][0].upper()}{str(uuid.uuid4())[:8]}"
        
        # Prepare item data
        item_data = {
            "item_id": item_id,
            "user_id": user_id,
            "category": classification.get('category', 'Unknown'),
            "color": classification.get('color', 'Unknown'),
            "style": classification.get('style'),
            "fabric": classification.get('fabric'),
            "occasion": classification.get('occasion', []),
            "description": classification.get('description'),
            "image_path": file_path,
            "image_url": f"/uploads/{unique_filename}",
            "created_at": datetime.now().isoformat()
        }
        
        # Store in Supabase
        result = supabase.table("wardrobe_items").insert(item_data).execute()
        
        if not result.data:
            raise HTTPException(status_code=500, detail="Failed to store item")
        
        # Add to Qdrant vector store
        await qdrant_service.add_wardrobe_item(
            item_id=item_id,
            user_id=user_id,
            item_data=item_data
        )
        
        logger.info(f"Item {item_id} successfully created")
        
        return WardrobeItemResponse(**result.data[0])
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading image: {str(e)}")
        # Clean up file if it was saved
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch", response_model=List[WardrobeItemResponse])
async def upload_batch_images(
    user_id: str = Form(...),
    files: List[UploadFile] = File(...),
    supabase: Client = Depends(get_supabase)
):
    """Upload multiple wardrobe images at once"""
    try:
        results = []
        errors = []
        
        for file in files:
            try:
                result = await upload_wardrobe_image(user_id, file, supabase)
                results.append(result)
            except Exception as e:
                errors.append({
                    "filename": file.filename,
                    "error": str(e)
                })
                logger.error(f"Error processing {file.filename}: {str(e)}")
        
        if errors:
            logger.warning(f"Batch upload completed with {len(errors)} errors")
        
        return results
        
    except Exception as e:
        logger.error(f"Error in batch upload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/image/manual", response_model=WardrobeItemResponse)
async def upload_wardrobe_image_manual(
    user_id: str = Form(...),
    file: UploadFile = File(...),
    category: str = Form(...),
    color: str = Form(...),
    style: str = Form(...),
    occasion: List[str] = Form(...),
    supabase: Client = Depends(get_supabase)
):
    """
    Upload a wardrobe item image with manual metadata entry
    - Saves the image
    - Uses provided metadata (no AI classification)
    - Stores metadata in Supabase
    - Adds to Qdrant vector store
    """
    try:
        # Validate file size
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
        
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File size exceeds maximum of {settings.MAX_FILE_SIZE} bytes"
            )
        
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Generate unique filename
        file_ext = file.filename.split('.')[-1]
        unique_filename = f"{uuid.uuid4()}.{file_ext}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Image saved: {file_path}")
        
        # Generate item ID
        item_id = f"{category[0].upper()}{str(uuid.uuid4())[:8]}"
        
        # Prepare item data with manual metadata
        item_data = {
            "item_id": item_id,
            "user_id": user_id,
            "category": category,
            "color": color,
            "style": style,
            "occasion": occasion,
            "description": f"{color} {style} {category}",
            "image_path": file_path,
            "image_url": f"/uploads/{unique_filename}",
            "created_at": datetime.now().isoformat()
        }
        
        # Store in Supabase
        result = supabase.table("wardrobe_items").insert(item_data).execute()
        
        if not result.data:
            raise HTTPException(status_code=500, detail="Failed to store item")
        
        # Add to Qdrant vector store
        await qdrant_service.add_wardrobe_item(
            item_id=item_id,
            user_id=user_id,
            item_data=item_data
        )
        
        logger.info(f"Manual item {item_id} successfully created")
        
        return WardrobeItemResponse(**result.data[0])
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading manual image: {str(e)}")
        # Clean up file if it was saved
        if 'file_path' in locals() and os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/item/{item_id}/metadata")
async def update_item_metadata(
    item_id: str,
    category: str = Form(None),
    color: str = Form(None),
    style: str = Form(None),
    occasion: List[str] = Form(None),
    supabase: Client = Depends(get_supabase)
):
    """Update wardrobe item metadata"""
    try:
        # Get existing item
        result = supabase.table("wardrobe_items").select("*").eq("item_id", item_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Item not found")
        
        existing_item = result.data[0]
        
        # Prepare update data
        update_data = {}
        if category:
            update_data['category'] = category
        if color:
            update_data['color'] = color
        if style:
            update_data['style'] = style
        if occasion:
            update_data['occasion'] = occasion
        
        # Update in Supabase
        result = supabase.table("wardrobe_items").update(update_data).eq("item_id", item_id).execute()
        
        # Update in Qdrant
        merged_data = {**existing_item, **update_data}
        await qdrant_service.add_wardrobe_item(
            item_id=item_id,
            user_id=existing_item['user_id'],
            item_data=merged_data
        )
        
        return {"message": "Item updated successfully", "item": result.data[0]}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating item: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

