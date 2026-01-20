from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid
from app.models.chat import MessageRole

class ChatCreate(BaseModel):
    chat_asset_id: uuid.UUID
    title: Optional[str] = None

class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1)

class MessageResponse(BaseModel):
    id: uuid.UUID
    role: MessageRole
    content: str
    meta_data: Optional[dict] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class ChatResponse(BaseModel):
    id: uuid.UUID
    title: Optional[str]
    chat_asset_id: uuid.UUID
    created_at: datetime
    messages: List[MessageResponse] = []
    
    class Config:
        from_attributes = True

class ChatListResponse(BaseModel):
    chats: List[ChatResponse]
    total: int

class ChatMessageResponse(BaseModel):
    message: MessageResponse
    response: MessageResponse