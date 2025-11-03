from fastapi import APIRouter, HTTPException, Depends
from supabase import Client
from database.supabase_client import get_supabase
from database.models import UserCreate, UserResponse, LoginRequest
from datetime import datetime
import logging
import bcrypt
import uuid

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/register", response_model=UserResponse)
async def register_user(
    user: UserCreate,
    supabase: Client = Depends(get_supabase)
):
    """Register a new user"""
    try:
        # Hash password
        hashed_password = bcrypt.hashpw(
            user.password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        
        # Create user in Supabase
        user_data = {
            "user_id": str(uuid.uuid4()),
            "email": user.email,
            "name": user.name,
            "gender": user.gender,
            "age": user.age,
            "body_type": user.body_type,
            "skin_tone": user.skin_tone,
            "preferred_styles": user.preferred_styles,
            "password_hash": hashed_password,
            "created_at": datetime.now().isoformat()
        }
        
        result = supabase.table("users").insert(user_data).execute()
        
        if result.data:
            user_response = result.data[0]
            del user_response['password_hash']  # Don't return password
            return UserResponse(**user_response)
        else:
            raise HTTPException(status_code=400, detail="Failed to create user")
            
    except Exception as e:
        logger.error(f"Error registering user: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/login")
async def login_user(
    login_data: LoginRequest,
    supabase: Client = Depends(get_supabase)
):
    """Login user"""
    try:
        email = login_data.email
        password = login_data.password
        
        # Get user by email
        result = supabase.table("users").select("*").eq("email", email).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        user = result.data[0]
        
        # Check if user has a password (users created via onboarding might not)
        if not user.get('password_hash'):
            raise HTTPException(status_code=401, detail="Account was created without password. Please use registration to create an account with password.")
        
        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        
        # Remove password from response
        del user['password_hash']
        
        return {
            "message": "Login successful",
            "user": user
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error logging in: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/create-user", response_model=UserResponse)
async def create_user(
    user_data: dict,
    supabase: Client = Depends(get_supabase)
):
    """Create a new user (without password - for onboarding)"""
    try:
        # Generate UUID for user
        user_id = str(uuid.uuid4())
        
        # Prepare user data
        new_user = {
            "user_id": user_id,
            "email": user_data.get("email", f"{user_id}@temp.com"),  # Temporary email if not provided
            "name": user_data.get("name", ""),
            "gender": user_data.get("gender", ""),
            "age": user_data.get("age"),
            "body_type": user_data.get("body_type"),
            "skin_tone": user_data.get("skin_tone"),
            "preferred_styles": user_data.get("preferred_styles", []),
            "password_hash": "",  # Empty password for onboarding users
            "created_at": datetime.now().isoformat()
        }
        
        result = supabase.table("users").insert(new_user).execute()
        
        if result.data:
            user_response = result.data[0]
            if 'password_hash' in user_response:
                del user_response['password_hash']
            return UserResponse(**user_response)
        else:
            raise HTTPException(status_code=400, detail="Failed to create user")
            
    except Exception as e:
        logger.error(f"Error creating user: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/user/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: str,
    supabase: Client = Depends(get_supabase)
):
    """Get user by ID"""
    try:
        result = supabase.table("users").select("*").eq("user_id", user_id).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="User not found")
        
        user = result.data[0]
        if 'password_hash' in user:
            del user['password_hash']
        
        return UserResponse(**user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

