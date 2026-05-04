import google.generativeai as genai
from typing import List, Tuple
import asyncio
from app.core.config import settings
from app.core.logger import logger

class EmbeddingService:
    """Generate embeddings using Gemini API"""
    
    def __init__(self):
        genai.configure(api_key=settings.gemini_api_key)
        self.model = settings.gemini_embedding_model
    
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for single text"""
        try:
            response = genai.embed_content(
                model=f"models/{self.model}",
                content=text
            )
            return response['embedding']
        except Exception as e:
            logger.error(f"Error generating embedding: {str(e)}")
            raise
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts"""
        try:
            embeddings = []
            for text in texts:
                embedding = self.embed_text(text)
                embeddings.append(embedding)
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    async def embed_texts_async(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings asynchronously"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.embed_texts, texts)
    
    def get_embedding_dimension(self) -> int:
        """Get dimension of embedding vectors"""
        # Gemini text-embedding-004 produces 768-dimensional embeddings
        test_embedding = self.embed_text("test")
        return len(test_embedding)

# Singleton instance
_embedding_service = None

def get_embedding_service() -> EmbeddingService:
    """Get or create embedding service singleton"""
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
