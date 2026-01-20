from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.document import ChatAsset, DocumentStatus
from app.models.user import User
from fastapi import UploadFile, HTTPException, status
import os
import uuid
import aiofiles
from app.core.config import settings
from app.utils.pdf_processor import PDFProcessor
from app.utils.embeddings import EmbeddingService
from app.core.pinecone_client import index
from typing import List

class DocumentService:
    
    @staticmethod
    async def upload_document(file: UploadFile, user_id: uuid.UUID, db: AsyncSession) -> ChatAsset:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF files are allowed"
            )
        
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        file_id = str(uuid.uuid4())
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{file_id}{file_extension}"
        file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)
        
        try:
            async with aiofiles.open(file_path, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            file_size = len(content)
            
            if not PDFProcessor.validate_pdf(file_path):
                os.remove(file_path)
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid or corrupted PDF file"
                )
            
            chat_asset = ChatAsset(
                user_id=user_id,
                filename=file.filename,
                file_path=file_path,
                file_size=file_size,
                status=DocumentStatus.processing
            )
            
            db.add(chat_asset)
            await db.commit()
            await db.refresh(chat_asset)
            
            return chat_asset
            
        except HTTPException as e:
            raise e
        except Exception as e:
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to upload document: {str(e)}"
            )
    
    @staticmethod
    async def process_document(asset_id: uuid.UUID, db: AsyncSession):
        try:
            result = await db.execute(select(ChatAsset).where(ChatAsset.id == asset_id))
            chat_asset = result.scalars().first()
            
            if not chat_asset:
                return
            
            text = PDFProcessor.extract_text(chat_asset.file_path)
            
            embedding_service = EmbeddingService()
            chunks = embedding_service.chunk_text(text)
            
            embeddings = await embedding_service.generate_embeddings(chunks)
            
            vectors = []
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                vector_id = f"{asset_id}_{i}"
                metadata = {
                    "chat_asset_id": str(asset_id),
                    "chunk_index": i,
                    "text": chunk,
                    "filename": chat_asset.filename
                }
                vectors.append((vector_id, embedding, metadata))
            
            index.upsert(vectors=vectors)
            
            chat_asset.status = DocumentStatus.completed
            chat_asset.total_chunks = len(chunks)
            await db.commit()
            
        except Exception as e:
            result = await db.execute(select(ChatAsset).where(ChatAsset.id == asset_id))
            chat_asset = result.scalars().first()
            if chat_asset:
                chat_asset.status = DocumentStatus.failed
                await db.commit()
            raise Exception(f"Document processing failed: {str(e)}")
    
    @staticmethod
    async def get_user_documents(user_id: uuid.UUID, db: AsyncSession) -> List[ChatAsset]:
        result = await db.execute(
            select(ChatAsset).where(ChatAsset.user_id == user_id).order_by(ChatAsset.created_at.desc())
        )
        return result.scalars().all()
    
    @staticmethod
    async def get_document(asset_id: uuid.UUID, user_id: uuid.UUID, db: AsyncSession) -> ChatAsset:
        result = await db.execute(
            select(ChatAsset).where(ChatAsset.id == asset_id, ChatAsset.user_id == user_id)
        )
        chat_asset = result.scalars().first()
        
        if not chat_asset:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document not found"
            )
        
        return chat_asset
    
    @staticmethod
    async def delete_document(asset_id: uuid.UUID, user_id: uuid.UUID, db: AsyncSession):
        chat_asset = await DocumentService.get_document(asset_id, user_id, db)
        
        try:
            result = index.delete(filter={"chat_asset_id": str(asset_id)})
            
            if os.path.exists(chat_asset.file_path):
                os.remove(chat_asset.file_path)
            
            await db.delete(chat_asset)
            await db.commit()
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete document: {str(e)}"
            )