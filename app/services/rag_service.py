from langchain_openai import ChatOpenAI
from app.core.config import settings
from app.utils.embeddings import EmbeddingService
from app.core.pinecone_client import index
from typing import Dict
import uuid

class RAGService:
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.7,
            openai_api_key=settings.OPENAI_API_KEY
        )
        self.embedding_service = EmbeddingService()
    
    async def query_document(self, query: str, chat_asset_id: uuid.UUID) -> Dict:
        try:
            query_embedding = await self.embedding_service.generate_query_embedding(query)
            
            results = index.query(
                vector=query_embedding,
                top_k=5,
                filter={"chat_asset_id": str(chat_asset_id)},
                include_metadata=True
            )
            
            if not results.matches:
                return {
                    "answer": "I couldn't find relevant information in the document to answer your question.",
                    "sources": []
                }
            
            context_chunks = []
            sources = []
            
            for match in results.matches:
                context_chunks.append(match.metadata.get("text", ""))
                sources.append({
                    "chunk_index": match.metadata.get("chunk_index"),
                    "score": match.score
                })
            
            context = "\n\n".join(context_chunks)
            
            prompt = f"""Based on the following context from the document, answer the question. 
If the answer cannot be found in the context, say so.

Context:
{context}

Question: {query}

Answer:"""
            
            response = self.llm.invoke(prompt)
            answer = response.content
            
            return {
                "answer": answer,
                "sources": sources
            }
            
        except Exception as e:
            raise Exception(f"RAG query failed: {str(e)}")