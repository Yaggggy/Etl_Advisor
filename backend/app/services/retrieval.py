import faiss
import numpy as np
import pickle
import os
from typing import List, Dict, Tuple, Optional
from pathlib import Path
from app.core.config import settings
from app.core.logger import logger
from app.services.embedding import get_embedding_service

class FAISSVectorStore:
    """Manage FAISS vector index for document retrieval"""
    
    def __init__(self):
        self.embedding_service = get_embedding_service()
        self.index_path = settings.faiss_index_path
        self.metadata_path = settings.faiss_metadata_path
        
        # Create directory if needed
        Path(self.index_path).parent.mkdir(parents=True, exist_ok=True)
        
        self.index = None
        self.metadata = []  # List of {chunk_id, url, text, tool} dicts
        self.dimension = None
        self.next_id = 0
        
        self._load_or_initialize()
    
    def _load_or_initialize(self):
        """Load existing index or create new one"""
        if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
            try:
                self.index = faiss.read_index(self.index_path)
                with open(self.metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                self.next_id = len(self.metadata)
                self.dimension = self.index.d
                logger.info(f"Loaded FAISS index with {len(self.metadata)} documents")
            except Exception as e:
                logger.warning(f"Failed to load FAISS index: {e}, creating new index")
                self._initialize_index()
        else:
            self._initialize_index()
    
    def _initialize_index(self):
        """Create new FAISS index"""
        self.dimension = self.embedding_service.get_embedding_dimension()
        self.index = faiss.IndexFlatL2(self.dimension)
        self.metadata = []
        self.next_id = 0
        logger.info(f"Created new FAISS index with dimension {self.dimension}")
    
    def add_documents(self, chunks: List[Dict]) -> Tuple[int, int]:
        """
        Add document chunks to index
        chunks: List[{text, url, tool_name, chunk_index, document_id}]
        Returns: (added_count, failed_count)
        """
        added = 0
        failed = 0
        
        embeddings_list = []
        metadata_list = []
        
        for chunk in chunks:
            try:
                # Generate embedding
                embedding = self.embedding_service.embed_text(chunk['text'])
                embeddings_list.append(embedding)
                
                # Store metadata
                metadata_list.append({
                    'id': self.next_id,
                    'url': chunk['url'],
                    'text': chunk['text'],
                    'tool_name': chunk['tool_name'],
                    'chunk_index': chunk['chunk_index'],
                    'document_id': chunk['document_id'],
                })
                
                self.next_id += 1
                added += 1
            except Exception as e:
                logger.error(f"Failed to embed chunk: {e}")
                failed += 1
        
        # Add to FAISS index
        if embeddings_list:
            embeddings_array = np.array(embeddings_list).astype('float32')
            self.index.add(embeddings_array)
            self.metadata.extend(metadata_list)
            self._save_index()
        
        logger.info(f"Added {added} documents to FAISS index ({failed} failed)")
        return added, failed
    
    def search(self, query_text: str, top_k: int = 10, tool_filter: Optional[str] = None) -> List[Dict]:
        """Search for relevant documents"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.embed_text(query_text)
            query_array = np.array([query_embedding]).astype('float32')
            
            # Search
            distances, indices = self.index.search(query_array, min(top_k * 2, len(self.metadata)))
            
            results = []
            for distance, idx in zip(distances[0], indices):
                if idx == -1:  # Invalid index
                    continue
                
                metadata = self.metadata[idx]
                
                # Apply tool filter if specified
                if tool_filter and metadata['tool_name'] != tool_filter:
                    continue
                
                results.append({
                    'text': metadata['text'],
                    'url': metadata['url'],
                    'tool_name': metadata['tool_name'],
                    'distance': float(distance),
                    'similarity': 1 / (1 + float(distance)),  # Convert distance to similarity
                    'chunk_index': metadata['chunk_index'],
                    'document_id': metadata['document_id'],
                })
                
                if len(results) >= top_k:
                    break
            
            return results
        except Exception as e:
            logger.error(f"Error searching FAISS index: {e}")
            return []
    
    def search_by_tool(self, query_text: str, tool_name: str, top_k: int = 10) -> List[Dict]:
        """Search documents for specific tool only"""
        return self.search(query_text, top_k, tool_filter=tool_name)
    
    def delete_tool_documents(self, tool_name: str):
        """Delete all documents for a tool (rebuild index)"""
        # Filter out documents for this tool
        self.metadata = [m for m in self.metadata if m['tool_name'] != tool_name]
        
        # Rebuild index
        if self.metadata:
            embeddings = []
            for m in self.metadata:
                try:
                    embedding = self.embedding_service.embed_text(m['text'])
                    embeddings.append(embedding)
                except Exception as e:
                    logger.error(f"Failed to re-embed during rebuild: {e}")
            
            if embeddings:
                embeddings_array = np.array(embeddings).astype('float32')
                self.index = faiss.IndexFlatL2(self.dimension)
                self.index.add(embeddings_array)
                self._save_index()
        else:
            # Reset to empty index
            self.index = faiss.IndexFlatL2(self.dimension)
            self._save_index()
        
        self.next_id = len(self.metadata)
        logger.info(f"Deleted documents for tool {tool_name}")
    
    def get_stats(self) -> Dict:
        """Get index statistics"""
        tool_counts = {}
        for m in self.metadata:
            tool = m['tool_name']
            tool_counts[tool] = tool_counts.get(tool, 0) + 1
        
        return {
            'total_documents': len(self.metadata),
            'index_dimension': self.dimension,
            'documents_by_tool': tool_counts,
            'index_size_mb': os.path.getsize(self.index_path) / (1024 * 1024) if os.path.exists(self.index_path) else 0,
        }
    
    def _save_index(self):
        """Save index to disk"""
        try:
            Path(self.index_path).parent.mkdir(parents=True, exist_ok=True)
            faiss.write_index(self.index, self.index_path)
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
            logger.info(f"Saved FAISS index with {len(self.metadata)} documents")
        except Exception as e:
            logger.error(f"Error saving FAISS index: {e}")

# Singleton instance
_vector_store = None

def get_vector_store() -> FAISSVectorStore:
    """Get or create vector store singleton"""
    global _vector_store
    if _vector_store is None:
        _vector_store = FAISSVectorStore()
    return _vector_store
