from fastapi import FastAPI
from app.api.v1 import auth, documents, chats
from app.middleware.logging import LoggingMiddleware

app = FastAPI(title="RAG API")

app.add_middleware(LoggingMiddleware)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(documents.router, prefix="/api/v1")
app.include_router(chats.router, prefix="/api/v1")

@app.on_event("startup")
async def startup_event():
    from app.core.database import create_tables
    await create_tables()

@app.get("/")
async def root():
    return {"message": "RAG API is running"}