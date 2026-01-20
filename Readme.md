# FastAPI RAG Application

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file from `.env.example`

3. Setup PostgreSQL database

4. Run the application:
```bash
python -m uvicorn app.main:app --reload
```

## API Endpoints

### Auth
- POST `/api/v1/auth/register` - Register user
- POST `/api/v1/auth/login` - Login user
- GET `/api/v1/auth/me` - Get current user

### Documents
- POST `/api/v1/documents/upload` - Upload PDF
- GET `/api/v1/documents/` - List documents
- GET `/api/v1/documents/{id}` - Get document
- GET `/api/v1/documents/{id}/status` - Check status
- DELETE `/api/v1/documents/{id}` - Delete document

### Chats
- POST `/api/v1/chats/` - Create chat
- GET `/api/v1/chats/` - List chats
- GET `/api/v1/chats/{id}` - Get chat
- DELETE `/api/v1/chats/{id}` - Delete chat
- POST `/api/v1/chats/{id}/message` - Send message

## Testing with Postman
1. Register: POST to `/api/v1/auth/register`
2. Login: POST to `/api/v1/auth/login` (get token)
3. Set Authorization header: `Bearer <token>`
4. Upload PDF: POST to `/api/v1/documents/upload`
5. Create chat: POST to `/api/v1/chats/`
6. Chat: POST to `/api/v1/chats/{id}/message`