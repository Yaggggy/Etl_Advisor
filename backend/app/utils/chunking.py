from typing import List
from app.core.config import settings
import re

class TextChunker:
    """Split text into overlapping chunks"""
    
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        self.min_chunk_length = settings.min_chunk_length
    
    def chunk_text(self, text: str) -> List[str]:
        """Split text into chunks with overlap"""
        if not text or len(text) < self.min_chunk_length:
            return []
        
        
        chunks = self._chunk_by_sentences(text)
        
        if any(len(c) > self.chunk_size for c in chunks):
            chunks = self._chunk_by_size(text)
        
        return [c.strip() for c in chunks if len(c.strip()) >= self.min_chunk_length]
    
    def _chunk_by_sentences(self, text: str) -> List[str]:
        """Split text into chunks using sentence boundaries"""
        # Split by sentence-like patterns
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) < self.chunk_size:
                current_chunk += " " + sentence if current_chunk else sentence
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = sentence
        
        if current_chunk:
            chunks.append(current_chunk)
        
        # Add overlap
        chunks = self._add_overlap(chunks)
        return chunks
    
    def _chunk_by_size(self, text: str) -> List[str]:
        """Split text by exact size"""
        chunks = []
        for i in range(0, len(text), self.chunk_size - self.chunk_overlap):
            chunk = text[i:i + self.chunk_size]
            if len(chunk) >= self.min_chunk_length:
                chunks.append(chunk)
        return chunks
    
    def _add_overlap(self, chunks: List[str]) -> List[str]:
        """Add overlap between chunks"""
        if len(chunks) <= 1:
            return chunks
        
        overlapped_chunks = [chunks[0]]
        
        for i in range(1, len(chunks)):
            # Add previous chunk's tail to current chunk
            prev_chunk = chunks[i-1]
            curr_chunk = chunks[i]
            
            # Take last overlap_size chars from previous
            overlap_size = min(self.chunk_overlap, len(prev_chunk))
            overlap_text = prev_chunk[-overlap_size:] if overlap_size > 0 else ""
            
            if overlap_text:
                combined = overlap_text + " " + curr_chunk
            else:
                combined = curr_chunk
            
            overlapped_chunks.append(combined)
        
        return overlapped_chunks
    
    def estimate_token_count(self, text: str) -> int:
        """Rough estimate of token count (4 chars ≈ 1 token)"""
        return len(text) // 4
