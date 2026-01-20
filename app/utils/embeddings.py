from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.core.config import settings
from typing import List, Dict

class EmbeddingService:
    
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
    
    def chunk_text(self, text: str) -> List[str]:
        chunks = self.text_splitter.split_text(text)
        return chunks
    
    async def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        embeddings = await self.embeddings.aembed_documents(texts)
        return embeddings
    
    async def generate_query_embedding(self, query: str) -> List[float]:
        embedding = await self.embeddings.aembed_query(query)
        return embedding