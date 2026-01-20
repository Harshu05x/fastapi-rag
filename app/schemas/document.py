from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
import uuid
from app.models.document import DocumentStatus

class DocumentUploadResponse(BaseModel):
    id: uuid.UUID
    filename: str
    file_size: int
    status: DocumentStatus
    message: str
    
    class Config:
        from_attributes = True

class DocumentResponse(BaseModel):
    id: uuid.UUID
    filename: str
    file_size: int
    status: DocumentStatus
    total_chunks: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]
    total: int