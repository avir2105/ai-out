from datetime import datetime
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class UserBase(BaseModel):
    email: str
    name: str
    gender: str
    age: Optional[int] = None
    body_type: Optional[str] = None
    skin_tone: Optional[str] = None
    preferred_styles: Optional[List[str]] = []


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    user_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class WardrobeItemBase(BaseModel):
    category: str
    color: str
    style: Optional[str] = None
    occasion: Optional[List[str]] = []
    fabric: Optional[str] = None
    brand: Optional[str] = None
    description: Optional[str] = None


class WardrobeItemCreate(WardrobeItemBase):
    image_path: str


class WardrobeItemResponse(WardrobeItemBase):
    item_id: str
    user_id: str
    image_url: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)


class ChatSessionCreate(BaseModel):
    user_id: str
    session_name: Optional[str] = "New Chat"


class ChatSessionResponse(BaseModel):
    session_id: str
    user_id: str
    session_name: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    user_id: str
    session_id: Optional[str] = None
    message: str


class ChatResponse(BaseModel):
    session_id: str
    message: ChatMessage
    outfit_recommendations: Optional[List[WardrobeItemResponse]] = None
    selected_items: Optional[Dict] = None  # Stores selected items in current outfit session
    outfit_stage: Optional[str] = None  # Current stage: "asking_preference", "searching_tops", "tops_selected", "searching_bottoms", "complete"

