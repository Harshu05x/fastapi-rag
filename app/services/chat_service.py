from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.models.chat import Chat, Message, MessageRole
from app.models.document import ChatAsset, DocumentStatus
from app.schemas.chat import ChatCreate, MessageCreate
from app.services.rag_service import RAGService
from fastapi import HTTPException, status
import uuid
from typing import List

class ChatService:
    
    @staticmethod
    async def create_chat(chat_data: ChatCreate, user_id: uuid.UUID, db: AsyncSession) -> Chat:
        result = await db.execute(
            select(ChatAsset).where(
                ChatAsset.id == chat_data.chat_asset_id,
                ChatAsset.user_id == user_id
            )
        )
        chat_asset = result.scalars().first()
        
        if not chat_asset:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        if chat_asset.status != DocumentStatus.completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Document is still processing. Please wait."
            )
        
        chat = Chat(
            user_id=user_id,
            chat_asset_id=chat_data.chat_asset_id,
            title=chat_data.title or f"Chat with {chat_asset.filename}"
        )
        
        db.add(chat)
        await db.commit()
        await db.refresh(chat)
        
        return chat
    
    @staticmethod
    async def get_user_chats(user_id: uuid.UUID, db: AsyncSession) -> List[Chat]:
        result = await db.execute(
            select(Chat)
            .options(selectinload(Chat.messages))
            .where(Chat.user_id == user_id)
            .order_by(Chat.created_at.desc())
        )
        return result.scalars().all()
    
    @staticmethod
    async def get_chat(chat_id: uuid.UUID, user_id: uuid.UUID, db: AsyncSession) -> Chat:
        result = await db.execute(
            select(Chat)
            .options(selectinload(Chat.messages))
            .where(Chat.id == chat_id, Chat.user_id == user_id)
        )
        chat = result.scalars().first()
        
        if not chat:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat not found"
            )
        
        return chat
    
    @staticmethod
    async def delete_chat(chat_id: uuid.UUID, user_id: uuid.UUID, db: AsyncSession):
        chat = await ChatService.get_chat(chat_id, user_id, db)
        
        await db.delete(chat)
        await db.commit()
    
    @staticmethod
    async def send_message(
        chat_id: uuid.UUID,
        message_data: MessageCreate,
        user_id: uuid.UUID,
        db: AsyncSession
    ) -> tuple[Message, Message]:
        chat = await ChatService.get_chat(chat_id, user_id, db)
        
        user_message = Message(
            chat_id=chat_id,
            role=MessageRole.user,
            content=message_data.content
        )
        db.add(user_message)
        await db.commit()
        await db.refresh(user_message)
        
        try:
            rag_service = RAGService()
            result = await rag_service.query_document(
                query=message_data.content,
                chat_asset_id=chat.chat_asset_id
            )
            
            assistant_message = Message(
                chat_id=chat_id,
                role=MessageRole.assistant,
                content=result["answer"],
                meta_data={"sources": result["sources"]}
            )
            db.add(assistant_message)
            await db.commit()
            await db.refresh(assistant_message)
            
            return user_message, assistant_message
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate response: {str(e)}"
            )