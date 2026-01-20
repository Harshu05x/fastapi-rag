from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.chat import (
    ChatCreate, ChatResponse, ChatListResponse,
    MessageCreate, ChatMessageResponse
)
from app.services.chat_service import ChatService
from app.middleware.jwt_auth import get_current_user
import uuid

router = APIRouter(prefix="/chats", tags=["Chats"])

@router.post("/", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
async def create_chat(
    chat_data: ChatCreate,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        chat = await ChatService.create_chat(chat_data, user_id, db)
        return chat
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create chat: {str(e)}"
        )

@router.get("/", response_model=ChatListResponse)
async def get_chats(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        chats = await ChatService.get_user_chats(user_id, db)
        
        return {
            "chats": chats,
            "total": len(chats)
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch chats: {str(e)}"
        )

@router.get("/{chat_id}", response_model=ChatResponse)
async def get_chat(
    chat_id: uuid.UUID,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        chat = await ChatService.get_chat(chat_id, user_id, db)
        return chat
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch chat: {str(e)}"
        )

@router.delete("/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(
    chat_id: uuid.UUID,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        await ChatService.delete_chat(chat_id, user_id, db)
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete chat: {str(e)}"
        )

@router.post("/{chat_id}/message", response_model=ChatMessageResponse)
async def send_message(
    chat_id: uuid.UUID,
    message_data: MessageCreate,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        user_message, assistant_message = await ChatService.send_message(
            chat_id, message_data, user_id, db
        )
        
        return {
            "message": user_message,
            "response": assistant_message
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to send message: {str(e)}"
        )