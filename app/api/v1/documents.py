from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.document import DocumentUploadResponse, DocumentResponse, DocumentListResponse
from app.services.document_service import DocumentService
from app.middleware.jwt_auth import get_current_user
import uuid

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    request: Request = None,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        chat_asset = await DocumentService.upload_document(file, user_id, db)
        
        background_tasks.add_task(DocumentService.process_document, chat_asset.id, db)
        
        return {
            "id": chat_asset.id,
            "filename": chat_asset.filename,
            "file_size": chat_asset.file_size,
            "status": chat_asset.status,
            "message": "Document uploaded successfully. Processing in background."
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Upload failed: {str(e)}"
        )

@router.get("/", response_model=DocumentListResponse)
async def get_documents(
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        documents = await DocumentService.get_user_documents(user_id, db)
        
        return {
            "documents": documents,
            "total": len(documents)
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch documents: {str(e)}"
        )

@router.get("/{asset_id}", response_model=DocumentResponse)
async def get_document(
    asset_id: uuid.UUID,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        document = await DocumentService.get_document(asset_id, user_id, db)
        return document
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch document: {str(e)}"
        )

@router.get("/{asset_id}/status", response_model=DocumentResponse)
async def get_document_status(
    asset_id: uuid.UUID,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        document = await DocumentService.get_document(asset_id, user_id, db)
        return document
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch status: {str(e)}"
        )

@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    asset_id: uuid.UUID,
    request: Request,
    db: AsyncSession = Depends(get_db)
):
    try:
        payload = await get_current_user(request)
        user_id = uuid.UUID(payload["user_id"])
        
        await DocumentService.delete_document(asset_id, user_id, db)
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete document: {str(e)}"
        )