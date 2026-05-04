from sqlalchemy.orm import Session
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from app.db.models import Document, DocumentChunk, ToolProfile, Embedding
from app.services.embedding import get_embedding_service
from app.services.validator import get_validator
from app.services.retrieval import get_vector_store
from app.utils.chunking import TextChunker
from app.utils.hashing import generate_content_hash
from app.core.logger import logger

class KnowledgeBaseService:
    """Manage knowledge base - documents, chunks, embeddings"""
    
    def __init__(self, db: Session):
        self.db = db
        self.embedding_service = get_embedding_service()
        self.validator = get_validator()
        self.vector_store = get_vector_store()
        self.chunker = TextChunker()
    
    def add_document(self, 
                     tool_id: int,
                     url: str,
                     title: str,
                     content: str,
                     metadata: Optional[Dict] = None) -> Optional[Dict]:
        """Add document to knowledge base"""
        try:
            # Validate
            is_valid, msg = self.validator.validate_document(url, content, title)
            if not is_valid:
                logger.warning(f"Document validation failed: {msg}")
                return None
            
            # Check for duplicates
            content_hash = generate_content_hash(content)
            existing = self.db.query(Document).filter(
                Document.content_hash == content_hash
            ).first()
            
            if existing:
                logger.info(f"Document already exists: {url}")
                return {'status': 'duplicate', 'document_id': existing.id}
            
            # Create document
            doc = Document(
                tool_id=tool_id,
                url=url,
                title=title,
                content=content,
                content_hash=content_hash,
                is_valid=True,
                validation_status="validated",
                token_count=self.chunker.estimate_token_count(content),
                last_crawled=datetime.utcnow()
            )
            self.db.add(doc)
            self.db.flush()  # Get ID without committing
            
            # Create chunks
            chunks = self.chunker.chunk_text(content)
            chunk_ids = []
            
            for idx, chunk_text in enumerate(chunks):
                chunk = DocumentChunk(
                    document_id=doc.id,
                    chunk_index=idx,
                    chunk_text=chunk_text,
                    token_count=self.chunker.estimate_token_count(chunk_text)
                )
                self.db.add(chunk)
                self.db.flush()
                chunk_ids.append(chunk.id)
            
            self.db.commit()
            
            logger.info(f"Added document {doc.id}: {title} ({len(chunks)} chunks)")
            
            # Add chunks to vector store
            tool = self.db.query(ToolProfile).get(tool_id)
            tool_name = tool.name if tool else "unknown"
            
            vector_chunks = [{
                'text': chunks[i],
                'url': url,
                'tool_name': tool_name,
                'chunk_index': i,
                'document_id': doc.id,
            } for i in range(len(chunks))]
            
            added, failed = self.vector_store.add_documents(vector_chunks)
            
            return {
                'status': 'added',
                'document_id': doc.id,
                'chunks': len(chunks),
                'vector_store_added': added,
                'vector_store_failed': failed
            }
        
        except Exception as e:
            logger.error(f"Error adding document: {e}")
            self.db.rollback()
            return None
    
    def get_document(self, doc_id: int) -> Optional[Dict]:
        """Get document by ID"""
        doc = self.db.query(Document).get(doc_id)
        if not doc:
            return None
        
        return {
            'id': doc.id,
            'url': doc.url,
            'title': doc.title,
            'tool_id': doc.tool_id,
            'created_at': doc.created_at,
            'last_crawled': doc.last_crawled,
        }
    
    def delete_tool_documents(self, tool_id: int):
        """Delete all documents for a tool"""
        try:
            # Get tool name for vector store
            tool = self.db.query(ToolProfile).get(tool_id)
            if not tool:
                return
            
            # Delete from vector store
            self.vector_store.delete_tool_documents(tool.name)
            
            # Delete from database
            self.db.query(DocumentChunk).filter(
                DocumentChunk.document_id.in_(
                    self.db.query(Document.id).filter(Document.tool_id == tool_id)
                )
            ).delete(synchronize_session=False)
            
            self.db.query(Document).filter(Document.tool_id == tool_id).delete()
            self.db.commit()
            
            logger.info(f"Deleted all documents for tool {tool_id}")
        except Exception as e:
            logger.error(f"Error deleting tool documents: {e}")
            self.db.rollback()
    
    def search_documents(self, 
                        query: str,
                        tool_name: Optional[str] = None,
                        top_k: int = 10) -> List[Dict]:
        """Search documents using vector similarity"""
        try:
            if tool_name:
                results = self.vector_store.search_by_tool(query, tool_name, top_k)
            else:
                results = self.vector_store.search(query, top_k)
            
            return results
        except Exception as e:
            logger.error(f"Error searching documents: {e}")
            return []
    
    def get_statistics(self) -> Dict:
        """Get knowledge base statistics"""
        try:
            total_docs = self.db.query(Document).count()
            valid_docs = self.db.query(Document).filter(Document.is_valid == True).count()
            total_chunks = self.db.query(DocumentChunk).count()
            tools_count = self.db.query(ToolProfile).count()
            
            docs_by_tool = self.db.query(
                ToolProfile.name,
                self._func.count(Document.id)
            ).join(Document).group_by(ToolProfile.name).all()
            
            vector_stats = self.vector_store.get_stats()
            
            return {
                'total_documents': total_docs,
                'valid_documents': valid_docs,
                'total_chunks': total_chunks,
                'total_tools': tools_count,
                'vector_store': vector_stats,
                'documents_by_tool': {name: count for name, count in (docs_by_tool or [])}
            }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {}
    
    def _func(self):
        """Helper for SQL functions"""
        from sqlalchemy import func
        return func

# Factory function
def get_kb_service(db: Session) -> KnowledgeBaseService:
    """Create knowledge base service instance"""
    return KnowledgeBaseService(db)
